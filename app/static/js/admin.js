import { api, refresh, session, startSupport } from './api.js';

const root = document.querySelector('#admin-app');
const esc = value => String(value ?? '').replace(/[&<>"']/g, char => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[char]));

async function render() {
  try {
    await refresh();
    if (!session()?.is_admin) throw new Error('No tienes acceso a administración.');
    const [overview, directory] = await Promise.all([api('/admin/overview'), api('/admin/users')]);
    root.innerHTML = `<p class="eyebrow">ÁREA RESTRINGIDA</p><h1>Administración</h1><p class="muted">El modo soporte abre la cuenta elegida durante 15 minutos y registra el acceso y cualquier cambio.</p><div class="metric-grid compact-metrics"><section class="metric"><strong>${overview.users}</strong><span>Cuentas</span></section><section class="metric"><strong>${overview.active_users}</strong><span>Activas</span></section><section class="metric"><strong>${overview.admins}</strong><span>Administración</span></section></div><div class="admin-users">${directory.items.map(user => `<article><div><strong>${esc(user.name)}</strong><small>${esc(user.email)}</small></div><span class="tag ${user.active ? '' : 'orange'}">${user.active ? 'Activa' : 'Desactivada'}</span>${user.id === session().id ? '' : `<button class="btn btn-light btn-sm" data-user="${esc(user.id)}" data-active="${!user.active}">${user.active ? 'Desactivar' : 'Reactivar'}</button><button class="btn btn-primary btn-sm" data-support="${esc(user.id)}" ${user.active ? '' : 'disabled'}>Abrir modo soporte</button>`}</article>`).join('')}</div>`;
    document.querySelectorAll('[data-user]').forEach(button => button.onclick = async () => {
      button.disabled = true;
      try {
        await api('/admin/users/' + button.dataset.user, {method: 'PATCH', body: {active: button.dataset.active === 'true'}});
        render();
      } catch (error) { button.disabled = false; alert(error.message); }
    });
    document.querySelectorAll('[data-support]').forEach(button => button.onclick = async () => {
      if (!confirm('Abrirás una sesión temporal como esta persona. El acceso y los cambios quedarán registrados.')) return;
      button.disabled = true;
      try {
        startSupport(await api('/admin/users/' + button.dataset.support + '/impersonate', {method: 'POST'}));
        location.assign('/');
      } catch (error) { button.disabled = false; alert(error.message); }
    });
  } catch (error) {
    root.innerHTML = `<p class="eyebrow">ÁREA RESTRINGIDA</p><h1>Acceso no disponible</h1><p class="muted">${esc(error.message)}</p><a class="btn btn-primary" href="/">Volver a FitLife</a>`;
  }
}

render();
