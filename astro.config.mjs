import { defineConfig } from 'astro/config';
import tailwindcss from '@tailwindcss/vite';
import sitemap from "@astrojs/sitemap";
// https://astro.build/config
export default defineConfig({
  vite: {
    plugins: [tailwindcss()],
  },

  // Astro 7 changed the compressHTML default from true to 'jsx'. The old
  // default is kept so inline-element whitespace renders as it did in v6.
  compressHTML: true,

  site: 'https://altrfolio.vercel.app',
  integrations: [sitemap()]
});