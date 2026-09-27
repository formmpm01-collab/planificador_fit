let accessToken = null;
let user = null;
let refreshing = null;
const supportKey = 'fitlife-support-session';
let support = false;

try {
  const saved = JSON.parse(sessionStorage.getItem(supportKey) || 'null');
  if (saved?.access_token && saved?.user && new Date(saved.expires_at) > new Date()) {
    accessToken = saved.access_token;
    user = saved.user;
    support = true;
  } else {
    sessionStorage.removeItem(supportKey);
  }
} catch {
  sessionStorage.removeItem(supportKey);
}
const csrf = () => decodeURIComponent(document.cookie.split('; ').find(c => c.startsWith('fitlife_csrf='))?.split('=')[1] || '');
export function session() {
  return user;
}
export function establish(data) {
  accessToken = data.access_token;
  user = data.user;
}
export function forget() {
  accessToken = null;
  user = null;
}
export function supportActive() {
  return support;
}
export function startSupport(data) {
  sessionStorage.setItem(supportKey, JSON.stringify(data));
  accessToken = data.access_token;
  user = data.user;
  support = true;
}
export function leaveSupport() {
  sessionStorage.removeItem(supportKey);
  support = false;
  forget();
}
export async function refresh() {
  if (!refreshing) refreshing = fetch('/api/auth/refresh', {
      method: 'POST',
      headers: {
        'X-CSRF-Token': csrf()
      }
    })
    .then(async r => {
      if (!r.ok) throw new Error('Inicia sesión para continuar');
      establish(await r.json());
      return user;
    })
    .finally(() => {
      refreshing = null;
    });
  return refreshing;
}
export async function api(path, options = {}, retry = true) {
  const headers = {
    ...options.headers
  };
  if (accessToken) headers.Authorization = `Bearer ${accessToken}`;
  if (path.startsWith('/auth/')) headers['X-CSRF-Token'] = csrf();
  let body = options.body;
  if (body && !(body instanceof FormData)) {
    headers['Content-Type'] = 'application/json';
    body = JSON.stringify(body);
  }
  const response = await fetch('/api' + path, {
    ...options,
    body,
    headers
  });
  if (response.status === 401 && retry && !path.startsWith('/auth/')) {
    if (support) {
      leaveSupport();
      window.dispatchEvent(new Event('session-expired'));
      throw new Error('La sesión temporal de soporte ha caducado');
    }
    try {
      await refresh();
      return api(path, options, false);
    } catch {
      forget();
      window.dispatchEvent(new Event('session-expired'));
      throw new Error('Tu sesión ha caducado');
    }
  }
  if (!response.ok) {
    const data = await response.json().catch(() => ({}));
    const error = data.error || {};
    const details = Array.isArray(error.details) ? error.details.map(d => `${d.field || 'Fila ' + d.row}: ${d.message}`).join('\n') : '';
    throw new Error((error.message || data.detail || 'No se pudo completar la operación') + (details ? '\n' + details : ''));
  }
  if (response.status === 204) return null;
  if (options.blob) return response.blob();
  return response.json();
}
