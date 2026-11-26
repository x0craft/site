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
    default:
      'border-transparent bg-primary text-primary-foreground shadow-sm hover:bg-primary/90',
    secondary:
      'border-transparent bg-secondary text-secondary-foreground hover:bg-secondary/80',
    outline:
      'border-border bg-transparent text-foreground hover:bg-accent/60',
    purple:
      'border-x0-purple/35 bg-x0-purple/12 text-[#7c3aed] dark:text-[#c084fc] dark:bg-x0-purple/15',
    orange:
      'border-x0-orange/35 bg-x0-orange/12 text-[#c2410c] dark:text-[#fb923c] dark:bg-x0-orange/15',
    pink:
      'border-x0-pink/35 bg-x0-pink/12 text-[#be185d] dark:text-[#f472b6] dark:bg-x0-pink/15',
  };
</script>

<span
  class={cn(
    'inline-flex items-center gap-1 rounded-full border px-2.5 py-0.5 text-xs font-medium tracking-tight transition-colors focus:outline-none focus:ring-2 focus:ring-ring focus:ring-offset-2',
    variantClasses[variant],
    className
  )}
  {...rest}
>
  {@render children?.()}
</span>
