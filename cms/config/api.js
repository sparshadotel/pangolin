module.exports = {
  rest: {
    // The site renders full lists (destinations, journeys, FAQs) server-side,
    // so return generous pages by default.
    defaultLimit: 100,
    maxLimit: 250,
    withCount: true,
  },
};
