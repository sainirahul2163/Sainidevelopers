# Saini Developers website

The website of Saini Developers, tile, granite and marble contractors in Pune. It is a static site built with [Astro](https://astro.build): 23 pages, 4 calculators, no database and no secret keys.

## Run it

You need Node.js 22.23.4 or newer.

```bash
npm install
npm run dev      # work on it at http://localhost:4321
npm run build    # make the finished site in dist/
npm run preview  # look at the finished site
```

`npm run check:pages` (after a build, needs Python 3) checks page titles, descriptions, headings, image text and links.

## Put it online

Any static host works (Vercel, Netlify, Cloudflare Pages). Build command `npm run build`, output folder `dist`. The site's address is set in `astro.config.mjs`, `src/data/site.ts` and `public/robots.txt`.

## Change things

| What | Where |
| --- | --- |
| Phone numbers, email, address, builders, projects, areas | `src/data/site.ts` |
| Builder logos | `builderLogos` in `src/data/site.ts`, pictures in `public/img/builders` |
| Service page text | `src/data/content.ts` |
| Guides | `src/data/guides.ts` |
| Google search data (schema) | `src/data/schema.ts` |
| Home page | `src/pages/index.astro` |
| Colours, type, layout | `src/styles/global.css` |
| Before and after sliders | `src/components/BeforeAfter.astro`, pictures `bathroom`, `bathroom-old`, `kitchen`, `kitchen-old` in `public/img` |
| Tile ideas film | `src/components/TileIdeas.astro`, `public/video/tile-ideas.mp4` and its first picture `tile-ideas.webp` |
| Home page film | `public/video/` |

- **Office address:** fill in `address` in `src/data/site.ts`. It then shows on the contact page, in the footer and in the search data.
- **New project:** copy a block in `projects` in `src/data/site.ts`, and put `<name>-720.webp` and `<name>-1440.webp` in `public/img`.
- **New film:** replace `hero.mp4` (wide, 16:9) and `hero-m.mp4` (phone, about 5:6), and replace `hero.webp` and `hero-m.webp` with the first frame of each. Keep the files under about 3 MB and without sound.

## Pictures and film

The home page film, the rooms and the floor animation are 3D renders made for this site. They are not photos of finished projects, so don't caption them as such. The tile ideas film was supplied by the business and shows design ideas, not finished jobs. The Ace Atmosphere picture is the builder's artist's impression.

The Blender scripts are in `render/`. You don't need them to run or change the site. `render/render.sh` lists every step in order, and `tools/assets.py` turns the results into web files.

The builders' logos belong to those companies and are shown only to say who the business has worked with. Lodha, Godrej Properties and VTP Realty come from the companies' own websites. The Jhamtani and Gera files come from a property listing site and match the logos those companies use themselves. Ask each builder before the site goes live.

The font is Mona Sans, under the SIL Open Font License (`public/fonts/OFL.txt`).
