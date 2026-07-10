'use strict';

/**
 * Pangolin Journeys — SSR frontend.
 *
 * Express + Nunjucks server rendering the site from Strapi content.
 * URL structure mirrors the original site exactly.
 */

const path = require('path');
const express = require('express');
const nunjucks = require('nunjucks');
const api = require('./lib/strapi');

const app = express();
const PORT = Number(process.env.PORT || 3000);

const env = nunjucks.configure(path.join(__dirname, 'views'), {
  autoescape: true,
  express: app,
  noCache: process.env.NODE_ENV !== 'production',
});

// `intcomma`: 2350 -> "2,350".
env.addFilter('intcomma', (value) =>
  value === null || value === undefined ? '' : Number(value).toLocaleString('en-US')
);

app.use('/static', express.static(path.join(__dirname, 'static'), { maxAge: '1d' }));
app.use(express.urlencoded({ extended: false }));

/** Wrap async route handlers so rejections hit the error middleware. */
const route = (fn) => (req, res, next) => fn(req, res, next).catch(next);

// ---------------------------------------------------------------------------
// Pages
// ---------------------------------------------------------------------------

app.get('/', route(async (req, res) => {
  const [destinations, ways, featuredJourneys] = await Promise.all([
    api.getDestinations(),
    api.getWays(),
    api.getJourneys({ featured: true }),
  ]);
  res.render('home.html', {
    destinations,
    ways,
    featured_journeys: featuredJourneys,
  });
}));

app.get('/destinations', route(async (req, res) => {
  const [destinations, journeys] = await Promise.all([
    api.getDestinations(),
    api.getJourneys({ featured: true }),
  ]);
  const featured = destinations.find((d) => d.is_featured) || null;
  const others = featured
    ? destinations.filter((d) => d.slug !== featured.slug)
    : destinations;
  res.render('destination_list.html', { featured, destinations: others, journeys });
}));

app.get('/destinations/:slug', route(async (req, res) => {
  const destination = await api.getDestination(req.params.slug);
  if (!destination) return notFound(res);
  const journeys = await api.getJourneys({ destinationSlug: destination.slug });
  res.render('destination_detail.html', { destination, journeys });
}));

app.get('/ways-to-travel', route(async (req, res) => {
  res.render('way_list.html', { ways: await api.getWays() });
}));

app.get('/ways-to-travel/:slug', route(async (req, res) => {
  const way = await api.getWay(req.params.slug);
  if (!way) return notFound(res);
  const journeys = await api.getJourneys({ waySlug: way.slug });
  res.render('way_detail.html', { way, journeys });
}));

app.get('/journeys/:slug', route(async (req, res) => {
  const journey = await api.getJourney(req.params.slug);
  if (!journey) return notFound(res);
  res.render('journey_detail.html', { journey });
}));

app.get('/faqs', route(async (req, res) => {
  const [guides, faqs] = await Promise.all([api.getGuides(), api.getFaqs()]);
  res.render('faqs.html', { guides, faqs });
}));

app.get('/about', (req, res) => res.render('about.html'));

// ---------------------------------------------------------------------------
// Contact form
// ---------------------------------------------------------------------------

const INTEREST_CHOICES = [
  'Treks',
  'Culture',
  'Wildlife',
  'City Tours',
  'Experiences',
  'Wellness Retreat',
  'Not sure yet',
];

const SUCCESS_MESSAGE =
  "Thank you — your message is on its way. We'll be in touch soon.";

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

function validateContact(body) {
  const form = {
    name: (body.name || '').trim(),
    email: (body.email || '').trim(),
    interest: (body.interest || '').trim(),
    timing: (body.timing || '').trim(),
    message: (body.message || '').trim(),
  };
  const errors = {};

  if (!form.name) errors.name = 'This field is required.';
  else if (form.name.length < 2) errors.name = 'Please enter your name.';

  if (!form.email) errors.email = 'This field is required.';
  else if (!EMAIL_RE.test(form.email)) errors.email = 'Enter a valid email address.';

  if (form.interest && !INTEREST_CHOICES.includes(form.interest)) {
    errors.interest = 'Select a valid choice.';
  }

  if (!form.message) errors.message = 'This field is required.';
  else if (form.message.length < 10) {
    errors.message = 'Please tell us a little more so we can help.';
  }

  return { form, errors };
}

app.get('/contact', (req, res) => {
  res.render('contact.html', {
    form: {},
    errors: {},
    messages: 'sent' in req.query ? [SUCCESS_MESSAGE] : [],
    interest_choices: INTEREST_CHOICES,
  });
});

app.post('/contact', route(async (req, res) => {
  const { form, errors } = validateContact(req.body);
  if (Object.keys(errors).length > 0) {
    return res.status(422).render('contact.html', {
      form,
      errors,
      messages: [],
      interest_choices: INTEREST_CHOICES,
    });
  }
  await api.createContactSubmission(form);
  res.redirect('/contact/?sent=1');
}));

// ---------------------------------------------------------------------------
// Errors
// ---------------------------------------------------------------------------

function notFound(res) {
  res.status(404).send('<h1>Not Found</h1><p>The requested resource was not found on this server.</p>');
}

app.use((req, res) => notFound(res));

// eslint-disable-next-line no-unused-vars
app.use((err, req, res, next) => {
  console.error(err);
  res
    .status(502)
    .send('<h1>Content unavailable</h1><p>The CMS could not be reached. Is Strapi running?</p>');
});

app.listen(PORT, () => {
  console.log(`Pangolin Journeys web ready on http://localhost:${PORT} (CMS: ${api.STRAPI_URL})`);
});
