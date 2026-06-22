# Pangolin Journeys

A boutique **slow-travel** website for Nepal — landing page, destinations, ways
to travel, journeys, and supporting pages. Built as a static, dependency-free
site: plain HTML, one shared stylesheet, one small script. No build step.

> Personal project. Not affiliated with the real Pangolin Journeys company; the
> brand name and logo are used for a design/redesign exercise.

## Running it

It's a static site, so any local server works. The repo ships a preview config
for the Python server on port **8765**:

```bash
python3 -m http.server 8765
# then open http://localhost:8765/index.html
```

Or just open `index.html` directly in a browser — all links are relative.

## Structure

```
index.html                              Landing page (self-contained styles/script)
site.css                                Shared design system (tokens, header, footer, components)
site.js                                 Shared behaviour (header scroll, mobile nav, carousels, reveals)

about.html  contact.html                Brand + contact
destinations.html                       Destination grid + Featured Journeys
ways-to-travel.html                     The six ways to travel
faqs.html                               Pre-trip guides + FAQs

# Destination detail pages
everest.html  annapurna.html  langtang.html  manaslu.html
mustang.html  chitwan.html  kathmandu-valley.html  remote-nepal.html

# Journey detail pages
nar-phu-valley-trek.html        upper-mustang-forbidden-trek.html
chitwan-national-park-wildlife-trip.html
pottery-making-and-heritage.html  day-retreat-in-kathmandu.html
kathmandu-valley-heritage-tour.html

PRODUCT.md                              Strategic context (register, audience, principles)
.claude/launch.json                     Preview-server config
```

## Design

- **Type:** Cormorant Garamond (display/body) + DM Mono (labels)
- **Palette:** deep green `#013631`, gold `#FEEDA7`, cream `#FBF8EE`, olive `#465B2D`
- **Heroes:** full-viewport, 4K imagery with responsive `srcset`, transparent
  header that solidifies on scroll
- **Motion:** position-based scroll reveals and press feedback, all gated behind
  `prefers-reduced-motion`

## Image credits

Photography is served from [Unsplash](https://unsplash.com) (hotlinked,
optimised via Unsplash's CDN). The Pangolin Journeys wordmark/logo is loaded
from the original brand site. No image binaries are committed to this repo.
