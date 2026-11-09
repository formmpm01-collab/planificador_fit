let accessToken = null;
let user = null;
let refreshing = null;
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
    const requestError = new Error((error.message || data.detail || 'No se pudo completar la operación') + (details ? '\n' + details : ''));
    requestError.status = response.status;
    throw requestError;
  }
  const result = response.status === 204 ? null : options.blob ? await response.blob() : await response.json();
  // Optional native adapter. A saved API write stays successful even if the OS adapter fails.
  if (['POST', 'PUT', 'PATCH', 'DELETE'].includes((options.method || '').toUpperCase()) && typeof window.fitlifeAfterWrite === 'function') {
    try { await window.fitlifeAfterWrite(path, result, {timezone:user?.timezone, method:options.method}); } catch { /* Retry native reconciliation when the app resumes. */ }
  }
  return result;
}
