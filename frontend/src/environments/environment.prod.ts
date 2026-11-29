export const environment = {
  production: true,
  // Same-origin: vercel.json proxies /api/* to the Render backend, so the login cookies are
  // first-party and aren't blocked by Safari / third-party-cookie protection.
  apiUrl: '/api',
  razorpayKeyId: 'rzp_test_T8j1yYCwwRxoH2'  // Using test key for now
};
