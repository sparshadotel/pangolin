'use strict';

/**
 * Send a best-effort notification email for new enquiries;
 * never block the response on it.
 */

module.exports = {
  afterCreate(event) {
    const { name, email, interest, timing, message } = event.result;
    const to = process.env.CONTACT_NOTIFY_EMAIL || 'info@pangolinjourneys.com';

    // Fire-and-forget: never block (or fail) the enquiry on the notification.
    strapi
      .plugin('email')
      .service('email')
      .send({
        to,
        subject: `New enquiry from ${name}`,
        text:
          `Name: ${name}\n` +
          `Email: ${email}\n` +
          `Interest: ${interest || ''}\n` +
          `Timing: ${timing || ''}\n\n` +
          `${message}`,
      })
      .catch((err) => {
        // No email provider configured in dev — log instead of failing.
        strapi.log.info(
          `Contact enquiry from ${name} <${email}> (email notification skipped: ${err.message})`
        );
      });
  },
};
