'use strict';

/**
 * Strapi REST client + normalisers.
 *
 * The Nunjucks templates were ported 1:1 from the original site, so this
 * layer reshapes Strapi's responses into the exact context shape the
 * templates expect: repeatable `shared.list-item` components become plain
 * string arrays, and every entry gets a `url` property.
 */

const STRAPI_URL = process.env.STRAPI_URL || 'http://127.0.0.1:1337';
const CACHE_TTL_MS = Number(process.env.CACHE_TTL_MS ?? 30_000);

// Tiny TTL cache so a burst of page views doesn't hammer the CMS.
const cache = new Map();

async function fetchAPI(path) {
  const now = Date.now();
  const hit = cache.get(path);
  if (hit && now - hit.time < CACHE_TTL_MS) return hit.data;

  const res = await fetch(`${STRAPI_URL}/api${path}`);
  if (!res.ok) {
    const err = new Error(`Strapi request failed (${res.status}): ${path}`);
    err.status = res.status;
    throw err;
  }
  const { data } = await res.json();
  cache.set(path, { time: now, data });
  return data;
}

/** shared.list-item[] -> string[] */
const texts = (items) => (items || []).map((item) => item.text);

function normalizeWay(way) {
  if (!way) return null;
  return {
    ...way,
    url: `/ways-to-travel/${way.slug}/`,
    facts: way.facts || [],
    at_glance: texts(way.at_glance),
    principles: way.principles || [],
  };
}

function normalizeDestination(dest) {
  if (!dest) return null;
  return {
    ...dest,
    url: `/destinations/${dest.slug}/`,
    facts: dest.facts || [],
    at_glance: texts(dest.at_glance),
    dont_miss: texts(dest.dont_miss),
    know_before: texts(dest.know_before),
    principles: dest.principles || [],
    gallery: dest.gallery || [],
  };
}

function normalizeJourney(journey) {
  if (!journey) return null;
  return {
    ...journey,
    url: `/journeys/${journey.slug}/`,
    facts: journey.facts || [],
    card_meta: journey.card_meta || [],
    highlights: texts(journey.highlights),
    whats_included: texts(journey.whats_included),
    not_included: texts(journey.not_included),
    itinerary_days: journey.itinerary_days || [],
    gallery: journey.gallery || [],
    way: normalizeWay(journey.way),
    destination: normalizeDestination(journey.destination),
  };
}

const WAY_POPULATE =
  'populate[facts]=true&populate[at_glance]=true&populate[principles]=true';

const DEST_POPULATE =
  'populate[facts]=true&populate[at_glance]=true&populate[principles]=true' +
  '&populate[gallery]=true&populate[dont_miss]=true&populate[know_before]=true';

const JOURNEY_CARD_POPULATE =
  'populate[card_meta]=true' +
  '&populate[way][fields][0]=name&populate[way][fields][1]=slug' +
  '&populate[destination][fields][0]=name&populate[destination][fields][1]=slug';

const JOURNEY_FULL_POPULATE =
  JOURNEY_CARD_POPULATE +
  '&populate[facts]=true&populate[highlights]=true' +
  '&populate[whats_included]=true&populate[not_included]=true' +
  '&populate[itinerary_days]=true&populate[gallery]=true';

async function getWays() {
  const data = await fetchAPI(`/ways?sort[0]=order&sort[1]=name&${WAY_POPULATE}`);
  return data.map(normalizeWay);
}

async function getWay(slug) {
  const data = await fetchAPI(
    `/ways?filters[slug][$eq]=${encodeURIComponent(slug)}&${WAY_POPULATE}`
  );
  return normalizeWay(data[0]);
}

async function getDestinations() {
  const data = await fetchAPI(`/destinations?sort[0]=order&sort[1]=name&${DEST_POPULATE}`);
  return data.map(normalizeDestination);
}

async function getDestination(slug) {
  const data = await fetchAPI(
    `/destinations?filters[slug][$eq]=${encodeURIComponent(slug)}&${DEST_POPULATE}`
  );
  return normalizeDestination(data[0]);
}

/**
 * @param {object} [opts]
 * @param {boolean} [opts.featured] only journeys flagged for the home carousel
 * @param {string} [opts.waySlug]   only journeys in a way-to-travel category
 * @param {string} [opts.destinationSlug] only journeys in a destination
 */
async function getJourneys(opts = {}) {
  let filters = '';
  if (opts.featured) filters += '&filters[is_featured][$eq]=true';
  if (opts.waySlug)
    filters += `&filters[way][slug][$eq]=${encodeURIComponent(opts.waySlug)}`;
  if (opts.destinationSlug)
    filters += `&filters[destination][slug][$eq]=${encodeURIComponent(opts.destinationSlug)}`;
  const data = await fetchAPI(
    `/journeys?sort[0]=order&sort[1]=title&${JOURNEY_CARD_POPULATE}${filters}`
  );
  return data.map(normalizeJourney);
}

async function getJourney(slug) {
  const data = await fetchAPI(
    `/journeys?filters[slug][$eq]=${encodeURIComponent(slug)}&${JOURNEY_FULL_POPULATE}`
  );
  return normalizeJourney(data[0]);
}

async function getGuides() {
  return fetchAPI('/guides?sort[0]=order&sort[1]=title');
}

async function getFaqs() {
  return fetchAPI('/faqs?sort[0]=order&sort[1]=question');
}

async function createContactSubmission(fields) {
  const res = await fetch(`${STRAPI_URL}/api/contact-submissions`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ data: fields }),
  });
  if (!res.ok) {
    const body = await res.text();
    throw new Error(`Contact submission failed (${res.status}): ${body}`);
  }
  return res.json();
}

module.exports = {
  STRAPI_URL,
  getWays,
  getWay,
  getDestinations,
  getDestination,
  getJourneys,
  getJourney,
  getGuides,
  getFaqs,
  createContactSubmission,
};
