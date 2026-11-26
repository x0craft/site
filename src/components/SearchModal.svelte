<script lang="ts">
  import { onMount } from 'svelte';

  interface SearchItem {
    id: string;
    type: 'blog' | 'docs' | 'status' | 'project';
    title: string;
    description: string;
    url: string;
    tags: string[];
    category?: string;
    pubDate?: string;
    body?: string;
  }

  interface DisplayResult {
    id: string;
    type: string;
    title: string;
    excerpt: string;
    url: string;
    tags: string[];
    pubDate?: string;
    source: 'pagefind' | 'index';
  }

  interface Props {
    mode?: 'modal' | 'embedded';
    initialQuery?: string;
  }

  let { mode = 'modal', initialQuery = '' }: Props = $props();

  let isOpen = $state(false);
  let query = $state('');
  let activeFilter = $state<'all' | 'blog' | 'docs' | 'status' | 'project'>('all');
  let loading = $state(false);
  let engineMode = $state<'detecting' | 'pagefind' | 'index'>('detecting');
  let indexItems = $state<SearchItem[]>([]);
  let pagefindResults = $state<DisplayResult[]>([]);
  let selectedIndex = $state(0);
  let inputEl = $state<HTMLInputElement | null>(null);

  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  let pagefindApi: any = null;
  let searchTimer: ReturnType<typeof setTimeout> | null = null;

  const filterTabs: Array<{ id: 'all' | 'blog' | 'docs' | 'status' | 'project'; label: string }> = [
    { id: 'all', label: 'All' },
    { id: 'blog', label: 'Blog' },
    { id: 'docs', label: 'Docs' },
    { id: 'status', label: 'Statuses' },
    { id: 'project', label: 'Projects' },
  ];

  async function initSearchEngine() {
    if (engineMode !== 'detecting') return;

    // Try Pagefind first (available in production after `astro build && npx pagefind`)
    try {
      const pfPath = '/pagefind/pagefind.js';
      const head = await fetch(pfPath, { method: 'HEAD' });
      if (head.ok) {
        const pf = await import(/* @vite-ignore */ pfPath);
        if (pf && typeof pf.search === 'function') {
          await pf.options?.({ excerptLength: 20 });
          pagefindApi = pf;
          engineMode = 'pagefind';
          return;
        }
      }
    } catch {
      // Fallback to JSON index in dev or when pagefind isn't generated yet
    }

    await loadJsonIndex();
  }

  async function loadJsonIndex() {
    if (indexItems.length > 0) {
      engineMode = 'index';
      return;
    }
    loading = true;
    try {
      const res = await fetch('/search-index.json');
      if (res.ok) {
        const data = await res.json();
        if (Array.isArray(data)) {
          indexItems = data;
        }
      }
    } catch {
      // ignore network error
    } finally {
      engineMode = 'index';
      loading = false;
    }
  }

  function scoreItem(item: SearchItem, terms: string[]): number {
    if (terms.length === 0) return 1;
    const title = item.title.toLowerCase();
    const desc = item.description.toLowerCase();
    const tags = item.tags.join(' ').toLowerCase();
    const cat = (item.category || '').toLowerCase();
    const body = (item.body || '').toLowerCase();

    let score = 0;
    for (const term of terms) {
      let matched = false;
      if (title.includes(term)) {
        score += title.startsWith(term) ? 16 : 10;
        matched = true;
      }
      if (tags.includes(term)) {
        score += 7;
        matched = true;
      }
      if (cat.includes(term)) {
        score += 5;
        matched = true;
      }
      if (desc.includes(term)) {
        score += 4;
        matched = true;
      }
      if (body.includes(term)) {
        score += 2;
        matched = true;
      }
      if (!matched) return 0;
    }
    return score;
  }

  function inferTypeFromUrl(url: string): string {
    if (url.startsWith('/blog/')) return 'blog';
    if (url.startsWith('/docs/')) return 'docs';
    if (url.startsWith('/s/')) return 'status';
    if (url.startsWith('/projects')) return 'project';
    return 'blog';
  }

  async function runPagefindSearch(q: string) {
    if (!pagefindApi) return;
    const trimmed = q.trim();
    if (!trimmed) {
      pagefindResults = [];
      await loadJsonIndex();
      return;
    }

    loading = true;
    try {
      const search = await pagefindApi.search(trimmed);
      const top = search.results.slice(0, 20);
      const resolved = await Promise.all(
        top.map(async (r: { id: string; data: () => Promise<any> }) => {
          const data = await r.data();
          const url = data.url || '/';
          const itemType = data.meta?.type || inferTypeFromUrl(url);
          return {
            id: r.id || url,
            type: itemType,
            title: data.meta?.title || url,
            excerpt: data.excerpt || data.meta?.description || '',
            url,
            tags: data.filters?.tag || [],
            pubDate: data.meta?.date,
            source: 'pagefind' as const,
          };
        })
      );
      pagefindResults = resolved;
    } catch {
      await loadJsonIndex();
    } finally {
      loading = false;
    }
  }

  const localResults = $derived.by<DisplayResult[]>(() => {
    const terms = query
      .trim()
      .toLowerCase()
      .split(/\s+/)
      .filter(Boolean);

    const filtered = indexItems.filter((item) =>
      activeFilter === 'all' ? true : item.type === activeFilter
    );

    if (terms.length === 0) {
      return filtered.slice(0, mode === 'embedded' ? 24 : 8).map((item) => ({
        id: item.id,
        type: item.type,
        title: item.title,
        excerpt: item.description,
        url: item.url,
        tags: item.tags,
        pubDate: item.pubDate,
        source: 'index',
      }));
    }

    return filtered
      .map((item) => ({ item, score: scoreItem(item, terms) }))
      .filter((entry) => entry.score > 0)
      .sort((a, b) => b.score - a.score)
      .slice(0, 20)
      .map(({ item }) => ({
        id: item.id,
        type: item.type,
        title: item.title,
        excerpt: item.description,
        url: item.url,
        tags: item.tags,
        pubDate: item.pubDate,
        source: 'index',
      }));
  });

  const displayedResults = $derived.by<DisplayResult[]>(() => {
    if (engineMode === 'pagefind' && query.trim().length > 0 && pagefindResults.length > 0) {
      return pagefindResults.filter((r) =>
        activeFilter === 'all' ? true : r.type === activeFilter
      );
    }
    return localResults;
  });

  $effect(() => {
    const currentQuery = query;
    selectedIndex = 0;

    if (engineMode === 'pagefind') {
      if (searchTimer) clearTimeout(searchTimer);
      searchTimer = setTimeout(() => {
        runPagefindSearch(currentQuery);
      }, 120);
    }
  });

  function openModal() {
    isOpen = true;
    initSearchEngine();
    setTimeout(() => {
      inputEl?.focus();
    }, 30);
  }

  function closeModal() {
    isOpen = false;
  }

  function handleGlobalKeydown(e: KeyboardEvent) {
    if (mode !== 'modal') return;

    if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
      e.preventDefault();
      if (isOpen) {
        closeModal();
      } else {
        openModal();
      }
      return;
    }

    if (e.key === 'Escape' && isOpen) {
      e.preventDefault();
      closeModal();
    }
  }

  function handleInputKeydown(e: KeyboardEvent) {
    if (displayedResults.length === 0) return;

    if (e.key === 'ArrowDown') {
      e.preventDefault();
      selectedIndex = (selectedIndex + 1) % displayedResults.length;
    } else if (e.key === 'ArrowUp') {
      e.preventDefault();
      selectedIndex = (selectedIndex - 1 + displayedResults.length) % displayedResults.length;
    } else if (e.key === 'Enter') {
      const item = displayedResults[selectedIndex];
      if (item) {
        e.preventDefault();
        window.location.href = item.url;
      }
    }
  }

  function typeBadgeClass(type: string): string {
    switch (type) {
      case 'blog':
        return 'border-x0-purple/35 bg-x0-purple/15 text-[#7c3aed] dark:text-[#c084fc]';
      case 'docs':
        return 'border-x0-pink/35 bg-x0-pink/15 text-[#be185d] dark:text-[#f472b6]';
      case 'status':
        return 'border-x0-orange/35 bg-x0-orange/15 text-[#c2410c] dark:text-[#fb923c]';
      case 'project':
        return 'border-emerald-500/35 bg-emerald-500/15 text-emerald-700 dark:text-emerald-300';
      default:
        return 'border-border bg-secondary text-secondary-foreground';
    }
  }

  onMount(() => {
    if (initialQuery) {
      query = initialQuery;
    }
    if (mode === 'embedded') {
      initSearchEngine().then(() => {
        if (indexItems.length === 0) {
          loadJsonIndex();
        }
        const urlParams = new URLSearchParams(window.location.search);
        const q = urlParams.get('q');
        if (q) {
          query = q;
        }
      });
    } else {
      window.addEventListener('keydown', handleGlobalKeydown);
      return () => {
        window.removeEventListener('keydown', handleGlobalKeydown);
      };
    }
  });
