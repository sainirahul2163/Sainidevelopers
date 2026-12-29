import { defineConfig } from 'astro/config';
import sitemap from '@astrojs/sitemap';
export default defineConfig({
  site: 'https://sainidevelopers.com',
  trailingSlash: 'always',
  build: { inlineStylesheets: 'auto' },
  integrations: [sitemap()],
});
