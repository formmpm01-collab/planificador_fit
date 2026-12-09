import {
  api,
  session
} from './api.js';
import {
  esc,
  field,
  dateToday,
  localDateTime
} from './forms.js';

const fmt = value => new Intl.NumberFormat('es-ES', {
  maximumFractionDigits: 1
}).format(value ?? 0);
const button = (label, id, cls = 'btn-light') => `<button type="button" class="btn ${cls}" id="${id}">${label}</button>`;
const days = ['L', 'M', 'X', 'J', 'V', 'S', 'D'];
let config;
let setupGoal = null;
let installPrompt;
window.addEventListener('beforeinstallprompt', e => {
  e.preventDefault();
  installPrompt = e;
});

export function meter(label, value, target, tone, unit = '') {
  const ratio = target > 0 ? value / target * 100 : 0;
  const percent = Math.max(0, Math.min(100, ratio));
  const status = !target ? 'Define tu meta' : ratio >= 100 ? 'Meta alcanzada' : 'En curso';
  return `<article class="goal-card tone-${tone}"><div class="goal-top"><span>${esc(label)}</span><span class="goal-status">${status}</span></div><p class="goal-value">${fmt(value)} <small>/ ${target ? fmt(target) : '—'} ${esc(unit)}</small></p><div class="goal-track" role="progressbar" aria-label="${esc(label)}" aria-valuenow="${Math.round(percent)}" aria-valuemin="0" aria-valuemax="100"><span style="width:${percent}%"></span></div><small>${target ? Math.round(ratio) + '% de tu objetivo' : 'Sin meta definida'}</small></article>`;
}

export function progressView(p, {showHabits=true,compact=false}={}) {
  const weight = p.weight;
  const cells = p.week.map((d, i) => `<div class="week-column ${p.settings.training_days.includes(i + 1) ? 'planned' : ''} ${d.future ? 'future' : ''}"><div class="week-bar" style="--bar:${Math.min(100, d.minutes / 60 * 100)}%"><span>${d.sessions}</span></div><strong>${days[i]}</strong><small>${fmt(d.minutes)} min</small></div>`).join('');
  const habits = p.habits_today.length ? p.habits_today.map(h => `<label class="habit-check ${h.done ? 'is-done' : ''}"><input type="checkbox" data-habit="${esc(h.id)}" ${h.done ? 'checked' : ''}><span>${esc(h.title)}</span><small>${h.done ? 'Hecho' : 'Pendiente'}</small></label>`).join('') : '<p class="muted">Un hábito es una acción que repites, como caminar o estirar. Elige los días y marca aquí cuándo la haces.</p>';
  const totals = p.week.reduce((a, d) => ({
    calories: a.calories + d.calories,
    minutes: a.minutes + d.minutes
  }), {
    calories: 0,
    minutes: 0
  });
  return `<section class="progress-overview${compact?' compact-progress':''}" aria-label="Progreso semanal"><div class="section-title"><div><span class="eyebrow">CADA PASO SUMA</span><h2>${compact?'Tu progreso de la semana':'Tu semana en colores'}</h2></div><a href="#settings">Personalizar metas ↗</a></div><div class="goal-grid">${meter('Entrenamientos', p.weekly_sessions, p.settings.weekly_workouts, 'blue', 'sesiones')}${meter('Hábitos de la semana', p.habits_completed, p.habits_planned, 'violet')}${weight.target !== null && weight.latest !== null ? `<article class="goal-card goal-card-weight tone-coral"><div class="goal-top"><span>Tu objetivo de peso</span><span class="goal-status">${weight.percent === 100 ? 'Meta alcanzada' : 'En curso'}</span></div><p class="goal-value">${fmt(weight.latest)} <small>→ ${fmt(weight.target)} kg</small></p><div class="goal-track" role="progressbar" aria-label="Avance hacia el peso objetivo" aria-valuenow="${weight.percent}" aria-valuemin="0" aria-valuemax="100"><span style="width:${weight.percent}%"></span></div><small>${weight.percent}% desde tu primer registro (${fmt(weight.initial)} kg)</small></article>` : `<article class="goal-card goal-card-weight tone-coral"><div class="goal-top">Tu evolución corporal</div><p class="goal-value">${weight.latest === null ? '—' : fmt(weight.latest)} <small>kg</small></p><a href="#progress">Registrar medidas ↗</a><small>${weight.target === null ? 'Define una meta opcional en Ajustes.' : 'Meta: ' + fmt(weight.target) + ' kg. Añade tu primera medida.'}</small></article>`}</div>${compact?'<details class="weekly-history"><summary>Ver gráficos semanales</summary>':''}<div class="week-grid"><section class="panel"><div class="panel-head"><h3>Movimiento esta semana</h3><span class="tag blue">${fmt(totals.minutes)} min</span></div><div class="week-chart" role="img" aria-label="Minutos de actividad de lunes a domingo">${cells}</div><p class="field-help">Cada columna muestra tus minutos y sesiones. El punto junto al día indica un día de entrenamiento preferido.</p></section>${showHabits ? `<section class="panel"><div class="panel-head"><h3>Tus hábitos de hoy</h3><span class="tag purple">${p.habits_today.filter(h => h.done).length}/${p.habits_today.length}</span></div>${habits}<p class="field-help">Marca tus acciones repetidas para seguir tu constancia; no es necesario crear una tarea cada día.</p><a class="btn btn-light" href="#habits">Añadir o editar hábitos</a></section>` : ''}</div><section class="panel"><div class="panel-head"><h3>Nutrición a lo largo de la semana</h3><span class="muted">Valores registrados, en kcal</span></div><div class="nutrition-week">${p.week.map((d, i) => { const percent = d.calorie_goal ? Math.round(d.calories / d.calorie_goal * 100) : 0; return `<div class="nutrition-day"><strong>${days[i]}</strong><span class="day-dot ${d.future ? 'future' : !d.calories ? 'empty-dot' : percent >= 90 && percent <= 110 ? 'on-target' : percent > 110 ? 'over-target' : 'in-progress'}"></span><small>${fmt(d.calories)}</small><small>${d.future ? 'Próximo' : !d.calorie_goal ? 'Sin meta' : percent + '% de meta'}</small></div>`; }).join('')}</div><p class="color-legend"><span>● Cian: 90–110% de meta</span><span>● Azul: en curso</span><span>● Ámbar: supera el 110%</span><span>○ Sin registro</span></p></section>${compact?'</details>':''}</section>`;
}