</script>

{#if mode === 'modal'}
  <button
    type="button"
    onclick={openModal}
    class="inline-flex h-9 items-center gap-2 rounded-lg border border-border bg-card/70 px-2.5 sm:px-3 text-sm text-muted-foreground transition-colors hover:border-x0-purple/50 hover:text-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
    aria-label="Search site (Ctrl+K or Cmd+K)"
  >
    <svg
      xmlns="http://www.w3.org/2000/svg"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      stroke-width="2"
      stroke-linecap="round"
      stroke-linejoin="round"
      class="h-4 w-4 text-x0-purple dark:text-x0-lavender"
      aria-hidden="true"
    >
      <circle cx="11" cy="11" r="8" />
      <path d="m21 21-4.3-4.3" />
    </svg>
    <span class="hidden md:inline">Search</span>
    <kbd class="hidden sm:inline-flex items-center gap-0.5 rounded border border-border bg-secondary px-1.5 py-0.5 font-mono text-[10px] font-medium text-muted-foreground">
      ⌘K
    </kbd>
  </button>

  {#if isOpen}
    <div
      class="fixed inset-0 z-50 flex items-start justify-center bg-black/65 px-4 pt-16 sm:pt-24 backdrop-blur-sm"
      role="dialog"
      aria-modal="true"
      aria-label="Search x0craft"
    >
      <button
        type="button"
        class="fixed inset-0 h-full w-full cursor-default"
        onclick={closeModal}
        aria-label="Close search modal"
        tabindex="-1"
      ></button>

      <div class="relative z-10 w-full max-w-2xl overflow-hidden rounded-2xl border border-border bg-card shadow-2xl shadow-x0-purple/20">
        <!-- Search Input Bar -->
        <div class="flex items-center gap-3 border-b border-border px-4 py-3.5">
          <svg
            xmlns="http://www.w3.org/2000/svg"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            stroke-width="2"
            stroke-linecap="round"
            stroke-linejoin="round"
            class="h-5 w-5 shrink-0 text-x0-purple dark:text-x0-lavender"
            aria-hidden="true"
          >
            <circle cx="11" cy="11" r="8" />
            <path d="m21 21-4.3-4.3" />
          </svg>
          <input
            bind:this={inputEl}
            bind:value={query}
            onkeydown={handleInputKeydown}
            type="search"
            placeholder="Search blog posts, reference docs, statuses, projects..."
            class="w-full bg-transparent text-sm sm:text-base text-foreground placeholder:text-muted-foreground focus:outline-none"
            autocomplete="off"
          />
          <button
            type="button"
            onclick={closeModal}
            class="rounded-md border border-border bg-secondary px-2 py-0.5 font-mono text-xs text-muted-foreground hover:text-foreground"
          >
            ESC
          </button>
        </div>

        <!-- Filter Tabs -->
        <div class="flex flex-wrap items-center justify-between gap-2 border-b border-border bg-secondary/35 px-4 py-2">
          <div class="flex flex-wrap items-center gap-1.5">
            {#each filterTabs as tab (tab.id)}
              <button
                type="button"
                onclick={() => (activeFilter = tab.id)}
                class={`rounded-full px-2.5 py-0.5 text-xs font-medium transition-colors ${
                  activeFilter === tab.id
                    ? 'bg-x0-gradient text-white shadow-sm'
                    : 'bg-secondary text-muted-foreground hover:text-foreground'
                }`}
              >
                {tab.label}
              </button>
            {/each}
          </div>
          <span class="font-mono text-[11px] text-muted-foreground">
            {engineMode === 'pagefind' ? 'Pagefind' : 'Instant Index'}
          </span>
        </div>

        <!-- Results -->
        <div class="max-h-[60vh] overflow-y-auto p-2">
          {#if loading}
            <div class="px-4 py-8 text-center text-sm text-muted-foreground">
              Searching index...
            </div>
          {:else if displayedResults.length === 0}
            <div class="px-4 py-8 text-center text-sm text-muted-foreground">
              No results found for <span class="font-mono text-foreground">"{query}"</span>.
            </div>
          {:else}
            <ul class="space-y-1">
              {#each displayedResults as result, idx (result.id + result.url)}
                <li>
                  <a
                    href={result.url}
                    onclick={closeModal}
                    class={`block rounded-xl px-3.5 py-2.5 transition-colors ${
                      selectedIndex === idx
                        ? 'bg-x0-purple/15 ring-1 ring-x0-purple/40'
                        : 'hover:bg-secondary/70'
                    }`}
                  >
                    <div class="flex items-center justify-between gap-2">
                      <div class="flex items-center gap-2 min-w-0">
                        <span
                          class={`inline-flex shrink-0 items-center rounded-full border px-2 py-0.5 font-mono text-[10px] font-semibold uppercase ${typeBadgeClass(result.type)}`}
                        >
                          {result.type}
                        </span>
                        <span class="truncate text-sm font-semibold text-foreground">
                          {result.title}
                        </span>
                      </div>
                      {#if result.pubDate}
                        <span class="shrink-0 font-mono text-[11px] text-muted-foreground">
                          {result.pubDate}
                        </span>
                      {/if}
                    </div>
                    {#if result.excerpt}
                      <p class="mt-1 line-clamp-2 text-xs text-muted-foreground">
                        {#if result.source === 'pagefind'}
                          {@html result.excerpt}
                        {:else}
                          {result.excerpt}
                        {/if}
                      </p>
                    {/if}
                  </a>
                </li>
              {/each}
            </ul>
          {/if}
        </div>

        <!-- Footer -->
        <div class="flex items-center justify-between border-t border-border bg-secondary/30 px-4 py-2 text-[11px] text-muted-foreground">
          <div class="flex items-center gap-3 font-mono">
            <span>↑↓ navigate</span>
            <span>↵ open</span>
          </div>
          <a href="/search" onclick={closeModal} class="font-medium text-x0-purple dark:text-x0-lavender hover:underline">
            Full Search Page →
          </a>
        </div>
      </div>
    </div>
  {/if}
{:else}
  <!-- Embedded Search Mode -->
  <div class="space-y-4">
    <div class="flex items-center gap-3 rounded-xl border border-border bg-card px-4 py-3 shadow-sm focus-within:border-x0-purple/60 focus-within:ring-2 focus-within:ring-x0-purple/20">
      <svg
        xmlns="http://www.w3.org/2000/svg"
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        stroke-width="2"
        stroke-linecap="round"
        stroke-linejoin="round"
        class="h-5 w-5 shrink-0 text-x0-purple dark:text-x0-lavender"
        aria-hidden="true"
      >
        <circle cx="11" cy="11" r="8" />
        <path d="m21 21-4.3-4.3" />
      </svg>
      <input
        bind:value={query}
        onkeydown={handleInputKeydown}
        type="search"
        placeholder="Search articles, reference docs, statuses, or projects..."
        class="w-full bg-transparent text-base text-foreground placeholder:text-muted-foreground focus:outline-none"
        autocomplete="off"
      />
      <span class="hidden sm:inline-flex shrink-0 rounded-full border border-border bg-secondary px-2.5 py-0.5 font-mono text-[11px] text-muted-foreground">
        {engineMode === 'pagefind' ? 'Pagefind' : 'Instant Index'}
      </span>
    </div>

    <div class="flex flex-wrap items-center gap-2">
      {#each filterTabs as tab (tab.id)}
        <button
          type="button"
          onclick={() => (activeFilter = tab.id)}
          class={`rounded-full px-3 py-1 text-xs font-medium transition-colors ${
            activeFilter === tab.id
              ? 'bg-x0-gradient text-white shadow-sm'
              : 'border border-border bg-card text-muted-foreground hover:text-foreground'
          }`}
        >
          {tab.label}
        </button>
      {/each}
    </div>

    {#if loading}
      <div class="rounded-xl border border-border bg-card p-8 text-center text-sm text-muted-foreground">
        Searching...
      </div>
    {:else if displayedResults.length === 0}
      <div class="rounded-xl border border-border bg-card p-8 text-center text-sm text-muted-foreground">
        No matching entries found{query.trim() ? ` for "${query}"` : ''}.
      </div>
    {:else}
      <div class="grid gap-3">
        {#each displayedResults as result (result.id + result.url)}
          <a
            href={result.url}
            class="group block rounded-xl border border-border bg-card p-4 transition-all hover:-translate-y-0.5 hover:border-x0-purple/50 hover:shadow-md hover:shadow-x0-purple/10"
          >
            <div class="flex flex-wrap items-center justify-between gap-2">
              <div class="flex items-center gap-2 min-w-0">
                <span
                  class={`inline-flex shrink-0 items-center rounded-full border px-2 py-0.5 font-mono text-[10px] font-semibold uppercase ${typeBadgeClass(result.type)}`}
                >
                  {result.type}
                </span>
                <h3 class="truncate text-base font-semibold text-foreground group-hover:text-x0-purple dark:group-hover:text-x0-lavender">
                  {result.title}
                </h3>
              </div>
              {#if result.pubDate}
                <span class="font-mono text-xs text-muted-foreground">{result.pubDate}</span>
              {/if}
            </div>
            {#if result.excerpt}
              <p class="mt-2 text-sm text-muted-foreground line-clamp-2">
                {#if result.source === 'pagefind'}
                  {@html result.excerpt}
                {:else}
                  {result.excerpt}
                {/if}
              </p>
            {/if}
            {#if result.tags.length > 0}
              <div class="mt-3 flex flex-wrap gap-1.5">
                {#each result.tags.slice(0, 5) as tag (tag)}
                  <span class="rounded-md bg-secondary px-2 py-0.5 font-mono text-[11px] text-muted-foreground">
                    #{tag}
                  </span>
                {/each}
              </div>
            {/if}
          </a>
        {/each}
      </div>
    {/if}
  </div>
{/if}
