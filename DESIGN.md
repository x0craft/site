# Design contract for x0craft.com

This contract governs the visual tokens, multi-theme CSS Zen Garden switching, typography, layout discipline, privacy boundaries, and prose standards for `x0craft.com`.

## Visual and writing standards

- **Visual discipline:** Follow `heydamir/unslop`, `pbakaus/impeccable`, `anthropics/skills/frontend-design`, `Gesso-Build/anti-slop`, and `nutlope/hallmark`.
- **Writing discipline (`unslop`):** Use sentence-case headings, straight quotes, zero em dashes, zero en dashes in prose, zero AI buzzwords (such as "spearheaded", "fostering", "harness", "seamless", "leverage", "crucial", "showcase", "delve"), and active plain voice. State concrete mechanisms and measured numbers instead of filler adjectives.
- **No roleplay bleed:** Keep all technical, documentation, and CV prose strictly factual. Theme skins transform surfaces, typography, and optional theme-gated illustrations only.

## Zero blur, zero cyan, and zero slop law

Depth comes solely from solid surface stepping (`Canvas` -> `Surface 1` -> `Surface 2`), `1px` hairline borders, or crisp `0px`-blur stepped pixel shadows inside the two HD-2D RPG themes.

Forbidden patterns across all CSS, Tailwind config, SVGs, Astro templates, and Svelte components:

- `blur-*`, `backdrop-blur*`, `backdrop-filter`, and `filter: blur(...)`
- `<feGaussianBlur>` and `filter="url(#...)"` glow layers in SVGs
- `drop-shadow` and colored blurred box shadows (`shadow-x0-*`)
- Cyan hues (`170deg - 200deg`) across surfaces, inks, lights, or links
- Radial ambient glow blobs (`bg-x0-deep`, `bg-x0-gradient-subtle`)
- `animate-pulse` status dots or decorative shimmer
- `hover:scale-*` and `hover:-translate-y-*` lift transitions
- `transition-all` (transition only explicit properties such as `color`, `background-color`, or `border-color`)
- `bg-clip-text text-transparent` (`text-x0-gradient`)
- Full-bleed rainbow gradient buttons (`bg-x0-gradient`)

## Seven-theme CSS Zen Garden system

Themes are controlled via `data-x0-theme` on `<html>`, defaulting to `christmas` as the current seasonal default (`obsidian-dark` remains selectable alongside all 7 themes), persisted in `localStorage['x0craft-theme-v2']` (migrating legacy `x0craft-theme` values `'dark'` -> `'obsidian-dark'` and `'light'` -> `'silver-light'`), and switched via `<ThemeSelect />` (`src/components/ThemeSelect.astro`) and the blocking pre-paint initializer in `src/layouts/BaseLayout.astro`. Metadata and asset paths live in `src/data/themes.ts`.

### Theme roster and mathematically verified WCAG 2.1 AA+ contrast (`>= 4.5:1`)