export function onboarding(p) {
  return p.settings.onboarding_complete ? '' : `<section class="onboarding-card"><span class="onboarding-icon">✦</span><div><h2>Haz que FitLife sea tuyo</h2><p>Define tus metas, tus días de entrenamiento y los hábitos que quieres cuidar.</p></div><a href="#settings" class="btn btn-primary">Configurar mi espacio</a></section>`;
}

export async function personalSettings() {
  config = await api('/wellness/settings');
  const habits = config.habits.map(h => habitEditor(h)).join('');
  const initial = !config.onboarding_complete;
  if (initial) setupGoal = (await api('/nutrition/summary?date=' + dateToday())).goals;
  const setupFields = initial ? `<section class="setup-section"><span class="eyebrow">1 · TU PUNTO DE PARTIDA</span>${field('Tu zona horaria', 'setup-timezone', session().timezone)}<p class="field-help">Usamos esta zona para tus días, agenda y avisos.</p></section>` : '';
  const macros = initial ? `<section class="setup-section"><span class="eyebrow">3 · TUS OBJETIVOS NUTRICIONALES</span><p class="field-help">Introduce tus objetivos personales. Podrás cambiarlos en Plan → Nutrición → Objetivos.</p><div class="field-grid">${[['Calorías al día (kcal)', 'calories', 2000], ['Proteínas al día (g)', 'protein', 120], ['Carbohidratos al día (g)', 'carbs', 240], ['Grasas al día (g)', 'fat', 65]].map(([label, key, value]) => field(label, 'setup-' + key, setupGoal?.[key] ?? value, 'number')).join('')}</div></section>` : '';
  const trainingDays = `<fieldset class="training-days"><legend>Días preferidos de entrenamiento</legend><div class="habit-days">${['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado', 'Domingo'].map((day, index) => `<label><input type="checkbox" name="training-day" value="${index + 1}" ${config.training_days.includes(index + 1) ? 'checked' : ''}>${day}</label>`).join('')}</div><p class="field-help">Estos días se señalan en el gráfico semanal. Tus rutinas definen las sesiones concretas.</p></fieldset>`;
  return {
    goals: `<section class="panel"><div class="panel-head"><h3>${config.onboarding_complete ? 'Metas y hábitos' : 'Bienvenido: configura tu espacio'}</h3></div><form id="wellness-form">${setupFields}${initial ? '<span class="eyebrow">2 · TU RITMO Y TUS HÁBITOS</span>' : ''}<div class="field-grid">${field('Entrenamientos por semana', 'weekly_workouts', config.weekly_workouts, 'number', {min: 1, max: 14, step: 1})}${field('Peso objetivo (kg, opcional)', 'target_weight', config.target_weight_kg ?? '', 'number', {min: 1, max: 500, required: false})}</div><p class="field-help">Tus metas son personales y editables. Los objetivos de calorías y macros se configuran en Plan → Nutrición → Objetivos.</p>${trainingDays}<h4>Hábitos semanales</h4><p>Por ejemplo: caminar 20 minutos, estirar o preparar la comida. Pulsa «Añadir hábito», escribe su nombre, elige los días y guarda. Después podrás marcarlo en Hoy.</p><div id="habit-editors">${habits}</div>${button('＋ Añadir hábito', 'add-habit')}${macros}<p class="error-text" id="wellness-error" role="alert"></p><button class="btn btn-primary mt-3">Guardar metas y hábitos</button></form></section>`,
    data: `<section class="panel data-panel"><div class="panel-head"><h3>Datos, copias y modo sin conexión</h3></div><div class="backup-grid"><form id="backup-export"><h3>Crear copia cifrada</h3><p>Incluye tus registros, planes, compras, hábitos y favoritos. Guarda la contraseña: será necesaria para restaurar.</p>${field('Contraseña de la copia (mínimo 12 caracteres)', 'backup-password', '', 'password')}<button class="btn btn-primary mt-3">Descargar copia cifrada</button></form><form id="backup-restore"><h3>Restaurar una copia</h3><p>Combina los datos con tu cuenta. Conserva tus registros actuales y evita duplicados al importar de nuevo la misma copia.</p><label class="form-label" for="backup-file">Archivo FitLife</label><input id="backup-file" type="file" accept=".fitlife" required class="form-control">${field('Contraseña de la copia', 'restore-password', '', 'password')}<button class="btn btn-light mt-3">Restaurar datos</button></form></div><form id="offline-save" class="form-section"><h3>Resumen privado sin conexión</h3><p>Guarda una instantánea cifrada de Hoy en este dispositivo para consultarla cuando el servidor no esté disponible. Los cambios necesitan conexión al servidor local.</p>${field('Contraseña para abrir el resumen (mínimo 12 caracteres)', 'offline-password', '', 'password')}<button class="btn btn-light mt-3">Guardar resumen sin conexión</button> ${button('Borrar resumen del dispositivo', 'offline-delete')}<p><a href="/static/offline.html">Abrir resumen sin conexión ↗</a></p></form><p id="data-result" role="status"></p></section>`,
    application: `<section class="panel application-panel"><div class="panel-head"><h3>Instalación y recordatorios</h3></div><h3 class="mt-3">Instala FitLife en este dispositivo</h3><p>En Android: abre el menú del navegador y elige «Instalar aplicación» o «Añadir a pantalla de inicio». En escritorio, usa el icono de instalación del navegador.</p>${button('Instalar FitLife', 'install-app', 'btn-primary')}<p class="mt-3">Los recordatorios locales se muestran mientras FitLife está abierto y conectado al servidor local. Se gestionan en Organización → Recordatorios.</p>${button('Activar notificaciones locales', 'enable-notifications')}<p id="notification-status" role="status"></p></section>`
  };
}

