const CACHE = "fitlife-shell-v45-release-182c";
const SHELL = [
  "/static/js/organization-page.js",
  "/static/js/organization-view.js",
  "/static/css/components/26-organization.css",
  "/static/css/components/25-progress-charts.css",
  "/static/js/chart-geometry.js",
  "/static/js/progress-charts.js",
  "/static/css/components/24-training-history.css",
  "/static/js/training-history.js",
  "/static/css/components/01-tokens.css",
  "/static/css/components/02-foundation.css",
  "/static/css/components/03-shell.css",
  "/static/css/components/04-dashboard-elements.css",
  "/static/css/components/05-task-board.css",
  "/static/css/components/06-records-forms.css",
  "/static/css/components/07-settings-auth.css",
  "/static/css/components/08-responsive-shell.css",
  "/static/css/components/09-progress.css",
  "/static/css/components/10-plan-navigation.css",
  "/static/css/components/11-personal-tools.css",
  "/static/css/components/12-training-session.css",
  "/static/css/components/13-plan-mobile.css",
  "/static/css/components/14-progress-mobile.css",
  "/static/css/components/15-external-services.css",
  "/static/css/components/16-external-services.css",
  "/static/css/components/17-weather.css",
  "/static/css/components/18-daily-tools.css",
  "/static/css/components/19-summary.css",
  "/static/css/components/20-summary.css",
  "/static/css/components/21-summary.css",
  "/static/css/components/22-workspace-utilities.css",
  "/static/css/components/23-summary-header.css",
  "/static/js/application.js",
  "/static/js/shell.js",
  "/static/js/page-bindings.js",
  "/static/js/navigation.js",
  "/static/js/ui.js",
  "/static/js/resource-cards.js",
  "/static/js/resource-editor.js",
  "/static/js/resource-actions.js",
  "/static/js/resource-page.js",
  "/static/js/shopping-page.js",
  "/static/js/calendar-page.js",
  "/static/js/summary-page.js",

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
