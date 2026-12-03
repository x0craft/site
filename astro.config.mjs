import { defineConfig } from 'astro/config';
import mdx from '@astrojs/mdx';
import svelte from '@astrojs/svelte';
import tailwind from '@astrojs/tailwind';
import remarkGithubAlerts from './src/lib/remark-github-alerts.mjs';

export default defineConfig({
  site: 'https://x0craft.com',
  output: 'static',
  integrations: [
    tailwind({
      applyBaseStyles: false,
    }),
    svelte(),
    mdx(),
    // Sitemap generation is disabled during soft launch so search engines do not
    // crawl or index temporary content. To re-enable for public launch:
    //   1. `import sitemap from '@astrojs/sitemap';`
    //   2. Add `sitemap()` back into this `integrations` array
    //   3. Remove `X-Robots-Tag: noindex, nofollow` from `public/_headers` and add `Sitemap:` to `public/robots.txt`
  ],
  markdown: {
    remarkPlugins: [remarkGithubAlerts],
    shikiConfig: {
      themes: {
        light: 'github-light-default',
        dark: 'github-dark-default',
      },
      wrap: true,
    },
  },
});
