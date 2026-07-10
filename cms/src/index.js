'use strict';

/**
 * Application entry hooks.
 *
 * `bootstrap` runs on every startup:
 *   1. grants the public role read access to the site content types (and
 *      create access on contact submissions), so the SSR frontend can fetch
 *      content without an API token;
 *   2. seeds the database from `data/*.json` (the content extracted from the
 *      original static site) the first time the app boots on an empty DB.
 */

const fs = require('fs');
const path = require('path');

/** Public-role actions the frontend needs. */
const PUBLIC_ACTIONS = [
  'api::way.way.find',
  'api::way.way.findOne',
  'api::destination.destination.find',
  'api::destination.destination.findOne',
  'api::journey.journey.find',
  'api::journey.journey.findOne',
  'api::guide.guide.find',
  'api::guide.guide.findOne',
  'api::faq.faq.find',
  'api::faq.faq.findOne',
  'api::contact-submission.contact-submission.create',
];

async function setPublicPermissions(strapi) {
  const publicRole = await strapi.db
    .query('plugin::users-permissions.role')
    .findOne({ where: { type: 'public' } });
  if (!publicRole) return;

  for (const action of PUBLIC_ACTIONS) {
    const existing = await strapi.db
      .query('plugin::users-permissions.permission')
      .findOne({ where: { action, role: publicRole.id } });
    if (!existing) {
      await strapi.db
        .query('plugin::users-permissions.permission')
        .create({ data: { action, role: publicRole.id } });
    }
  }
}

function loadSeed(strapi, name) {
  const file = path.join(strapi.dirs.app.root, 'data', `${name}.json`);
  return JSON.parse(fs.readFileSync(file, 'utf-8'));
}

/** ["a", "b"] -> [{ text: "a" }, { text: "b" }] (shared.list-item components). */
const toListItems = (values) => (values || []).map((text) => ({ text }));

async function seedContent(strapi) {
  const existing = await strapi.db.query('api::way.way').count();
  if (existing > 0) return;

  strapi.log.info('Seeding Pangolin Journeys content…');

  // --- Ways to travel -------------------------------------------------
  const wayIdBySlug = {};
  for (const row of loadSeed(strapi, 'ways')) {
    const doc = await strapi.documents('api::way.way').create({
      data: {
        ...row,
        at_glance: toListItems(row.at_glance),
      },
      status: 'published',
    });
    wayIdBySlug[row.slug] = doc.documentId;
  }

  // --- Destinations ---------------------------------------------------
  const destIdBySlug = {};
  for (const row of loadSeed(strapi, 'destinations')) {
    const doc = await strapi.documents('api::destination.destination').create({
      data: {
        ...row,
        at_glance: toListItems(row.at_glance),
        dont_miss: toListItems(row.dont_miss),
        know_before: toListItems(row.know_before),
      },
      status: 'published',
    });
    destIdBySlug[row.slug] = doc.documentId;
  }

  // --- Journeys ---------------------------------------------------------
  for (const row of loadSeed(strapi, 'journeys')) {
    const { way_slug, destination_slug, itinerary, ...rest } = row;
    await strapi.documents('api::journey.journey').create({
      data: {
        ...rest,
        highlights: toListItems(rest.highlights),
        whats_included: toListItems(rest.whats_included),
        not_included: toListItems(rest.not_included),
        itinerary_days: itinerary || [],
        way: way_slug && wayIdBySlug[way_slug]
          ? { connect: [wayIdBySlug[way_slug]] }
          : undefined,
        destination: destination_slug && destIdBySlug[destination_slug]
          ? { connect: [destIdBySlug[destination_slug]] }
          : undefined,
      },
      status: 'published',
    });
  }

  // --- Guides & FAQs ----------------------------------------------------
  for (const row of loadSeed(strapi, 'guides')) {
    await strapi.documents('api::guide.guide').create({
      data: row,
      status: 'published',
    });
  }
  for (const row of loadSeed(strapi, 'faqs')) {
    await strapi.documents('api::faq.faq').create({
      data: row,
      status: 'published',
    });
  }

  strapi.log.info('Seed complete.');
}

module.exports = {
  register() {},

  async bootstrap({ strapi }) {
    await setPublicPermissions(strapi);
    try {
      await seedContent(strapi);
    } catch (err) {
      strapi.log.error('Content seeding failed:', err);
    }
  },
};