function habitEditor(h = {
  id: crypto.randomUUID(),
  title: '',
  days: [1, 2, 3, 4, 5, 6, 7]
}) {
  return `<div class="habit-editor repeat-row" data-habit-id="${esc(h.id)}">${field('Nombre del hábito', 'habit-title', h.title)}<div class="habit-days" role="group" aria-label="Días del hábito">${days.map((d, i) => `<label><input type="checkbox" value="${i + 1}" ${h.days.includes(i + 1) ? 'checked' : ''}>${d}</label>`).join('')}</div><button type="button" class="text-button remove-habit">Quitar hábito</button></div>`;
}

export function download(blob, filename) {
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = filename;
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

export function copyWeekDialog(toast, render) {
  const date = new Date(dateToday() + 'T12:00:00');
  date.setDate(date.getDate() - (date.getDay() + 6) % 7);
  const iso = d => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
  const source = iso(date);
  date.setDate(date.getDate() + 7);
  const fields = document.querySelector('#editor-fields');
  document.querySelector('#editor-title').textContent = 'Copiar planificación semanal';
  document.querySelector('#editor-error').textContent = '';
  fields.innerHTML = `${field('Lunes de origen', 'copy-source', source, 'date')}${field('Lunes de destino', 'copy-target', iso(date), 'date')}<fieldset><legend>Qué quieres copiar</legend>${[['routine', 'Rutinas'], ['diet', 'Planes de alimentación'], ['tasks', 'Tareas'], ['calendar', 'Eventos puntuales']].map(([kind, label]) => `<label class="check-line"><input type="checkbox" name="copy-kind" value="${kind}" checked>${label}</label>`).join('')}</fieldset><p class="field-help">Las tareas nuevas empiezan pendientes. Las series recurrentes ya se repiten por sí solas y se conservan una sola vez.</p>`;
  const form = document.querySelector('#editor-form');
  form.querySelector('[type="submit"]').disabled = false;
  let key = crypto.randomUUID(),
    lastBody = '';
  form.onsubmit = async e => {
    e.preventDefault();
    e.submitter.disabled = true;
    const body = {
      source_start: fields.querySelector('[name="copy-source"]').value,
      target_start: fields.querySelector('[name="copy-target"]').value,
      kinds: [...fields.querySelectorAll('[name="copy-kind"]:checked')].map(i => i.value)
    };
    if (lastBody && JSON.stringify(body) !== lastBody) key = crypto.randomUUID();
    lastBody = JSON.stringify(body);
    try {
      const result = await api('/planning/copy-week', {
        method: 'POST',
        headers: {
          'Idempotency-Key': key
        },
        body
      });
      document.querySelector('#editor').close();
      toast(`${result.created} registros copiados. ${result.recurring_skipped} series recurrentes conservadas.`);
      render();
    } catch (error) {
      document.querySelector('#editor-error').textContent = error.message;
    } finally {
      e.submitter.disabled = false;
    }
  };
  document.querySelector('#editor').showModal();
}

export async function favoriteDialog(kind, openEditor, toast, render) {
  const data = await api('/favorites?limit=200');
  const favorites = data.items.filter(f => f.kind === kind || (kind === 'shopping' && f.kind === 'shopping_list'));
  document.querySelector('#editor-title').textContent = 'Tus favoritos';
  document.querySelector('#editor-error').textContent = '';
  const root = document.querySelector('#editor-fields');
  root.innerHTML = favorites.length ? favorites.map(f => `<div class="mini-row"><strong>${esc(f.title)}</strong><button type="button" class="btn btn-primary btn-sm" data-use-favorite="${f.id}">Usar</button><button type="button" class="text-button" data-remove-favorite="${f.id}">Quitar</button></div>`).join('') : '<p>Guarda un registro como favorito para reutilizarlo aquí.</p>';
  const submit = document.querySelector('#editor-form [type="submit"]');
  submit.disabled = true;
  document.querySelector('#editor-form').onsubmit = e => e.preventDefault();
  root.querySelectorAll('[data-use-favorite]').forEach(b => b.onclick = async () => {
    const f = favorites.find(f => f.id === b.dataset.useFavorite);
    if (f.kind === 'shopping_list') {
      b.disabled = true;
      try {
        f.applyKey ||= crypto.randomUUID();
        const result = await api('/favorites/' + f.id + '/apply', {
          method: 'POST',
          headers: {
            'Idempotency-Key': f.applyKey
          }
        });
        document.querySelector('#editor').close();
        toast(`${result.created} artículos añadidos a tu compra`);
        await render();
      } catch (error) {
        document.querySelector('#editor-error').textContent = error.message;
        b.disabled = false;
      }
      return;
    }
    const data = {
      ...f.data
    };
    if (['nutrition', 'workouts'].includes(kind)) data.occurred_at = new Date().toISOString();
    if (kind === 'workouts') data.routine_id = null;
    document.querySelector('#editor').close();
    await openEditor(kind, data);
  });
  root.querySelectorAll('[data-remove-favorite]').forEach(b => b.onclick = async () => {
    const f = favorites.find(f => f.id === b.dataset.removeFavorite);
    try {
      await api('/favorites/' + f.id, {
        method: 'DELETE',
        headers: {
          'If-Match': String(f.version)
        }
      });
      b.closest('.mini-row').remove();
      toast('Favorito eliminado');
    } catch (error) {
      document.querySelector('#editor-error').textContent = error.message;
    }
  });
  document.querySelector('#editor').showModal();
}

export function bindWellness({
  render,
  toast,
  records,
  kind,
  openEditor
}) {
  const $ = s => document.querySelector(s);
  document.querySelectorAll('[data-habit]').forEach(input => input.onchange = async () => {
    input.disabled = true;
    try {
      await api('/wellness/habits/' + input.dataset.habit + '/' + dateToday(), {
        method: 'PUT',
        body: {
          done: input.checked
        }
      });
      await render();
    } catch (error) {
      input.disabled = false;
      input.checked = !input.checked;
      toast(error.message);
    }
  });
  if ($('#copy-week')) $('#copy-week').onclick = () => copyWeekDialog(toast, render);
  if ($('#use-favorite')) $('#use-favorite').onclick = () => favoriteDialog(kind, openEditor, toast, render).catch(e => toast(e.message));
  if ($('#save-shopping-list')) $('#save-shopping-list').onclick = async () => {
    try {
      const list = await api('/shopping?status=pending&limit=200');
      if (!list.items.length) throw new Error('Añade artículos antes de guardar una lista favorita');
      if (list.items.length === 200 && (await api('/shopping?status=pending&offset=200&limit=1')).items.length) throw new Error('Las listas favoritas admiten hasta 200 artículos');
      document.querySelector('#editor-title').textContent = 'Guardar lista de compra favorita';
      document.querySelector('#editor-error').textContent = '';
      document.querySelector('#editor-fields').innerHTML = field('Nombre de la lista', 'list-title', 'Mi compra semanal') + `<p>${list.items.length} artículos pendientes. Podrás añadirlos juntos en futuras compras.</p>`;
      const form = document.querySelector('#editor-form');
      form.querySelector('[type="submit"]').disabled = false;
      form.onsubmit = async e => {
        e.preventDefault();
        e.submitter.disabled = true;
        const items = list.items.map(({
          title,
          quantity,
          unit,
          category,
          supermarket,
          notes
        }) => ({
          title,
          quantity,
          unit,
          category,
          supermarket,
          notes
        }));
        try {
          await api('/favorites', {
            method: 'POST',
            body: {
              title: $('[name="list-title"]').value,
              kind: 'shopping_list',
              data: {
                items
              }
            }
          });
          document.querySelector('#editor').close();
          toast('Lista guardada como favorita');
        } catch (error) {
          document.querySelector('#editor-error').textContent = error.message;
        } finally {
          e.submitter.disabled = false;
        }
      };
      document.querySelector('#editor').showModal();
    } catch (error) {
      toast(error.message);
    }
  };
  document.querySelectorAll('[data-favorite]').forEach(b => b.onclick = async () => {
    const record = records.find(r => r.id === b.dataset.favorite);
    const data = {
      title: record.title,
      notes: record.notes
    };
    const fields = {
      nutrition: ['occurred_at', 'items', 'estimated'],
      workouts: ['occurred_at', 'duration_minutes', 'exercises', 'effort', 'routine_id'],
      shopping: ['quantity', 'unit', 'category', 'supermarket']
    } [kind];
    fields.forEach(k => data[k] = record[k]);
    b.disabled = true;
    try {
      await api('/favorites', {
        method: 'POST',
        body: {
          title: record.title,
          kind,
          data
        }
      });
      toast('Guardado como favorito');
    } catch (error) {
      b.disabled = false;
      toast(error.message);
    }
  });
  if (!$('#wellness-form')) return;
  $('#add-habit').onclick = () => {
    if ($('#habit-editors').children.length < 20) {
      $('#habit-editors').insertAdjacentHTML('beforeend', habitEditor());
      bindRemove();
    }
  };
  const bindRemove = () => document.querySelectorAll('.remove-habit').forEach(b => b.onclick = () => b.closest('.habit-editor').remove());
  bindRemove();
  $('#wellness-form').onsubmit = async e => {
    e.preventDefault();
    e.submitter.disabled = true;
    try {
      const habits = [...document.querySelectorAll('.habit-editor')].map(row => ({
        id: row.dataset.habitId,
        title: row.querySelector('[name="habit-title"]').value,
        days: [...row.querySelectorAll('.habit-days input:checked')].map(i => Number(i.value))
      }));
      const preferences = {
        weekly_workouts: Number($('[name="weekly_workouts"]').value),
        training_days: [...document.querySelectorAll('[name="training-day"]:checked')].map(i => Number(i.value)),
        target_weight_kg: $('[name="target_weight"]').value ? Number($('[name="target_weight"]').value) : null,
        habits,
        onboarding_complete: true
      };
      const isSetup = Boolean($('[name="setup-timezone"]'));
      const body = isSetup ? {
        settings: preferences,
        timezone: $('[name="setup-timezone"]').value,
        nutrition: Object.fromEntries(['calories', 'protein', 'carbs', 'fat'].map(key => [key, Number($('[name="setup-' + key + '"]').value)])),
        goal_version: setupGoal?.date === dateToday() ? setupGoal.version : 0
      } : preferences;
      config = await api(isSetup ? '/wellness/setup' : '/wellness/settings', {
        method: isSetup ? 'POST' : 'PUT',
        headers: {
          'If-Match': String(config.version)
        },
        body
      });
      if (isSetup) Object.assign(session(), {
        timezone: body.timezone
      });
      $('#wellness-error').textContent = '';
      toast('Metas y hábitos guardados');
      if (isSetup) await render();
    } catch (error) {
      $('#wellness-error').textContent = error.message;
    } finally {
      e.submitter.disabled = false;
    }
  };
  const dataAction = async (e, action) => {
    e.preventDefault();
    e.submitter.disabled = true;
    try {
      await action();
      if ($('#data-result').textContent) toast($('#data-result').textContent);
    } catch (error) {
      $('#data-result').textContent = error.message;
      toast(error.message);
    } finally {
      e.submitter.disabled = false;
    }
  };
  $('#backup-export').onsubmit = e => dataAction(e, async () => {
    download(await api('/backups/export', {
      method: 'POST',
      body: {
        passphrase: $('[name="backup-password"]').value
      },
      blob: true
    }), 'fitlife-' + dateToday() + '.fitlife');
    $('#backup-export').reset();
    $('#data-result').textContent = 'Copia descargada. Guárdala junto con su contraseña en un lugar seguro.';
  });
  $('#backup-restore').onsubmit = e => dataAction(e, async () => {
    const file = $('#backup-file').files[0];
    if (file.size > 2 * 1024 * 1024) throw new Error('La copia supera 2 MB');
    const body = new FormData();
    body.append('file', file);
    body.append('passphrase', $('[name="restore-password"]').value);
    const result = await api('/backups/restore', {
      method: 'POST',
      body
    });
    $('#backup-restore').reset();
    $('#data-result').textContent = `${result.created} registros restaurados. Tus datos actuales se han conservado.`;
  });
  $('#offline-save').onsubmit = e => dataAction(e, async () => {
    const passphrase = $('[name="offline-password"]').value;
    if (passphrase.length < 12) throw new Error('Usa una contraseña de al menos 12 caracteres');
    const [summary, progress] = await Promise.all([api('/summary/today'), api('/wellness/progress')]);
    const data = {
      summary,
      progress,
      saved: new Date().toISOString()
    };
    const salt = crypto.getRandomValues(new Uint8Array(16)),
      iv = crypto.getRandomValues(new Uint8Array(12));
    const material = await crypto.subtle.importKey('raw', new TextEncoder().encode(passphrase), 'PBKDF2', false, ['deriveKey']);
    const key = await crypto.subtle.deriveKey({
      name: 'PBKDF2',
      salt,
      iterations: 600000,
      hash: 'SHA-256'
    }, material, {
      name: 'AES-GCM',
      length: 256
    }, false, ['encrypt']);
    const encrypted = await crypto.subtle.encrypt({
      name: 'AES-GCM',
      iv
    }, key, new TextEncoder().encode(JSON.stringify(data)));
    const encode = value => btoa(Array.from(new Uint8Array(value), n => String.fromCharCode(n)).join(''));
    localStorage.setItem('fitlife-offline', JSON.stringify({
      salt: encode(salt),
      iv: encode(iv),
      data: encode(encrypted)
    }));
    $('#offline-save').reset();
    $('#data-result').textContent = 'Resumen cifrado guardado en este dispositivo.';
  });
  $('#offline-delete').onclick = () => {
    localStorage.removeItem('fitlife-offline');
    $('#data-result').textContent = 'Resumen local borrado.';
  };
  $('#enable-notifications').onclick = async () => {
    if (!('Notification' in window)) {
      $('#notification-status').textContent = 'Este navegador no admite notificaciones. Los avisos se mostrarán dentro de FitLife.';
      return;
    }
    try {
      const result = await Notification.requestPermission();
      localStorage.setItem('fitlife-notifications', result === 'granted' ? 'on' : 'off');
      $('#notification-status').textContent = result === 'granted' ? 'Notificaciones activadas mientras FitLife esté abierto.' : 'Permiso no concedido. Puedes cambiarlo en los ajustes de tu navegador.';
    } catch {
      $('#notification-status').textContent = 'No se pudo solicitar el permiso en este navegador.';
    }
  };
  $('#install-app').onclick = async () => {
    if (installPrompt) {
      await installPrompt.prompt();
      installPrompt = null;
    } else toast('Usa el menú del navegador → Instalar aplicación o Añadir a pantalla de inicio.');
  };
}

export async function pollReminders(toast) {
  if (!session() || !navigator.onLine) return;
  try {
    const data = await api('/reminders?limit=200');
    for (const reminder of data.items) {
      if (!reminder.enabled) continue;
      const original = new Date(reminder.remind_at);
      const today = dateToday();
      const local = localDateTime(reminder.remind_at);
      const clock = localDateTime().slice(11);
      const recurring = reminder.repeat !== 'none';
      if (original > new Date() || (recurring && local.slice(11) > clock)) continue;
      if (reminder.repeat === 'weekly') {
        const date = new Date(today + 'T12:00:00'),
          source = new Date(local.slice(0, 10) + 'T12:00:00');
        if (date.getDay() !== source.getDay()) continue;
      }
      const key = `fitlife-reminder:${session().id}:${reminder.id}:${reminder.version}:${recurring ? today : 'once'}`;
      if (localStorage.getItem(key)) continue;
      localStorage.setItem(key, 'shown');
      toast('Recordatorio: ' + reminder.title);
      if ('Notification' in window && Notification.permission === 'granted' && localStorage.getItem('fitlife-notifications') === 'on') {
        const registration = await navigator.serviceWorker?.ready;
        if (registration) await registration.showNotification('FitLife · Recordatorio', {
          body: reminder.title,
          tag: key,
          icon: '/static/images/fitlife-icon.svg'
        });
      }
    }
  } catch {
    /* Retry while the application remains open; never log private content. */
  }
}
