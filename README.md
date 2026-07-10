# Pangolin Journeys

A boutique **slow-travel** website for Nepal — landing page, destinations, ways
to travel, journeys, and supporting pages. A **Node.js CMS application**:
**Strapi 5** is the headless CMS (all page content is editable from its admin
panel) and an **Express + Nunjucks** app server-side renders the site. The
templates preserve the original design system exactly.

> Personal project. Not affiliated with the real Pangolin Journeys company; the
> brand name and logo are used for a design/redesign exercise.

## Running it

Two processes: the CMS (`cms/`, port 1337) and the SSR frontend (`web/`, port 3000).

```bash
# 1. CMS — Strapi 5 with SQLite
cd cms
npm install
npm run develop           # http://localhost:1337 — seeds all content on first boot

# 2. Frontend — Express + Nunjucks SSR
cd ../web
npm install
npm start                 # http://localhost:3000
```

On first boot Strapi automatically:

- seeds every content type from `cms/data/*.json` (the content extracted from
  the original static pages), and
- grants the public role read access to the content APIs (plus create on
  contact submissions), so the frontend needs no API token.

To edit content, open `http://localhost:1337/admin`, register the first admin
user, and edit Destinations, Journeys, Ways to Travel, Guides and FAQs.
Entries use draft & publish — only published entries appear on the site.

## Structure

```
cms/                       Strapi 5 (SQLite in cms/.tmp/data.db)
  src/api/                 way, destination, journey, guide, faq,
                           contact-submission (schema + core routes/controllers)
  src/components/shared/   fact, list-item, principle, itinerary-day, gallery-image
  src/index.js             bootstrap: public permissions + first-run seeding
  data/*.json              seed content extracted from the original static pages
web/                       Express + Nunjucks SSR frontend
  server.js                routes (same URL structure as the original site)
  lib/strapi.js            Strapi REST client + template-shape normalisers
  views/*.html             Nunjucks page templates (home is self-contained
                           per the design; base.html holds header/footer/nav)
  static/css/  static/js/  site.css, site.js, and per-page-type CSS

# Original static pages are kept at the repo root for reference only
# (index.html, everest.html, …); they are no longer served.

PRODUCT.md                 Strategic context (register, audience, principles)
.claude/launch.json        Preview-server config (web on 3000, cms on 1337)
```

## Environment

- `web/`: `STRAPI_URL` (default `http://127.0.0.1:1337`), `PORT` (default
  `3000`), `CACHE_TTL_MS` (content cache, default `30000`).
- `cms/`: see `cms/.env.example` (dev secrets are generated in `cms/.env`);
  `CONTACT_NOTIFY_EMAIL` sets where contact-form notifications go once an
  email provider is configured.

## Design

- **Type:** Cormorant Garamond (display/body) + DM Mono (labels)
- **Palette:** deep green `#013631`, gold `#FEEDA7`, cream `#FBF8EE`, olive `#465B2D`
- **Heroes:** full-viewport, 4K imagery with responsive `srcset`, transparent
  header that solidifies on scroll
- **Motion:** position-based scroll reveals and press feedback, all gated behind
  `prefers-reduced-motion`

## Image credits

All imagery is self-hosted from `web/static/img/`. The photography was
sourced from [Unsplash](https://unsplash.com) and the Pangolin Journeys
wordmark/logo from the original brand site
(`web/scripts/localize-images.py` downloaded them and rewrote the
references; re-run it if new remote image URLs are ever added).
