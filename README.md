# Pangolin Journeys

A boutique **slow-travel** website for Nepal — landing page, destinations, ways
to travel, journeys, and supporting pages. Now a **Django 5** application: all
page content lives in the database and is editable from the Django admin, while
the templates preserve the original design system.

> Personal project. Not affiliated with the real Pangolin Journeys company; the
> brand name and logo are used for a design/redesign exercise.

## Running it

```bash
python3 -m venv venv
./venv/bin/python -m pip install -r requirements.txt
./venv/bin/python manage.py migrate
./venv/bin/python manage.py seed_content      # loads all content from journeys/seed_data/*.json
./venv/bin/python manage.py runserver 8765
# then open http://localhost:8765/
```

`seed_content` is idempotent — re-run it any time to refresh content from the
JSON in `journeys/seed_data/`.

To manage content in the admin, create a superuser and visit `/admin/`:

```bash
./venv/bin/python manage.py createsuperuser
```

Tests:

```bash
./venv/bin/python manage.py test
```

### Settings via environment

`config/settings.py` reads these (with dev-safe defaults):
`DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS`,
`DJANGO_EMAIL_BACKEND`, `CONTACT_NOTIFY_EMAIL`. The contact form uses the
console email backend in development.

## Structure

```
config/                  Django project (settings, root urlconf, wsgi/asgi)
journeys/                Main app
  models.py              Destination, Journey, ItineraryDay, Principle,
                         GalleryImage, WayToTravel, Guide, FAQ, ContactSubmission
  views.py  urls.py      Function views + URLconf (namespace "journeys")
  forms.py               ContactForm (ModelForm)
  admin.py               Admin with inlines for itinerary/gallery/principles
  management/commands/seed_content.py   Loads seed_data/*.json into the DB
  seed_data/*.json       Content extracted from the original static pages
templates/
  base.html              Shared header / footer / mobile nav
  journeys/*.html        Page templates (home is self-contained per the design)
static/css/  static/js/  site.css, site.js, and per-page-type CSS

# Original static pages are kept at the repo root for reference only
# (index.html, everest.html, …); they are no longer served.

PRODUCT.md               Strategic context (register, audience, principles)
.claude/launch.json      Preview-server config (Django runserver on 8765)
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
