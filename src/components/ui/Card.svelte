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
    'rounded-xl border border-border bg-card text-card-foreground shadow-sm',
    hover &&
      'transition-all duration-200 hover:-translate-y-0.5 hover:border-x0-purple/50 hover:shadow-md hover:shadow-x0-purple/10',
    className
  )}
  {...rest}
>
  {@render children?.()}
</div>
