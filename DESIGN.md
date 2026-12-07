# Design contract for x0craft.com

This contract governs the visual tokens, typography, layout discipline, privacy boundaries, and prose standards for `x0craft.com`.

## Visual and writing standards

- **Visual discipline:** Follow `heydamir/unslop`, `pbakaus/impeccable`, `anthropics/skills/frontend-design`, `Gesso-Build/anti-slop`, and `nutlope/hallmark`.
- **Writing discipline (`unslop`):** Use sentence-case headings, straight quotes, zero em dashes, zero en dashes in prose, zero AI buzzwords (such as "spearheaded", "fostering", "harness", "seamless", "leverage", "crucial", "showcase", "delve"), and active plain voice. State concrete mechanisms and measured numbers instead of filler adjectives.

## Zero blur and zero slop law

Depth comes solely from solid surface stepping (`Canvas` -> `Surface 1` -> `Surface 2`) and crisp `1px` hairline borders.

Forbidden patterns across all CSS, Tailwind config, SVGs, Astro templates, and Svelte components:

- `blur-*` and `backdrop-blur*`
- `<feGaussianBlur>` and `filter="url(#...)"` glow layers in SVGs
- `drop-shadow` and colored box shadows (`shadow-x0-*`)
- Radial ambient glow blobs (`bg-x0-deep`, `bg-x0-gradient-subtle`)
- `animate-pulse` status dots or decorative shimmer
- `hover:scale-*` and `hover:-translate-y-*` lift transitions
- `transition-all` (transition only explicit properties such as `color`, `background-color`, or `border-color`)
- `bg-clip-text text-transparent` (`text-x0-gradient`)
- Full-bleed rainbow gradient buttons (`bg-x0-gradient`)

## Surface stepping (dark-default and light)

The site renders dark mode (`html.dark`) by default and switches to light mode (`html:not(.dark)`) via `ThemeToggle.svelte` and `localStorage['x0craft-theme']`.

### Dark palette (`html.dark`, default)

| Token | Hex | HSL | Role |
| --- | --- | --- | --- |
| `--background` | `#09090B` | `240 10% 4%` | Page canvas |
| `--card` / `--popover` | `#111114` | `240 8% 7%` | Surface 1 panels |
| `--secondary` / `--muted` / `--accent` | `#18181C` | `240 7% 10%` | Surface 2 wells, chips, hover fills |
| `--border` / `--input` | `#27272E` | `240 8% 16%` | 1px hairline borders |
| `--foreground` | `#F4F4F5` | `240 5% 96%` | Primary ink (18.10:1 on `#09090B`) |
| `--muted-foreground` | `#A1A1AA` | `240 5% 65%` | Secondary ink (7.76:1 on `#09090B`) |
| `--primary` | `#7C3AED` | `262 83% 58%` | Solid primary button fill with `#FFFFFF` ink (5.70:1) |

### Light palette (`html:not(.dark)`)

| Token | Hex | HSL | Role |
| --- | --- | --- | --- |
| `--background` | `#FAFAFA` | `0 0% 98%` | Page canvas |
| `--card` / `--popover` | `#FFFFFF` | `0 0% 100%` | Surface 1 panels |
| `--secondary` / `--muted` / `--accent` | `#F4F4F5` | `240 5% 96%` | Surface 2 wells, chips, hover fills |
| `--border` / `--input` | `#E4E4E7` | `240 6% 90%` | 1px hairline borders |
| `--foreground` | `#111114` | `240 8% 7%` | Primary ink (18.06:1 on `#FAFAFA`) |
| `--muted-foreground` | `#52525B` | `240 5% 34%` | Secondary ink (7.41:1 on `#FAFAFA`) |
| `--primary` | `#6D28D9` | `263 70% 50%` | Solid primary button fill with `#FFFFFF` ink (7.10:1) |

## Restrained accent budget (~5%)

- **Brand gradient signature:** Reserve the purple-to-pink-to-orange gradient strictly for the `\x0` glyph inside the brand mark (`Logo.astro`, `public/assets/x0craft-logo.svg`, `public/favicon.svg`) and optional `2px` hairline accent rules.
- **Primary controls:** Use solid high-contrast surface inversion (`bg-foreground text-background`) or solid `--primary` with `#FFFFFF` ink (`>= 5.70:1` contrast in both modes).
- **Semantic focal and link accents (WCAG AA+ verified):**

