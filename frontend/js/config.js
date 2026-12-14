/* Opulence — where the API lives.
 *
 * The website is hosted on Vercel; the FastAPI backend (API, admin console,
 * uploads) stays on Render. Set RENDER_API_URL to the Render service URL.
 */
(function () {
  'use strict';

  var RENDER_API_URL = 'https://opulence-i58a.onrender.com';

  var host = window.location.hostname;
  var isLocal = host === 'localhost' || host === '127.0.0.1';
  var base;

  if (isLocal && window.location.port !== '8000') {
    base = 'http://127.0.0.1:8000';          // dev-server.js talking to local uvicorn
  } else if (isLocal || window.location.origin === RENDER_API_URL) {
    base = window.location.origin;           // served by FastAPI itself
  } else {
    base = RENDER_API_URL;                   // Vercel (or any other static host)
  }

  window.OPULENCE_API_BASE = base;

  // Wake the Render free instance as soon as a visitor lands, so it is
  // usually up by the time the gallery loads or the enquiry form is sent.
  if (base !== window.location.origin) {
    try { fetch(base + '/health', { mode: 'no-cors', cache: 'no-store' }); } catch (e) {}
  }
})();
