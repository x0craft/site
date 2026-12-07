<script lang="ts">
  import type { Snippet } from 'svelte';
  import type { HTMLAttributes } from 'svelte/elements';
  import { cn } from '@lib/utils';

  interface Props extends HTMLAttributes<HTMLDivElement> {
    hover?: boolean;
    class?: string;
    children?: Snippet;
  }

  let {
    hover = false,
    class: className = '',
    children,
    ...rest
  }: Props = $props();
</script>

<div
  class={cn(
    'rounded-md border border-border bg-card text-card-foreground',
    hover && 'transition-colors hover:bg-secondary',
    className
  )}
  {...rest}
>
  {@render children?.()}
</div>