| Token | Light hex | Light contrast on `#FAFAFA` / `#FFFFFF` | Dark hex | Dark contrast on `#09090B` / `#111114` |
| --- | --- | --- | --- | --- |
| `--accent-purple` | `#5B21B6` | `8.61:1` / `8.98:1` | `#C4B5FD` | `10.78:1` / `10.21:1` |
| `--accent-pink` | `#9D174D` | `7.55:1` / `7.88:1` | `#F472B6` | `7.51:1` / `7.12:1` |
| `--accent-orange` | `#9A3412` | `7.00:1` / `7.31:1` | `#FB923C` | `8.79:1` / `8.33:1` |
| `--accent-emerald` | `#047857` | `5.25:1` / `5.48:1` | `#34D399` | `10.35:1` / `9.80:1` |

## Typography and layout

- **Self-hosted fonts only:** `@fontsource/ibm-plex-sans` (weights 400, 500, 600, 700) for UI and prose, and `@fontsource/jetbrains-mono` (weights 400, 500, 600, 700) for code, timestamps, `\x0craft`, and numeric data. Zero external font CDN requests so `font-src 'self' data:` in `public/_headers` holds without exception.
- **Tabular figures:** Apply `font-variant-numeric: tabular-nums` to `time`, `table`, and `.tabular-nums`.
- **Prose measure:** Cap long-form reading columns at `max-w-[68ch]`.
- **Tight radii:** `--radius` is `0.5rem` (`8px`). `rounded-md` (`calc(var(--radius) - 2px)` = `6px`) is the maximum panel radius, and `rounded` (`4px`) applies to small chips and inline code.
- **Editorial structure:** Prefer `1px` `divide-y` editorial rows over floating `rounded-2xl` bento card grids. Do not add decorative `0x01 //` hex eyebrow prefixes to section headers.

## Alerts, code blocks, and print

- **GitHub alerts (`.gh-alert*`):** Solid `1px` tinted borders with a `4px` left accent bar, `rounded-r-md rounded-l-sm`, zero drop shadows, and AA+ text contrast in both modes.
- **Code blocks (Shiki dual-theme):** `github-light-default` and `github-dark-default` inside `rounded-md` `1px` bordered containers with zero shadow.
- **Print (`@media print`):** Forces `#FFFFFF` canvas and `#111114` ink across `html`, `body`, and `.dark`, stripping all box and text shadows.

## Anonymity and link accuracy

- **`src/data/cv.ts`:** Never publish uniquely identifying biographical fingerprints. Keep timeframes to year-only ranges (`2014 - 2026`), omit exact headcounts, M&A stock-exchange or private-equity histories, dollar deal sizes, specific storage volumes, proprietary vendor or employer names, graduation year, degree major, and specific clearance levels.
- **`src/data/projects.ts`:** Link only live deployed destinations (`https://vaeljs.com`, `https://neotales.dev/products/*`, `https://neotales.dev/libraries/*`) and real `github.com/neotales/*` repositories. Never keep dead placeholder `docsUrl` domains.

## Unit 2 refactoring checklist (Astro and Svelte)

When refactoring `.astro` and `.svelte` files against this contract:

1. Remove `bg-x0-deep` radial backdrop layer in `src/layouts/BaseLayout.astro`.
2. Remove `backdrop-blur*` from `Header.astro`, `SearchModal.svelte`, `TableOfContents.svelte`, `BlogPostLayout.astro`, `index.astro`, `404.astro`, `docs/[slug].astro`, `docs/category/[category].astro`, `s/index.astro`, and `s/[id].astro`.
3. Remove `blur-*`, `<feGaussianBlur>`, `filter="url(#...)"`, and `hover:scale-*` from `Logo.astro` and `AnimeAvatar.astro`.
4. Replace all `bg-x0-gradient`, `text-x0-gradient`, `animate-pulse`, `hover:-translate-y-*`, `shadow-x0-*`, `transition-all`, `rounded-2xl`/`rounded-3xl` cards, and `0x01 //` hex eyebrows across `src/pages/*` and `src/components/*`.
