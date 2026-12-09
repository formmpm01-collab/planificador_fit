const CACHE = "fitlife-shell-v34-release-174";
const SHELL = [
  "/static/css/summary-week.css",
  "/static/js/summary-status.js",
  "/static/js/summary-nutrition.js",
  "/static/js/summary-training.js",
  "/static/js/summary-tasks.js",
  "/static/js/shopping-notice.js",
  "/static/js/simple-ui.js",
  "/static/js/location-picker.js",
  "/static/js/weather-widget.js",
  "/static/js/weather-art.js",
  "/static/js/external-services.js",
  "/static/js/authentication.js",
  "/static/js/settings.js",
  "/static/js/account.js",
  "/static/js/rest-timer.js",
  "/static/js/guided.js",
  "/static/js/task-board.js",
  "/static/js/upcoming.js",
  "/static/js/excel.js",
  "/",
  "/static/vendor/bootstrap.min.css",
  "/static/css/app.css",
  "/static/js/app.js",
  "/static/js/api.js",
  "/static/js/forms.js",
  "/static/js/icons.js",
  "/static/js/wellness.js",
  "/static/js/offline.js",
  "/static/offline.html",
  "/static/images/fitlife-icon.svg"
];

self.addEventListener("install", event => {
  event.waitUntil(caches.open(CACHE).then(cache => cache.addAll(SHELL)));
  self.skipWaiting();
});

self.addEventListener("activate", event => {
  event.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(key => key !== CACHE).map(key => caches.delete(key)))));
  self.clients.claim();
});

self.addEventListener("fetch", event => {
  const request = event.request;
  const url = new URL(request.url);
  if (request.method !== "GET" || url.origin !== self.location.origin || url.pathname.startsWith("/api/")) return;
  event.respondWith(fetch(request).then(response => {
    if (response.ok && (url.pathname === "/" || url.pathname.startsWith("/static/"))) {
      const copy = response.clone();
      caches.open(CACHE).then(cache => cache.put(request, copy));
    }
    return response;
  }).catch(() => request.mode === 'navigate' ? caches.match('/static/offline.html') : caches.match(request, {ignoreSearch: true}).then(cached => cached || Response.error())));
});
self.addEventListener('notificationclick', event => {
  event.notification.close();
  event.waitUntil(self.clients.matchAll({type: 'window'}).then(clients => {
    const client = clients[0];
    return client ? client.focus() : self.clients.openWindow('/#reminders');
  }));
});
