(() => {
  if (window.fitlifeDownloadsReady) return;
  window.fitlifeDownloadsReady = true;
  const blobs = new Map();
  const createObjectURL = URL.createObjectURL.bind(URL);
  const revokeObjectURL = URL.revokeObjectURL.bind(URL);
  URL.createObjectURL = blob => {const url = createObjectURL(blob); blobs.set(url,blob); return url;};
  URL.revokeObjectURL = url => {blobs.delete(url); revokeObjectURL(url);};
  const save = async (anchor) => {
    const blob = blobs.get(anchor.href);
    if (!blob) throw new Error('No se pudo leer la descarga');
    if (blob.size > 5 * 1024 * 1024) throw new Error('La descarga supera 5 MB');
    const reader = new FileReader();
    reader.onload = () => FitLifeDocuments.saveDownload(anchor.download || 'fitlife.bin',
      blob.type || 'application/octet-stream', String(reader.result).split(',')[1]);
    reader.readAsDataURL(blob);
  };
  let syncing = null;
  const sync = async (force = false) => {
    if (syncing) {await syncing; if (!force) return;}
    const work = (async () => {
    try {
      const {api, session} = await import('/static/js/api.js');
      if (!session()) return;
      const timezone = (await api('/profile')).timezone;
      const rows = [];
      for (let offset = 0; offset < 1000; offset += 200) {
        const data = await api('/reminders?limit=200&offset=' + offset);
        rows.push(...data.items.filter(r => r.enabled).map(r => ({id:r.id,version:r.version,title:r.title,
          remind_at:r.remind_at,repeat:r.repeat,timezone})));
        if (data.items.length < 200) break;
      }
      FitLifeDocuments.syncReminders(JSON.stringify(rows));
    } catch { /* Keep the last native schedule if the local request fails. */ }
    })();
    syncing = work;
    try {await work;} finally {if (syncing === work) syncing = null;}
  };
  window.fitlifeAfterWrite = async (path, data, context = {}) => {
    if (path.startsWith('/reminders') && data?.id && typeof FitLifeDocuments.updateReminder === 'function') {
      FitLifeDocuments.updateReminder(JSON.stringify({id:data.id,version:data.version,title:data.title,
        remind_at:data.remind_at,repeat:data.repeat,enabled:data.enabled,timezone:context.timezone || 'Europe/Madrid'}), '');
      return;
    }
    if (path.startsWith('/reminders/') && context.method === 'DELETE' && typeof FitLifeDocuments.updateReminder === 'function') {
      FitLifeDocuments.updateReminder('', path.split('/').at(-1));
      return;
    }
    if (path === '/profile' && context.method === 'DELETE') { FitLifeDocuments.syncReminders('[]'); return; }
    if (['/auth/logout','/auth/password/change','/auth/password-reset/confirm'].includes(path)) FitLifeDocuments.syncReminders('[]');
    else if (path.startsWith('/reminders') || path === '/backups/restore' || path === '/profile') await sync(true);
    else if (['/auth/login','/auth/register'].includes(path)) setTimeout(sync, 250);
  };
  document.addEventListener('click', event => {
    if (!event.target.closest('#enable-notifications') || typeof FitLifeDocuments.requestNotifications !== 'function') return;
    event.preventDefault(); event.stopImmediatePropagation();
    const status = document.querySelector('#notification-status');
    if (status) status.textContent = 'Configura el permiso de avisos en tu dispositivo.';
    FitLifeDocuments.requestNotifications();
  }, true);
  window.addEventListener('session-expired' , () => FitLifeDocuments.syncReminders('[]'));
  setInterval(sync, 30000);
  setTimeout(sync, 1500);
  const click = HTMLAnchorElement.prototype.click;
  HTMLAnchorElement.prototype.click = function () {
    if (this.href.startsWith('blob:') && this.download) {
      save(this).catch(() => alert('No se pudo preparar el archivo. Vuelve a intentarlo.'));
      return;
    }
    return click.call(this);
  };
})();
