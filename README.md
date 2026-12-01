# Arafat Rahman Siam — Portfolio

My personal portfolio. Built with Astro and Tailwind CSS, in the style of
https://jzitnik.dev/en/ — dark, static, almost no JavaScript.

## Run it

```bash
npm ci
npm run dev
```

## Build it

```bash
npm run build
```

## Deploy

The site URL is set in `astro.config.mjs` to the repo's default Vercel
address, `https://altrfolio.vercel.app`. If the Vercel project name differs,
change it there (it only feeds the sitemap). Then deploy the `dist/` output
on Vercel as a static site.

## Content

All content lives in `src/data/portfolio.ts`: work (UniBase, DevShongjog,
DesiCrates), personal projects (FactoryMatch, Monkey, Black Flag), the
skills list, and the education timeline. See `PLAN.md` for the build plan
(PR-01 to PR-07) behind this site.