| Theme ID | Label | Mode | Swatch | Canvas | Card | Secondary | Border | Primary / Ink (Ratio) | Ink / Muted Ink | Min Accent Contrast on Secondary |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `obsidian-dark` | Obsidian Dark | dark | `#C084FC` | `#060608` | `#111116` | `#1B1B22` | `#32323E` | `#7C3AED` / `#FFFFFF` (`5.70:1`) | `#E6E6EE` (`16.31:1`) / `#A2A2B2` (`6.81:1`) | `6.46:1` |
| `silver-light` | Silver Light | light | `#5B21B6` | `#F6F6F9` | `#FFFFFF` | `#EAEAEF` | `#D4D4DF` | `#6D28D9` / `#FFFFFF` (`7.10:1`) | `#101016` (`17.58:1`) / `#52525E` (`6.42:1`) | `4.57:1` |
| `graphite-ember` | Carbon Ember | dark | `#FB923C` | `#090A0C` | `#121418` | `#1B1E24` | `#2E333E` | `#C2410C` / `#FFFFFF` (`5.18:1`) | `#E5E7EC` (`16.01:1`) / `#9DA3B0` (`6.60:1`) | `6.30:1` |
| `amethyst-slate` | Nocturne Plum | dark | `#F472B6` | `#0B0810` | `#14101D` | `#1E182B` | `#352C4C` | `#7C3AED` / `#FFFFFF` (`5.70:1`) | `#F0ECF8` (`17.09:1`) / `#ADA5C2` (`7.32:1`) | `6.50:1` |
| `black-mage` | Black Mage HD-2D | dark | `#A78BFA` | `#0E0A18` | `#140F22` | `#1E1730` | `#7A63A8` | `#6D28D9` / `#FAF8FF` (`6.74:1`) | `#F2EEF9` (`17.09:1`) / `#B6AEC8` (`8.09:1`) | `6.50:1` |
| `white-mage` | White Mage HD-2D | light | `#BE123C` | `#F4EFE4` | `#FAF7F0` | `#ECE5D5` | `#9E7428` | `#9D174D` / `#FFFFFF` (`7.88:1`) | `#1A1420` (`15.72:1`) / `#52485C` (`6.86:1`) | `5.82:1` |
| `christmas` (default) | Christmas | dark | `#DC2626` | `#07110D` | `#0E1B15` | `#152820` | `#254034` | `#B91C1C` / `#FFFFFF` (`6.47:1`) | `#F4F7F5` (`17.78:1`) / `#A8BCB2` (`7.74:1`) | `5.75:1` |

### Semantic focal and link accents

- **`obsidian-dark`:** `--accent-purple: #C084FC`, `--accent-orange: #FB923C`, `--accent-pink: #F472B6`, `--accent-emerald: #34D399`
- **`silver-light`:** `--accent-purple: #5B21B6`, `--accent-orange: #9A3412`, `--accent-pink: #9D174D`, `--accent-emerald: #047857`
- **`graphite-ember` / `amethyst-slate` / `black-mage`:** `--accent-purple: #C4B5FD`, `--accent-orange: #FB923C`, `--accent-pink: #F472B6`, `--accent-emerald: #34D399`
- **`white-mage`:** `--accent-purple: #5B21B6`, `--accent-orange: #9A3412`, `--accent-pink: #9D174D`, `--accent-emerald: #065F46` (chosen so secondary `#ECE5D5` badges stay above `6.1:1`)
- **`christmas`:** `--accent-purple: #C4B5FD`, `--accent-orange: #FBBF24`, `--accent-pink: #FB7185`, `--accent-emerald: #4ADE80`

## HD-2D RPG isolation (`black-mage` and `white-mage`)

- **Strict CSS isolation:** All RPG textures, 9-slice frames, `0px` radii, `Newsreader` headings (`h1` - `h4`), `Silkscreen` HUD controls (`button`, `th`, nav tiles, `<x0-theme-select>`), and diorama visibility classes (`.rpg-only*`, `.rpg-bm-only*`, `.rpg-wm-only*`) are strictly scoped under `:root[data-x0-theme="black-mage"]` and `:root[data-x0-theme="white-mage"]`. The 4 clean themes receive zero RPG CSS bleed.
- **Fixed biome backdrops:** `bg-black-mage-overworld.webp` (`black-mage`) and `bg-white-mage-overworld.webp` (`white-mage`) render behind opaque woven 9-slice windows (`.rpg-panel`, `.rpg-subpanel`, `.rpg-plaque`, `.rpg-plaque-sm`) using `frame-*-9slice.png` (`14px`) and `frame-*-sub-9slice.png` (`10px`) with stepped `0px`-blur shadows.
- **High-contrast White Mage HUD:** Navigation links, search trigger, and theme select in `white-mage` use `#FAF7F0` ivory tiles with `#1A1420` ink (`16.85:1`) and `#9E7428` borders; active navigation links use crimson `#9D174D` with `#FFFFFF` ink (`7.88:1`). Recessed light code blocks use `#F2EBDC` with `2px solid #9E7428` borders and `github-light-default` syntax colors (`#8250DF` mapped to `#6D28D9` and `#6E7781` mapped to `#57606A`).
- **Diorama scenes (`src/components/RpgSceneBanner.astro`):** Hero and compact footer scenes render `scene-black-mage-{hero,footer}.webp` and `scene-white-mage-{hero,footer}.webp` with crisp HD-2D sprites and props (`sprite-black-mage.png`, `sprite-white-mage.png`, `sprite-arcane-familiar.png`, `prop-brazier.png`, `prop-grimoire.png`, `prop-chest.png`, `prop-sanctuary-chalice.png`).

