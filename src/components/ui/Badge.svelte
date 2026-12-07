<script lang="ts">
  import type { Snippet } from 'svelte';
  import type { HTMLAttributes } from 'svelte/elements';
  import { cn } from '@lib/utils';

  type BadgeVariant = 'default' | 'secondary' | 'outline' | 'purple' | 'orange' | 'pink';

  interface Props extends HTMLAttributes<HTMLSpanElement> {
    variant?: BadgeVariant;
    class?: string;
    children?: Snippet;
  }

  let {
    variant = 'default',
    class: className = '',
    children,
    ...rest
  }: Props = $props();

  const variantClasses: Record<BadgeVariant, string> = {
    default: 'border-primary bg-primary text-primary-foreground',
    secondary: 'border-border bg-secondary text-secondary-foreground',
    outline: 'border-border bg-card text-foreground',
    purple: 'border-border bg-secondary text-accent-purple',
    orange: 'border-border bg-secondary text-accent-orange',
    pink: 'border-border bg-secondary text-accent-pink',
  };
</script>

<span
  class={cn(
    'inline-flex items-center gap-1 rounded border px-2 py-0.5 text-xs font-medium tracking-tight transition-colors focus:outline-none focus:ring-2 focus:ring-ring focus:ring-offset-2',
    variantClasses[variant],
    className
  )}
  {...rest}
>
  {@render children?.()}
</span>
