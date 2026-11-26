<script lang="ts">
  import { onMount } from 'svelte';

  interface TocHeading {
    depth: number;
    slug: string;
    text: string;
  }

  interface Props {
    headings?: TocHeading[];
    variant?: 'desktop' | 'mobile';
    title?: string;
  }

  let {
    headings = [],
    variant = 'desktop',
    title = 'On this page',
  }: Props = $props();

  const filteredHeadings = $derived(
    headings.filter((h) => h.depth >= 2 && h.depth <= 4)
  );

  let activeSlug = $state<string>('');
  let mobileOpen = $state(false);

  $effect(() => {
    if (!activeSlug && filteredHeadings.length > 0) {
      activeSlug = filteredHeadings[0].slug;
    }
  });

  onMount(() => {
    if (filteredHeadings.length === 0) return;

    const elements = filteredHeadings
      .map((h) => document.getElementById(h.slug))
      .filter((el): el is HTMLElement => el !== null);

    if (elements.length === 0) return;

    const visibleSet = new Set<string>();

    const observer = new IntersectionObserver(
      (entries) => {
        for (const entry of entries) {
          if (entry.isIntersecting) {
            visibleSet.add(entry.target.id);
          } else {
            visibleSet.delete(entry.target.id);
          }
        }

        const firstVisible = filteredHeadings.find((h) => visibleSet.has(h.slug));
        if (firstVisible) {
          activeSlug = firstVisible.slug;
        }
      },
      {
        rootMargin: '-88px 0px -65% 0px',
        threshold: [0, 1],
      }
    );

    for (const el of elements) {
      observer.observe(el);
    }

    const onScroll = () => {
      if (window.scrollY < 100 && filteredHeadings.length > 0) {
        activeSlug = filteredHeadings[0].slug;
      }
    };

    window.addEventListener('scroll', onScroll, { passive: true });

    return () => {
      observer.disconnect();
      window.removeEventListener('scroll', onScroll);
    };
  });

  function scrollToHeading(event: MouseEvent, slug: string) {
    event.preventDefault();
    const target = document.getElementById(slug);
    if (!target) return;

    activeSlug = slug;
    mobileOpen = false;
    target.scrollIntoView({ behavior: 'smooth', block: 'start' });
    history.replaceState(null, '', `#${slug}`);
  }

  function indentClass(depth: number): string {
    if (depth === 3) return 'pl-4 text-[13px]';
    if (depth >= 4) return 'pl-7 text-xs';
    return 'pl-2.5 text-[13.5px] font-medium';
  }
</script>

{#if filteredHeadings.length > 0}
  {#if variant === 'mobile'}
    <div class="lg:hidden mb-6 rounded-xl border border-border bg-card/70 backdrop-blur-sm">
      <button
        type="button"
        onclick={() => (mobileOpen = !mobileOpen)}
        class="flex w-full items-center justify-between px-4 py-3 text-left text-sm font-semibold text-foreground"
        aria-expanded={mobileOpen}
      >
        <span class="flex items-center gap-2">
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
            <line x1="8" x2="21" y1="6" y2="6" />
            <line x1="8" x2="21" y1="12" y2="12" />
            <line x1="8" x2="21" y1="18" y2="18" />
            <line x1="3" x2="3.01" y1="6" y2="6" />
            <line x1="3" x2="3.01" y1="12" y2="12" />
            <line x1="3" x2="3.01" y1="18" y2="18" />
          </svg>
          <span>{title}</span>
          <span class="rounded-full bg-secondary px-2 py-0.5 font-mono text-[11px] text-muted-foreground">
            {filteredHeadings.length}
          </span>
        </span>
        <svg
          xmlns="http://www.w3.org/2000/svg"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="2"
          stroke-linecap="round"
          stroke-linejoin="round"
          class={`h-4 w-4 text-muted-foreground transition-transform duration-200 ${mobileOpen ? 'rotate-180' : ''}`}
          aria-hidden="true"
        >
          <path d="m6 9 6 6 6-6" />
        </svg>
      </button>

      {#if mobileOpen}
        <nav aria-label="Table of contents" class="border-t border-border px-3 py-3 max-h-72 overflow-y-auto">
          <ul class="space-y-1 border-l border-border/80">
            {#each filteredHeadings as heading (heading.slug)}
              {@const isActive = activeSlug === heading.slug}
              <li>
                <a
                  href={`#${heading.slug}`}
                  onclick={(e) => scrollToHeading(e, heading.slug)}
                  class={`block -ml-px border-l-2 py-1 pr-2 transition-colors ${indentClass(heading.depth)} ${
                    isActive
                      ? 'border-x0-pink text-foreground font-semibold bg-x0-purple/10 rounded-r-md'
                      : 'border-transparent text-muted-foreground hover:border-x0-purple/50 hover:text-foreground'
                  }`}
                >
                  {heading.text}
                </a>
              </li>
            {/each}
          </ul>
        </nav>
      {/if}
    </div>
  {:else}
    <nav
      aria-label="Table of contents"
      class="rounded-xl border border-border bg-card/70 p-4 backdrop-blur-sm shadow-sm"
    >
      <div class="mb-3 flex items-center justify-between">
        <h2 class="flex items-center gap-2 font-mono text-xs font-semibold uppercase tracking-wider text-muted-foreground">
          <span class="inline-block h-2 w-2 rounded-full bg-x0-gradient"></span>
          {title}
        </h2>
        <span class="font-mono text-[11px] text-muted-foreground">
          {filteredHeadings.length}
        </span>
      </div>

      <ul class="space-y-1 border-l border-border/80 max-h-[calc(100vh-16rem)] overflow-y-auto pr-1">
        {#each filteredHeadings as heading (heading.slug)}
          {@const isActive = activeSlug === heading.slug}
          <li>
            <a
              href={`#${heading.slug}`}
              onclick={(e) => scrollToHeading(e, heading.slug)}
              class={`block -ml-px border-l-2 py-1 pr-2 leading-snug transition-all duration-150 ${indentClass(heading.depth)} ${
                isActive
                  ? 'border-x0-pink text-foreground font-semibold bg-x0-purple/10 rounded-r-md'
                  : 'border-transparent text-muted-foreground hover:border-x0-purple/50 hover:text-foreground'
              }`}
            >
              {heading.text}
            </a>
          </li>
        {/each}
      </ul>
    </nav>
  {/if}
{/if}