## Christmas theme isolation (`christmas`)

All festive effects are gated strictly to `:root[data-x0-theme="christmas"]` via `.xmas-only*` (`display: none` in all other 6 themes and `@media print`):

1. **Ambient and pointer-wake snowfall (`src/components/XmasSnow.astro`):** `#x0-snow-canvas` draws crisp unblurred 6-point snow crystals and dots (`requestAnimationFrame`), runs only when `document.documentElement.dataset.x0Theme === 'christmas'` and `document.hidden === false`, cancels RAF and clears listeners immediately on theme change, and renders a static snow field under `prefers-reduced-motion: reduce`.
2. **Holiday string lights (`src/components/XmasLights.astro`):** Full-width repeating SVG garland with brass sockets and zero-cyan teardrop bulbs (`#E53E49`, `#F5C84C`, `#3CD470`, `#F28D42`, `#4E82F5`, `#FFF3CF`) docked below `<Header />` using 4-phase `opacity`-only twinkle keyframes (static under `prefers-reduced-motion: reduce`).
3. **Snow caps on `\x0craft` logo (`src/components/brand/Logo.astro`):** Crisp vector SVG snow drifts and icicles (`#F8FAFC` and `#CBD5E1`) layered cleanly over the icon badge and wordmark with zero blur and zero layout shift.
4. **Winter cabin dioramas (`src/components/XmasSceneBanner.astro`):** `scene-winter-night.webp` with `reindeer.png` and `santa.png` rendered in the hero (`src/pages/index.astro`) and compact footer (`src/layouts/BaseLayout.astro`), alongside custom character art (`x0craft-christmas-standing.webp`, `avatar-christmas.webp`, `x0craft-banner-christmas.webp`).

## Restrained accent budget and typography

- **Brand gradient signature:** Reserve the purple-to-pink-to-orange gradient strictly for the `\x0` glyph inside the brand mark (`Logo.astro`, `public/assets/x0craft-logo.svg`, `public/favicon.svg`).
- **Self-hosted fonts only:** `@fontsource/ibm-plex-sans` (400, 500, 600, 700) for UI and prose, `@fontsource/jetbrains-mono` (400, 500, 600, 700) for code, timestamps, and numeric data, `@fontsource/newsreader` (500, 600, 700) for RPG theme headings, and `@fontsource/silkscreen` (400, 700) for RPG HUD controls. Zero external font CDN requests so `font-src 'self' data:` in `public/_headers` holds without exception.
- **Tabular figures and measure:** Apply `font-variant-numeric: tabular-nums` to `time`, `table`, and `.tabular-nums`. Cap long-form prose columns at `max-w-[68ch]`.

## Alerts, code blocks, and print

- **GitHub alerts (`.gh-alert*`):** Solid `1px` tinted borders with a `4px` left accent bar, `rounded-r-md rounded-l-sm`, zero drop shadows, zero cyan, and AA+ text contrast across light and dark modes.
- **Code blocks (Shiki dual-theme):** `github-light-default` and `github-dark-default` inside bordered containers with zero shadow.
- **Print (`@media print`):** Forces `#FFFFFF` paper, `#111114` ink, and `IBM Plex Sans` across all 7 themes (including `black-mage`, `white-mage`, and `christmas`), strips background images, `border-image` frames, shadows, and hides `.rpg-*only*` / `.xmas-only*` decorative layers.

## Anonymity and link accuracy

- **`src/data/cv.ts`:** Never publish uniquely identifying biographical fingerprints. Keep timeframes to year-only ranges (`2014 - 2026`), omit exact headcounts, M&A stock-exchange or private-equity histories, dollar deal sizes, specific storage volumes, proprietary vendor or employer names, graduation year, degree major, and specific clearance levels.
- **`src/data/projects.ts`:** Link only live deployed destinations (`https://vaeljs.com`, `https://neotales.dev/products/*`, `https://neotales.dev/libraries/*`) and real `github.com/neotales/*` repositories.
