'use strict';

/**
 * way service
 */

const { createCoreService } = require('@strapi/strapi').factories;

module.exports = createCoreService('api::way.way');
