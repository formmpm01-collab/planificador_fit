import {
  createApplication
} from './application.js';
if ('serviceWorker' in navigator) window.addEventListener('load', () => navigator.serviceWorker.register(
  '/service-worker.js').catch(() => {}));
const application = createApplication();
await application.start();
