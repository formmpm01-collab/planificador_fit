import {guidedIntro, dayActions, sessionPage, bindGuided, leaveGuided, resetGuided} from './guided.js';
import {excelImportCard, bindExcelImports} from './excel.js';
import {upcomingView} from './upcoming.js';
import {loadTaskBoard, bindTaskBoard, destroyTaskBoard} from './task-board.js';
import {
  api,
  session,
  establish,
  forget,
  refresh
} from './api.js';
import {
  esc,
  field,
  dateToday,
  localDateTime,
  resourceForm,
  readResource
} from './forms.js';
import {
  progressView,
  onboarding,
  personalSettings,
  bindWellness,
  pollReminders
} from './wellness.js';
import {
  icon
} from './icons.js';

if ('serviceWorker' in navigator) {
  window.addEventListener('load', () => navigator.serviceWorker.register('/service-worker.js').catch(() => {}));
}

const $ = s => document.querySelector(s);
const modules = [
  ['summary', 'Hoy', icon('home')],
  ['plan', 'Plan', icon('plan')],
  ['planning', 'Organización', icon('list')],
  ['settings', 'Ajustes', icon('settings')]
];
const titles = {
  ...Object.fromEntries(modules.map(([id, title]) => [id, title])),
  workouts: 'Sesiones',
  routine: 'Rutinas',
  diet: 'Plan semanal',
  tasks: 'Tareas',
  shopping: 'Lista de la compra',
  calendar: 'Calendario',
  'progress': 'Evolución',
  'limitations': 'Lesiones y limitaciones',
  'foods': 'Mis alimentos',
  'nutrition/goals': 'Objetivos diarios',
  'food-preferences': 'Preferencias e intolerancias'
};
Object.assign(titles, {
  training: 'Entrenamiento',
  nutrition: 'Nutrición',
  reminders: 'Recordatorios'
});
const legacyRoutes = {
  session: ['plan', 'session'],
  habits: ['settings', null],
  training: ['plan', 'workouts'],
  nutrition: ['plan', 'nutrition'],
  workouts: ['plan', 'workouts'],
  routine: ['plan', 'routine'],
  progress: ['plan', 'progress'],
  limitations: ['plan', 'limitations'],
  diet: ['plan', 'diet'],
  foods: ['plan', 'foods'],
  'nutrition/goals': ['plan', 'nutrition/goals'],
  'food-preferences': ['plan', 'food-preferences'],
  tasks: ['planning', 'tasks'],
  shopping: ['planning', 'shopping'],
  calendar: ['plan', 'calendar'],
  reminders: ['planning', 'reminders']
};
let registerMode = false,
  recoveryMode = false,
  current = 'summary',
  subtab = null,
  records = [],
  renderCounter = 0;
let calendarMonth = new Date(),
  calendarMode = 'month',
  calendarDay = null,
  toastTimer;
let filters = {};
let taskBoardState = null;
let settingsSection = 'goals';
const planArea = () => ['nutrition', 'diet', 'nutrition/goals', 'foods', 'food-preferences'].includes(subtab) ? 'nutrition' : subtab === 'calendar' ? 'calendar' : 'training';
const availableModules = () => modules;

function toast(message) {
  $('#toast').textContent = message;
  $('#toast').hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => $('#toast').hidden = true, 5000);
}
const number = v => new Intl.NumberFormat('es-ES', {
  maximumFractionDigits: 1
}).format(v || 0);
const dateLabel = v => v ? new Intl.DateTimeFormat('es-ES', {
  day: 'numeric',
  month: 'short',
  ...(v.includes('T') ? {
    timeZone: session()?.timezone
  } : {})
}).format(new Date(v.includes('T') ? v : v + 'T12:00:00')) : 'Sin fecha';
const hour = v => v ? new Intl.DateTimeFormat('es-ES', {
  hour: '2-digit',
  minute: '2-digit',
  timeZone: session().timezone
}).format(new Date(v)) : 'Todo el día';
const empty = (text, link = '', label = '') => `<div class="empty"><span class="empty-symbol">✧</span>${esc(text)}${link?`<br><a href="${link}">${esc(label)} →</a>`:''}</div>`;
const heading = (title, subtitle, actions = '') => `<div class="page-heading"><div><span class="eyebrow">TU BIENESTAR, DÍA A DÍA</span><h1>${esc(title)}</h1><p>${esc(subtitle)}</p></div><div class="heading-actions">${actions}</div></div>`;
const panel = (title, content, link = '', label = 'Ver todo') => `<section class="panel"><div class="panel-head"><h3>${esc(title)}</h3>${link?`<a href="${link}">${label} ↗</a>`:''}</div>${content}</section>`;

function showAuth() {
  resetGuided();
  forget();
  if (recoveryMode) showSignIn();
  if (registerMode) toggleAuth();
  $('#shell').hidden = true;
  $('#auth-screen').hidden = false;
}

function showPasswordReset(resetToken = '') {
  recoveryMode = true;
  registerMode = false;
  $('#auth-form').hidden = true;
  $('#password-reset-form').hidden = false;
  $('#auth-toggle').closest('.auth-switch').hidden = true;
  $('#auth-recovery').parentElement.hidden = true;
  $('#auth-title').textContent = resetToken ? 'Crea una nueva contraseña' : 'Recupera el acceso';
  $('#auth-description').textContent = resetToken ?
    'Elige una contraseña nueva y segura para continuar.' :
    'Te enviaremos un enlace de recuperación si existe una cuenta asociada.';
  $('#reset-token-wrap').hidden = !resetToken;
  $('#reset-email-wrap').hidden = Boolean(resetToken);
  $('#reset-token').value = resetToken;
  $('#reset-token').required = Boolean(resetToken);
  $('#reset-password').required = Boolean(resetToken);
  $('#reset-submit').textContent = resetToken ? 'Guardar nueva contraseña' : 'Enviar instrucciones';
  $('#reset-note').textContent = '';
  $('#reset-error').textContent = '';
}

function showSignIn() {
  recoveryMode = false;
  $('#password-reset-form').hidden = true;
  $('#auth-form').hidden = false;
  $('#auth-toggle').closest('.auth-switch').hidden = false;
  $('#auth-recovery').parentElement.hidden = false;
  if (registerMode) toggleAuth();
}

function enter() {
  const u = session();
  $('#auth-screen').hidden = true;
  $('#shell').hidden = false;
  $('#profile-name').textContent = u.name;
  $('#profile-role').textContent = 'Mi espacio personal';
  pollReminders(toast);
  $('#navigation').innerHTML = availableModules().map(([id, title, icon]) => `<a href="#${id}" data-nav="${id}"><span class="nav-icon" aria-hidden="true">${icon}</span>${title}</a>`).join('');
  $('#mobile-navigation').innerHTML = availableModules().map(([id, title, icon]) => `<a href="#${id}" data-mobile-nav="${id}">${icon}<span>${title}</span></a>`).join('');
  $('#theme-toggle').innerHTML = icon('moon') + '<span>Cambiar apariencia</span>';
  $('#logout').innerHTML = icon('logout') + '<span>Cerrar sesión</span>';
  const initials = u.name.split(/\s+/).slice(0, 2).map(n => n[0]).join('').toUpperCase();
  $('#avatar').textContent = initials;
  $('#top-avatar').textContent = initials;
  $('#today-label').textContent = new Intl.DateTimeFormat('es-ES', {
    weekday: 'short',
    day: 'numeric',
    month: 'long',
    timeZone: u.timezone
  }).format(new Date());
  route();
}

function toggleAuth() {
  if (recoveryMode) showSignIn();
  registerMode = !registerMode;
  $('#register-fields').hidden = !registerMode;
  $('#auth-name').required = registerMode;
  $('#auth-title').textContent = registerMode ? 'Un nuevo comienzo' : 'Qué bien verte de nuevo';
  $('#auth-description').textContent = registerMode ? 'Crea tu cuenta y empieza a cuidar de ti.' : 'Entra en tu espacio de bienestar.';
  $('#auth-submit').textContent = registerMode ? 'Crear mi cuenta ↗' : 'Entrar en FitLife ↗';
  $('#auth-switch-text').textContent = registerMode ? '¿Ya tienes una cuenta?' : '¿Es tu primera vez?';
  $('#auth-toggle').textContent = registerMode ? 'Iniciar sesión' : 'Crear una cuenta';
  $('#auth-password').autocomplete = registerMode ? 'new-password' : 'current-password';
  $('#auth-error').textContent = '';
}
$('#auth-toggle').onclick = toggleAuth;
$('#auth-recovery').onclick = () => showPasswordReset();
$('#auth-form').onsubmit = async e => {
  e.preventDefault();
  $('#auth-submit').disabled = true;
  $('#auth-error').textContent = '';
  try {
    let body = {
      email: $('#auth-email').value,
      password: $('#auth-password').value
    };
    if (registerMode) Object.assign(body, {
      name: $('#auth-name').value,
    });
    establish(await api('/auth/' + (registerMode ? 'register' : 'login'), {
      method: 'POST',
      body
    }));
    $('#auth-password').value = '';
    enter();
  } catch (error) {
    $('#auth-error').textContent = error.message;
  } finally {
    $('#auth-submit').disabled = false;
  }
};
$('#password-reset-form').onsubmit = async event => {
  event.preventDefault();
  const submit = $('#reset-submit');
  submit.disabled = true;
  $('#reset-error').textContent = '';
  try {
    const resetToken = $('#reset-token').value;
    if (resetToken) {
      await api('/auth/password-reset/confirm', {
        method: 'POST',
        body: {
          token: resetToken,
          password: $('#reset-password').value
        }
      });
      history.replaceState(null, '', '/');
      showSignIn();
      $('#auth-title').textContent = 'Contraseña actualizada';
      $('#auth-description').textContent = 'Ya puedes iniciar sesión con tu nueva contraseña.';
      $('#auth-email').focus();
      return;
    }
    const result = await api('/auth/password-reset/request', {
      method: 'POST',
      body: {
        email: $('#reset-email').value
      }
    });
    $('#reset-note').textContent = result.message;
    if (result.reset_token) {
      showPasswordReset(result.reset_token);
      $('#reset-note').textContent = 'Entorno local: continúa creando tu nueva contraseña.';
    }
  } catch (error) {
    $('#reset-error').textContent = error.message;
  } finally {
    submit.disabled = false;
  }
};
$('#logout').onclick = async () => {
  try {
    await leaveGuided();
    await api('/auth/logout', {
      method: 'POST'
    });
    showAuth();
  } catch (error) {
    toast(error.message);
  }
};
window.addEventListener('session-expired', showAuth);
const mobileQuery = matchMedia('(max-width:700px)');

function syncMenu() {
  const open = mobileQuery.matches && $('#sidebar').classList.contains('open');
  $('#sidebar').inert = mobileQuery.matches && !open;
  $('.workspace').inert = open;
  $('#mobile-navigation').inert = open;
  $('#menu-backdrop').hidden = !open;
  document.body.classList.toggle('menu-open', open);
  $('#menu-toggle').setAttribute('aria-expanded', String(open));
}
mobileQuery.addEventListener('change', syncMenu);
syncMenu();
$('#menu-toggle').onclick = () => {
  $('#sidebar').classList.toggle('open');
  syncMenu();
  if ($('#sidebar').classList.contains('open')) $('#menu-close').focus();
};
$('#menu-close').onclick = () => {
  $('#sidebar').classList.remove('open');
  syncMenu();
  $('#menu-toggle').focus();
};
$('#menu-backdrop').onclick = () => $('#menu-close').click();
document.addEventListener('keydown', e => {
  if (!mobileQuery.matches || !$('#sidebar').classList.contains('open')) return;
  if (e.key === 'Escape') {
    e.preventDefault();
    $('#menu-close').click();
  }
  if (e.key !== 'Tab') return;
  const controls = [...$('#sidebar').querySelectorAll('a,button')].filter(el => el.getClientRects().length);
  const first = controls[0],
    last = controls.at(-1);
  if (e.shiftKey && document.activeElement === first) {
    e.preventDefault();
    last.focus();
  } else if (!e.shiftKey && document.activeElement === last) {
    e.preventDefault();
    first.focus();
  }
});
let theme = localStorage.getItem('fitlife-theme') || (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');

function applyTheme() {
  document.documentElement.dataset.bsTheme = theme;
  document.querySelector('meta[name="theme-color"]').content = theme === 'dark' ? '#0d1426' : '#6152e7';
}
applyTheme();
$('#theme-toggle').onclick = () => {
  theme = theme === 'dark' ? 'light' : 'dark';
  applyTheme();
  localStorage.setItem('fitlife-theme', theme);
};
async function route() {
  if (!session()) return;
  const hash = location.hash.slice(1).split('?')[0] || 'summary';
  const legacy = legacyRoutes[hash];
  if (hash === 'habits') settingsSection = 'goals';
  current = legacy ? legacy[0] : (availableModules().some(([id]) => id === hash) || hash === 'settings' ? hash : 'summary');
  subtab = legacy ? legacy[1] : null;
  filters = {};
  $('#sidebar').classList.remove('open');
  syncMenu();
  document.querySelectorAll('[data-nav]').forEach(a => a.classList.toggle('active', a.dataset.nav === current));
  document.querySelectorAll('[data-mobile-nav]').forEach(a => {
    const selected = a.dataset.mobileNav === current;
    a.classList.toggle('active', selected);
    if (selected) a.setAttribute('aria-current', 'page');
    else a.removeAttribute('aria-current');
  });
  document.querySelectorAll('[data-nav]').forEach(a => {
    if (a.dataset.nav === current) a.setAttribute('aria-current', 'page');
    else a.removeAttribute('aria-current');
  });
  $('#breadcrumb').textContent = current === 'settings' ? 'Ajustes' : titles[current];
  await render();
}
window.addEventListener('hashchange', route);
async function render() {
  try { await leaveGuided(); } catch (error) { toast(error.message); return; }
  const generation = ++renderCounter;
  destroyTaskBoard();
  $('#main').innerHTML = '<div class="loading-state" role="status">Cargando tu espacio…</div>';
  try {
    let html, loadedTaskBoard = null;
    if (subtab === 'session') html = await sessionPage();
    else if (current === 'summary') html = await dashboard();
    else if (current === 'planning' && activeKind() === 'tasks') {
      const page = await tasksPage();
      html = page.html;
      loadedTaskBoard = page.board;
    }
    else if (['plan', 'planning'].includes(current)) html = await workspacePage();
    else if (current === 'settings') html = await settingsPage();
    else html = await resourcePage();
    if (generation !== renderCounter) return;
    taskBoardState = loadedTaskBoard;
    $('#main').innerHTML = html;
    bindPage();
    bindWellness({
      render,
      toast,
      records,
      kind: activeKind(),
      openEditor
    });
  } catch (error) {
    if (generation === renderCounter) {
      $('#main').innerHTML = heading('No hemos podido cargar esta vista', error.message, '<button class="btn btn-light" id="retry">Reintentar</button>');
      $('#retry').onclick = render;
    }
  }
}

function metric(label, value, unit, foot, glyph, color = '') {
  return `<section class="metric"><div class="metric-head">${label}<span class="metric-icon ${color}">${icon(glyph === '↗' ? 'move' : glyph === '♧' ? 'food' : glyph === '☑' || glyph === '🛒' ? 'list' : 'target')}</span></div><div class="metric-value"><strong>${value}</strong><span>${unit}</span></div><div class="metric-foot">${foot}</div></section>`;
}

function eventRows(items) {
  return items.slice(0, 5).map((e, i) => `<div class="mini-row"><span class="time-marker">${hour(e.start_at)}</span><div class="event-line ${i%2?'purple':''}"><strong>${esc(e.title)}</strong><small>${esc(e.location || (e.end_at?`${hour(e.start_at)} – ${hour(e.end_at)}`:'Todo el día'))}</small></div></div>`).join('');
}
async function dashboard() {
  const [data, progress] = await Promise.all([api('/summary/today'), api('/wellness/progress')]);
  records = data.upcoming?.days.flatMap(day => day.tasks) || data.tasks;
  const n = data.nutrition,
    goal = n.goals,
    percent = goal?.calories ? Math.min(100, n.totals.calories / goal.calories * 100) : 0;
  const bars = [
    ['Proteínas', 'protein', 'var(--mint)'],
    ['Carbohidratos', 'carbs', 'var(--coral)'],
    ['Grasas', 'fat', 'var(--violet)']
  ].map(([label, key, color]) => `<div class="macro-row"><div class="macro-row-head"><span>${label}</span><span>${number(n.totals[key])} / ${goal?number(goal[key]):'—'} g</span></div><div class="thin-track"><span style="width:${goal?.[key]?Math.min(100,n.totals[key]/goal[key]*100):0}%;background:${color}"></span></div></div>`).join('');
  const nutrition = `<div class="macro-layout"><div class="calorie-ring"><svg viewBox="0 0 140 140" aria-label="${Math.round(percent)}% del objetivo calórico"><circle cx="70" cy="70" r="58" fill="none" stroke="var(--line)" stroke-width="9"/><circle cx="70" cy="70" r="58" fill="none" stroke="var(--mint)" stroke-width="9" stroke-linecap="round" stroke-dasharray="${percent*3.644} 365"/></svg><div class="ring-label"><strong>${number(n.totals.calories)}</strong><small>de ${goal?number(goal.calories):'—'} kcal</small></div></div><div class="macro-bars">${bars}</div></div><div class="meal-list">${n.meals.length?n.meals.slice(0,3).map(m=>`<div class="mini-row"><span class="row-badge">◉</span><div class="row-body"><strong>${esc(m.title)}</strong><small>${m.items.length} alimentos · ${hour(m.occurred_at)}</small></div><span class="row-meta">${number(m.totals.calories)} kcal</span></div>`).join(''):empty('Todavía no has registrado comidas.','#nutrition','Registrar mi primera comida')}</div>`;
  const pendingShopping = data.shopping?.pending || [];
  const shopping = pendingShopping.length ? pendingShopping.slice(0, 4).map(item => `<div class="mini-row"><span class="row-badge">🛒</span><div class="row-body"><strong>${esc(item.title)}</strong><small>${number(item.quantity)} ${esc(item.unit)} · ${esc(item.category)}</small></div></div>`).join('') : empty('Tu lista está vacía.', '#shopping', 'Crear lista');
  return heading(`Hola, ${session().name.split(' ')[0]} ☀`, 'Cada pequeño paso cuenta. Así va tu día.', `<span class="date-pill">▦ &nbsp; ${new Intl.DateTimeFormat('es-ES',{weekday:'long',day:'numeric',month:'long',timeZone:session().timezone}).format(new Date())}</span>`) + onboarding(progress) + `<div class="quick-actions"><a href="#workouts">↗ Registrar entrenamiento</a><a href="#nutrition">◉ Registrar comida</a><a href="#tasks">✓ Añadir tarea</a><a href="#shopping">🛒 Mi compra</a></div>` + progressView(progress) + `<div class="metric-grid">${metric('Energía de hoy',number(n.totals.calories),'kcal',goal?`Objetivo: ${number(goal.calories)} kcal`:'Define tu objetivo diario','♧','orange')}${metric('Entrenamiento',number(data.workouts.reduce((s,w)=>s+w.duration_minutes,0)),'minutos',`${data.workouts.length} sesiones registradas`,'↗')}${metric('Tareas pendientes',number(data.tasks.length),'tareas','Un paso cada vez','☑','purple')}${metric('Lista de la compra',number(data.shopping.pending_count),'artículos','Pendientes por comprar','🛒','blue')}</div>${upcomingView(data.upcoming)}<div class="dashboard-grid"><div class="stack">${panel('Tu nutrición de hoy',nutrition,'#nutrition')}${panel('Movimiento que suma',data.workouts.length?data.workouts.map(w=>`<div class="mini-row"><span class="row-badge">↗</span><div class="row-body"><strong>${esc(w.title)}</strong><small>${w.duration_minutes == null ? 'Sin duración' : w.duration_minutes + ' min'} · ${w.exercises.length} ejercicios</small></div><span class="tag">Completado</span></div>`).join(''):empty('Tu próxima sesión empieza con un pequeño paso.','#training','Registrar entrenamiento'),'#training')}</div><div class="stack">${panel('Lista de la compra',shopping,'#shopping')}${panel('Tu agenda de hoy',data.events.length?eventRows(data.events):empty('Un día con espacio para lo que importa.'),'#calendar')}</div></div>`;
}

let shoppingHistory = [];

function purchaseCard(item) {
  return `<article class="record-card"><div class="record-top"><span class="eyebrow">Comprado</span><small>${dateLabel(item.purchased_at)}</small></div><h3>${esc(item.title)}</h3><p>${number(item.quantity)} ${esc(item.unit)} <span class="tag">${esc(item.category)}</span> · ${esc(item.supermarket || 'Sin supermercado')}</p></article>`;
}

function shoppingGroups(items) {
  const groups = new Map();
  for (const item of items) {
    const store = item.supermarket || 'Sin supermercado';
    if (!groups.has(store)) groups.set(store, []);
    groups.get(store).push(item);
  }
  return [...groups].sort(([a],[b]) => a.localeCompare(b, 'es')).map(([store, rows]) =>
    `<h3 class="shopping-store-title">🛒 ${esc(store)}</h3>${rows.map(item => recordCard('shopping',item)).join('')}`).join('');
}

async function shoppingPage() {
  const [list, history] = await Promise.all([api('/shopping?' + filterParams() + '&status=pending'), api('/shopping/history?' + filterParams())]);
  records = list.items;
  shoppingHistory = history.items;
  const pending = `<div id="shopping-pending-grid" class="record-grid mt-3">${shoppingGroups(records)}</div>${records.length ? '' : empty('No tienes nada pendiente. Añade lo que necesites comprar.')}<button class="btn btn-light btn-sm mt-3" id="shopping-more" ${records.length < 50 ? 'hidden' : ''}>Cargar más artículos</button>`;
  const past = `<div id="shopping-history-grid" class="record-grid mt-3">${shoppingHistory.map(purchaseCard).join('')}</div>${shoppingHistory.length ? '' : empty('Todavía no hay compras registradas.')}<button class="btn btn-light btn-sm mt-3" id="history-more" ${shoppingHistory.length < 50 ? 'hidden' : ''}>Cargar más compras</button>`;
  return heading('Lista de la compra', 'Prepara lo que necesitas y conserva el historial de tus compras.', '<button class="btn btn-light" id="download-shopping">Descargar lista</button><button class="btn btn-light" id="shopping-reminder">Recordarme la compra</button><button class="btn btn-light" id="use-favorite">☆ Favoritos</button><button class="btn btn-light" id="save-shopping-list">Guardar lista favorita</button><button class="btn btn-primary" id="new-record">＋ Añadir artículo</button>') + workspaceTabs('shopping') + filterBar('shopping') + '<p class="field-help">El intervalo de fechas filtra el historial de compras.</p>' + panel('Pendiente de comprar', pending) + panel('Historial de compras', past);
}

async function loadShopping(history) {
  const button = $(history ? '#history-more' : '#shopping-more');
  button.disabled = true;
  try {
    const items = history ? shoppingHistory : records;
    const data = await api((history ? '/shopping/history?' : '/shopping?status=pending&') + filterParams(items.length));
    items.push(...data.items);
    $(history ? '#shopping-history-grid' : '#shopping-pending-grid').insertAdjacentHTML('beforeend', data.items.map(item => history ? purchaseCard(item) : recordCard('shopping', item)).join(''));
    if (!history) $('#shopping-pending-grid').innerHTML = shoppingGroups(records);
    button.hidden = data.items.length < 50;
    bindPage();
    bindWellness({
      render,
      toast,
      records,
      kind: 'shopping',
      openEditor
    });
  } catch (error) {
    toast(error.message);
  } finally {
    button.disabled = false;
  }
}

async function workspacePage() {
  const kind = activeKind();
  if (kind === 'calendar') return await calendarPage();
  if (kind === 'shopping') return await shoppingPage();
  return resourcePage();
}

async function tasksPage() {
  const board = await loadTaskBoard(filters);
  records = board.columns.flatMap(column => column.items);
  return {board, html: heading('Organización', 'Da prioridad a lo importante y avanza a tu ritmo.', '<button class="btn btn-primary" id="new-record">＋ Añadir</button>')
    + workspaceTabs('tasks') + filterBar('tasks') + board.html};
}

function planNavigation() {
  if (current !== 'plan') return '';
  const areas = [['training', 'workouts', 'Entrenamiento'], ['nutrition', 'nutrition', 'Nutrición'], ['calendar', 'calendar', 'Agenda']];
  return `<div class="plan-navigation" aria-label="Áreas del plan"><div class="plan-area-links">${areas.map(([area, route, label]) => `<a href="#${route}" class="${planArea() === area ? 'active' : ''}" ${planArea() === area ? 'aria-current="page"' : ''}>${label}</a>`).join('')}</div><div class="mobile-plan-picker"><label class="visually-hidden" for="plan-area">Sección del plan</label><select id="plan-area" class="form-select">${areas.map(([area, route, label]) => `<option value="${route}" ${planArea() === area ? 'selected' : ''}>${label}</option>`).join('')}</select></div></div>`;
}

function workspaceTabs(kind) {
  return planNavigation() + (kind === 'calendar' ? '' : `<div class="tabs workspace-tabs">${tabsFor().map(([id,label]) => `<button data-tab="${id}" class="${id === kind ? 'active' : ''}" aria-pressed="${id === kind}">${label}</button>`).join('')}</div>`);
}

function planTools(kind) {
  if (current !== 'plan') return '';
  const advanced = planArea() === 'nutrition' ? [['foods', 'Mis alimentos'], ['food-preferences', 'Preferencias']] : planArea() === 'training' ? [['limitations', 'Limitaciones']] : [];
  return `<details class="advanced-tools" ${advanced.some(([id]) => id === kind) ? 'open' : ''}><summary>Más opciones</summary><div class="heading-actions"><button id="copy-week" class="btn btn-light btn-sm">Copiar semana</button>${['workouts','nutrition'].includes(kind) ? '<button class="btn btn-light btn-sm" id="use-favorite">☆ Favoritos</button>' : ''}</div>${advanced.length ? `<div class="tabs">${advanced.map(([id,label]) => `<button data-tab="${id}" class="${id === kind ? 'active' : ''}">${label}</button>`).join('')}</div>` : ''}</details>`;
}

function tabsFor() {
  if (current === 'plan') return planArea() === 'nutrition' ? [
    ['nutrition', 'Registro'],
    ['diet', 'Plan semanal'],
    ['nutrition/goals', 'Objetivos']
  ] : [
    ['workouts', 'Historial'],
    ['routine', 'Rutinas'],
    ['progress', 'Evolución']
  ];
  return {
    planning: [
      ['tasks', 'Tareas'],
      ['shopping', 'Compra'],
      ['reminders', 'Recordatorios']
    ]
  } [current];
}

function activeKind() {
  return subtab || tabsFor()?.[0]?.[0] || current;
}

function filterParams(offset = 0) {
  return new URLSearchParams({
    ...Object.fromEntries(Object.entries(filters).filter(([, v]) => v)),
    offset,
    limit: 50
  });
}

function filterBar(kind) {
  const dates = ['workouts', 'nutrition', 'progress', 'nutrition/goals', 'routine', 'diet', 'tasks', 'shopping', 'reminders'].includes(kind);
  return `<details class="filter-panel" ${Object.values(filters).some(Boolean) ? 'open' : ''}><summary>Buscar y filtrar</summary><form id="filter-form" class="filter-fields">${field('Buscar por nombre', 'q', filters.q || '', 'text', {required: false})}${dates ? field('Desde', 'start', filters.start || '', 'date', {required: false}) + field('Hasta', 'end', filters.end || '', 'date', {required: false}) : ''}${kind === 'tasks' ? field('Filtrar por estado', 'status', filters.status || '', 'select', {required: false, items: [['', 'Todos'], ['pending', 'Pendiente'], ['in_progress', 'En curso'], ['done', 'Completada']]}) + field('Filtrar por prioridad', 'priority', filters.priority || '', 'select', {required: false, items: [['', 'Todas'], ['high', 'Alta'], ['medium', 'Media'], ['low', 'Baja']]}) : ''}${kind === 'shopping' ? field('Filtrar por categoría', 'category', filters.category || '', 'text', {required: false}) : ''}<div class="heading-actions"><button class="btn btn-primary btn-sm">Aplicar filtros</button><button type="button" class="btn btn-light btn-sm" id="clear-filters">Limpiar</button></div></form></details>`;
}

async function resourcePage() {
  const kind = activeKind();
  const data = await api('/' + kind + '?' + filterParams());
  records = data.items;
  let html = heading(current === 'plan' ? titles[planArea()] : titles[current], {
    plan: 'Organiza tu semana y consulta tu progreso.',
    training: 'Sesiones, rutinas y evolución en un mismo espacio.',
    nutrition: 'Alimenta tus objetivos, disfruta del proceso.',
    planning: 'Tareas, compras y recordatorios para organizar tu día.'
  } [current], '<button class="btn btn-primary" id="new-record">＋ Añadir</button>' );
  html = `<div class="resource-workspace ${current === 'plan' ? 'plan-workspace' : ''}">` + html + workspaceTabs(kind) + await guidedIntro(kind) + planTools(kind) + excelImportCard(kind) + filterBar(kind);
  if (kind === 'progress') {
    const stats = await api('/progress/stats');
    html += `<div class="metric-grid">${metric('Últimos 28 días',stats.sessions,'sesiones','Constancia que suma','↗')}${metric('Tiempo activo',number(stats.minutes),'minutos','Tiempo para cuidarte','◷')}${metric('Volumen',number(stats.volume_kg),'kg','Series × repeticiones × carga','◇')}${metric('Adherencia',stats.adherence_percent===null?'—':stats.adherence_percent+'%','','Sesiones de tus planes activos','☑')}</div>`;
    if (stats.measurements.length > 1) {
      const weights = stats.measurements.map(x => x.weight_kg);
      const min = Math.min(...weights) - 1,
        max = Math.max(...weights) + 1;
      const points = weights.map((v, i) => `${20+i/(weights.length-1)*760},${120-(v-min)/(max-min)*100}`).join(' ');
      html += panel('Tu evolución de peso', `<svg class="sparkline" viewBox="0 0 800 145" role="img" aria-label="Evolución de ${weights[0]} a ${weights.at(-1)} kilogramos"><line x1="20" x2="780" y1="120" y2="120" stroke="var(--line)"/><polyline points="${points}" fill="none" stroke="var(--primary)" stroke-width="3"/></svg><p class="muted">${number(weights[0])} kg → ${number(weights.at(-1))} kg</p>`);
    }
  }
  html += records.length ? `<div class="record-grid mt-3">${records.map(r=>recordCard(kind,r)).join('')}</div>` : panel(titles[kind], empty('Aquí empieza tu próximo hábito. Añade tu primer registro.'));
  html += `<div class="heading-actions mt-4"><button class="btn btn-light btn-sm" id="load-more">Cargar más registros</button></div>`;
  return html + '</div>';
}

function recordCard(kind, r) {
  let details = '';
  if (kind === 'workouts') details = `<p class="muted">${r.duration_minutes == null ? 'Sin duración' : r.duration_minutes + ' min'} · Esfuerzo ${r.effort ?? '—'}/10 · ${number(r.volume_kg)} kg de volumen</p><ul class="detail-list">${r.exercises.map(e=>`<li><strong>${esc(e.name)}</strong> <button class="text-button" data-exercise-history="${esc(e.name)}">Ver evolución</button>${e.muscle ? ' · ' + esc(e.muscle) : ''}${e.target ? '<br>Objetivo: ' + esc(e.target) : ''}<br>${e.set_details?.length ? e.set_details.map((s,i)=>`<span class="set-badge">S${i+1}: ${s.weight_kg == null ? '—' : number(s.weight_kg)} kg × ${s.reps ?? '—'}${s.duration_seconds != null ? ' · ' + s.duration_seconds + ' s' : ''}${s.reps == null && s.duration_seconds == null ? ' · pendiente' : ''}</span>`).join(' ') : e.sets + ' × ' + e.reps + ' · ' + number(e.weight_kg) + ' kg'}</li>`).join('')}</ul>`;
  if (kind === 'nutrition') details = `<p>${number(r.totals.calories)} kcal <span class="tag">${r.estimated?'Estimación editable':'Registro manual'}</span></p><p class="muted">P ${number(r.totals.protein)} g · C ${number(r.totals.carbs)} g · G ${number(r.totals.fat)} g</p><ul class="detail-list">${r.items.map(i=>`<li>${esc(i.name)} · ${number(i.grams)} g</li>`).join('')}</ul>`;
  if (['foods', 'nutrition/goals'].includes(kind)) details = `<p>${number(r.calories)} kcal ${kind==='foods'?'/ 100 g':'al día'}</p><p class="muted">Proteínas ${number(r.protein)} g · Carbohidratos ${number(r.carbs)} g · Grasas ${number(r.fat)} g</p>`;
  if (kind === 'tasks') details = `<p><span class="tag ${r.priority==='high'?'orange':''}">Prioridad ${{high:'alta',medium:'media',low:'baja'}[r.priority]}</span> <span class="tag purple">${{pending:'Pendiente',in_progress:'En curso',done:'Completada'}[r.status]}</span></p>`;
  if (kind === 'shopping') details = `<p>${number(r.quantity)} ${esc(r.unit)} <span class="tag">${esc(r.category)}</span> · ${esc(r.supermarket || 'Sin supermercado')}</p>`;
  if (kind === 'reminders') details = `<p>${dateLabel(r.remind_at)} · ${hour(r.remind_at)} <span class="tag">${{none:'Una vez',daily:'Cada día',weekly:'Cada semana'}[r.repeat]}</span> <span class="tag">${r.enabled ? 'Activo' : 'Pausado'}</span></p><p class="field-help">Aviso local mientras FitLife está abierto.</p>`;
  if (kind === 'progress') details = `<p>${number(r.weight_kg)} kg${r.waist_cm?' · Cintura '+number(r.waist_cm)+' cm':''}${r.body_fat_percent?' · Grasa '+number(r.body_fat_percent)+'%':''}</p>`;
  if (['routine', 'diet'].includes(kind)) details = `<p><span class="tag ${r.active?'':'orange'}">${r.active?'Activo':'Borrador'}</span> <span class="muted">v${r.version}</span></p>` + r.days.map(d => `<details class="mt-2"><summary>${['','Lunes','Martes','Miércoles','Jueves','Viernes','Sábado','Domingo'][d.day]} · ${kind==='routine'?d.exercises.length+' ejercicios':d.meals.length+' comidas'}</summary><ul class="detail-list">${(kind==='routine'?d.exercises.map(e=>`${e.name} · ${e.sets} × ${e.reps}`):d.meals.map(m=>`${m.title}: ${m.items.map(i=>i.name+' ('+i.grams+' g)').join(', ')}`)).map(t=>`<li>${esc(t)}</li>`).join('')}</ul>${kind==='diet'?`<small>${number(r.daily_totals.find(t=>t.day===d.day)?.calories)} kcal en este día</small>`:''}</details><div class="record-actions">${dayActions(kind,r,d)}</div>`).join('');
  if (kind === 'limitations') details = `<span class="tag">${r.active?'Activa':'Archivada'}</span>`;
  if (kind === 'food-preferences') details = `<span class="tag">${{allergy:'Alergia',intolerance:'Intolerancia',preference:'Preferencia',avoid:'Evitar'}[r.kind]}</span>`;
  return `<article class="record-card"><div class="record-top"><span class="eyebrow">${esc(titles[kind])}</span><small>${dateLabel(kind === 'workouts' ? r.occurred_at : r.occurred_at || r.date || r.due_date || r.week_start || r.created_at)}</small></div><h3>${esc(r.title || r.name || (kind==='progress'?'Registro corporal':'Objetivo nutricional'))}</h3>${details}${r.notes?`<p class="muted mt-3">${esc(r.notes)}</p>`:''}<div class="record-actions">${kind==='tasks'&&r.status!=='done'?`<button class="btn btn-light btn-sm" data-complete="${r.id}">✓ Completar</button>`:''}${kind==='shopping'?`<button class="btn btn-primary btn-sm" data-purchase="${r.id}">✓ Comprado</button>`:''}<button class="btn btn-light btn-sm" data-edit="${r.id}">Editar</button>${['workouts','nutrition','shopping'].includes(kind) ? `<button class="text-button" data-favorite="${r.id}" aria-label="Guardar ${esc(r.title)} como favorito">☆ Favorito</button>` : ''}<button class="text-button" data-delete="${r.id}" aria-label="Eliminar ${esc(r.title || r.name || 'registro')}">Eliminar</button></div></article>`;
}
async function openEditor(kind, record = {}) {
  const dialog = $('#editor');
  $('#editor-title').textContent = (record.id ? 'Editar · ' : 'Añadir · ') + titles[kind];
  $('#editor-error').textContent = '';
  $('#editor-form').querySelector('[type="submit"]').disabled = false;
  $('#editor-fields').innerHTML = '<div class="loading-state">Cargando formulario…</div>';
  $('#editor-form').onsubmit = e => e.preventDefault();
  dialog.showModal();
  try {
    await resourceForm($('#editor-fields'), kind, record);
    $('#editor-form').onsubmit = async e => {
      e.preventDefault();
      const btn = e.submitter;
      btn.disabled = true;
      $('#editor-error').textContent = '';
      try {
        const body = readResource($('#editor-fields'), kind, record);
        await api('/' + kind + (record.id ? '/' + record.id : ''), {
          method: record.id ? 'PUT' : 'POST',
          headers: record.id ? {
            'If-Match': String(record.version)
          } : {},
          body
        });
        dialog.close();
        toast('Registro guardado');
        await render();
      } catch (error) {
        $('#editor-error').textContent = error.message;
      } finally {
        btn.disabled = false;
      }
    };
  } catch (error) {
    $('#editor-error').textContent = error.message;
  }
}
$('#editor-close').onclick = $('#editor-cancel').onclick = () => $('#editor').close();

function confirmDelete() {
  return new Promise(resolve => {
    $('#confirm-dialog').showModal();
    $('#confirm-yes').onclick = () => {
      $('#confirm-dialog').close();
      resolve(true);
    };
    $('#confirm-no').onclick = () => {
      $('#confirm-dialog').close();
      resolve(false);
    };
    $('#confirm-dialog').oncancel = () => resolve(false);
  });
}
async function completeTask(id) {
  try {
    const r = records.find(r => r.id === id) || await api('/tasks/' + id);
    await api('/tasks/' + id, {
      method: 'PUT',
      headers: {
        'If-Match': String(r.version)
      },
      body: {
        title: r.title,
        notes: r.notes,
        priority: r.priority,
        status: 'done',
        due_date: r.due_date
      }
    });
    toast('Una cosa menos. ¡Bien hecho!');
    render();
  } catch (error) {
    toast(error.message);
  }
}

async function purchaseShopping(id) {
  try {
    const item = records.find(record => record.id === id) || await api('/shopping/' + id);
    await api('/shopping/' + id + '/purchase', {
      method: 'POST',
      headers: {
        'If-Match': String(item.version)
      }
    });
    toast('Compra guardada en tu historial');
    render();
  } catch (error) {
    toast(error.message);
  }
}

function bindPage() {
  if ($('#plan-area')) $('#plan-area').onchange = e => { location.hash = e.target.value; };
  if ($('#shopping-reminder')) $('#shopping-reminder').onclick = () => openEditor('reminders', {title:'Hacer la compra',repeat:'weekly'});
  if ($('#download-shopping')) $('#download-shopping').onclick = async () => {
    const button = $('#download-shopping'); button.disabled = true;
    try {
      const blob = await api('/shopping/export', {blob:true});
      const url = URL.createObjectURL(blob), link = document.createElement('a');
      link.href = url; link.download = 'compra-fitlife.txt'; link.click();
      setTimeout(() => URL.revokeObjectURL(url),1000);
    } catch(error) {toast(error.message);} finally {button.disabled = false;}
  };

  bindGuided({toast, render, records, confirmDelete});
  if (taskBoardState && document.querySelector('#task-board')) bindTaskBoard(taskBoardState, {
    refresh: render, notify: toast,
    edit: record => openEditor('tasks', record),
    add: status => openEditor('tasks', {status}),
    remove: async record => {
      if (!(await confirmDelete())) return;
      try {
        await api('/tasks/' + record.id, {method: 'DELETE', headers: {'If-Match': String(record.version)}});
        toast('Tarea eliminada');
        await render();
      } catch (error) { toast(error.message); }
    }
  });
  document.querySelectorAll('[data-tab]').forEach(b => b.onclick = () => {
    subtab = b.dataset.tab;
    filters = {};
    render();
  });
  if ($('#new-record')) $('#new-record').onclick = () => openEditor(activeKind());
  document.querySelectorAll('[data-edit]').forEach(b => b.onclick = () => openEditor(activeKind(), records.find(r => r.id === b.dataset.edit)));
  document.querySelectorAll('[data-delete]').forEach(b => b.onclick = async () => {
    if (await confirmDelete()) {
      try {
        const r = records.find(r => r.id === b.dataset.delete);
        await api('/' + activeKind() + '/' + r.id, {
          method: 'DELETE',
          headers: {
            'If-Match': String(r.version)
          }
        });
        toast('Registro eliminado');
        render();
      } catch (error) {
        toast(error.message);
      }
    }
  });
  document.querySelectorAll('[data-task],[data-complete]').forEach(b => b.onclick = () => completeTask(b.dataset.task || b.dataset.complete));
  document.querySelectorAll('[data-reminder-edit]').forEach(button => button.onclick = async () => {
    try {
      await openEditor('reminders', await api('/reminders/' + button.dataset.reminderEdit));
    } catch (error) {
      toast(error.message);
    }
  });
  document.querySelectorAll('[data-purchase]').forEach(b => b.onclick = () => purchaseShopping(b.dataset.purchase));
  if ($('#load-more')) $('#load-more').onclick = loadMore;
  if ($('#shopping-more')) $('#shopping-more').onclick = () => loadShopping(false);
  if ($('#history-more')) $('#history-more').onclick = () => loadShopping(true);
  bindExcelImports(kind => {
    if (location.hash === '#' + kind) render();
    else location.hash = '#' + kind;
  }, toast);
  if (activeKind() === 'calendar') bindCalendar();
  if ($('#filter-form')) $('#filter-form').onsubmit = e => {
    e.preventDefault();
    filters = Object.fromEntries(new FormData(e.target).entries());
    render();
  };
  if ($('#clear-filters')) $('#clear-filters').onclick = () => {
    filters = {};
    render();
  };
  if (current === 'settings') bindSettings();
}
async function loadMore() {
  const btn = $('#load-more');
  btn.disabled = true;
  try {
    const data = await api('/' + activeKind() + '?' + filterParams(records.length));
    if (!data.items.length) {
      toast('Ya estás al día. No hay más registros.');
      return;
    }
    records.push(...data.items);
    let grid = $('.record-grid');
    if (!grid) {
      grid = document.createElement('div');
      grid.className = 'record-grid mt-3';
      $('#load-more').parentElement.before(grid);
    }
    grid.insertAdjacentHTML('beforeend', data.items.map(r => recordCard(activeKind(), r)).join(''));
    bindPage();
    bindWellness({
      render,
      toast,
      records,
      kind: activeKind(),
      openEditor
    });
  } catch (error) {
    toast(error.message);
  } finally {
    btn.disabled = false;
  }
}
async function calendarPage() {
  const y = calendarMonth.getFullYear(),
    m = calendarMonth.getMonth();
  const first = new Date(y, m, 1),
    last = new Date(y, m + 1, 0);
  const iso = d => `${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`;
  calendarDay = calendarDay || dateToday();
  const data = await api('/calendar/agenda?start=' + (calendarMode === 'agenda' ? calendarDay : iso(first)) + '&end=' + (calendarMode === 'agenda' ? calendarDay : iso(last)));
  records = data.items;
  let html = heading('Tu tiempo, en equilibrio', 'Haz espacio para tus objetivos y para ti.', '<button id="new-event" class="btn btn-primary">＋ Crear evento</button>') + planNavigation() + planTools('calendar') + `<div class="calendar-toolbar"><div class="heading-actions"><button class="btn btn-light btn-sm" id="prev-month" aria-label="Mes anterior">←</button><h2 class="m-0">${new Intl.DateTimeFormat('es-ES',{month:'long',year:'numeric'}).format(first)}</h2><button class="btn btn-light btn-sm" id="next-month" aria-label="Mes siguiente">→</button></div><div class="heading-actions"><button id="calendar-today" class="btn btn-light btn-sm">Hoy</button><button id="calendar-view" class="btn btn-light btn-sm">${calendarMode==='month'?'Ver día':'Ver mes'}</button></div></div>`;
  if (calendarMode === 'agenda') return html + field('Día de la agenda', 'calendar-day', calendarDay, 'date') + panel('Tu agenda', data.items.length ? data.items.map(e => `<div class="mini-row"><span class="time-marker">${dateLabel(e.start_at || e.start_date)}</span><div class="row-body"><strong>${esc(e.title)}</strong><small>${hour(e.start_at)} · ${esc(e.location || 'Sin ubicación')}</small></div><button class="btn btn-light btn-sm" data-event="${e.id}">Ver</button></div>`).join('') : empty('No tienes eventos este día.'));
  const start = new Date(first);
  start.setDate(start.getDate() - ((start.getDay() + 6) % 7));
  html += '<div class="calendar-grid">' + ['LUN', 'MAR', 'MIÉ', 'JUE', 'VIE', 'SÁB', 'DOM'].map(d => `<div class="calendar-weekday">${d}</div>`).join('');
  for (let i = 0; i < 42; i++) {
    const d = new Date(start);
    d.setDate(start.getDate() + i);
    const day = iso(d);
    const events = records.filter(e => e.start_date ? (e.start_date <= day && e.end_date > day) : localDateTime(e.start_at).slice(0, 10) === day);
    html += `<div class="calendar-cell ${d.getMonth()!==m?'other':''} ${day===dateToday()?'today':''}"><button class="calendar-day-select" data-calendar-day="${day}" aria-label="${day}: ${events.length} eventos">${d.getDate()}<small class="mobile-event-count">${events.length ? '● ' + events.length : ''}</small></button>${events.map(e=>`<button class="calendar-event" data-event="${e.id}" title="${esc(e.title)}">${e.start_at?hour(e.start_at)+' ':''}${esc(e.title)}</button>`).join('')}</div>`;
  }
  return html + '</div><p class="field-help mt-3">Las ediciones de eventos recurrentes se aplican a toda la serie.</p>';
}

function bindCalendar() {
  document.querySelectorAll('[data-calendar-day]').forEach(button => button.onclick = () => {
    calendarDay = button.dataset.calendarDay;
    calendarMode = 'agenda';
    render();
  });
  if ($('[name="calendar-day"]')) $('[name="calendar-day"]').onchange = e => {
    calendarDay = e.target.value;
    render();
  };
  $('#new-event').onclick = () => openEditor('calendar');
  $('#prev-month').onclick = () => {
    calendarMonth.setMonth(calendarMonth.getMonth() - 1);
    render();
  };
  $('#next-month').onclick = () => {
    calendarMonth.setMonth(calendarMonth.getMonth() + 1);
    render();
  };
  $('#calendar-today').onclick = () => {
    calendarMonth = new Date();
    calendarDay = dateToday();
    render();
  };
  $('#calendar-view').onclick = () => {
    calendarMode = calendarMode === 'month' ? 'agenda' : 'month';
    render();
  };
  document.querySelectorAll('[data-event]').forEach(b => b.onclick = async () => {
    try {
      const event = await api('/calendar/' + b.dataset.event);
      await openEditor('calendar', event);
      const remove = document.createElement('button');
      remove.type = 'button';
      remove.className = 'btn btn-light';
      remove.textContent = 'Eliminar evento';
      remove.onclick = async () => {
        if (await confirmDelete()) {
          try {
            await api('/calendar/' + event.id, {
              method: 'DELETE',
              headers: {
                'If-Match': String(event.version)
              }
            });
            $('#editor').close();
            render();
          } catch (error) {
            $('#editor-error').textContent = error.message;
          }
        }
      };
      $('#editor-fields').append(remove);
    } catch (error) {
      toast(error.message);
    }
  });
}
async function settingsPage() {
  const u = session();
  const parts = await personalSettings();
  const categories = [
    ['goals', 'Metas y hábitos', 'Tu ritmo y tus objetivos', 'target'],
    ['account', 'Mi cuenta', 'Perfil y contraseña', 'user'],
    ['data', 'Mis datos', 'Copias y modo sin conexión', 'data'],
    ['application', 'Aplicación', 'Instalación y avisos', 'phone']
  ];
  const account = panel('Tu perfil', `<p class="section-description">Mantén tus datos al día para personalizar tu experiencia.</p><form id="profile-form"><div class="field-grid">${field('Nombre','profile-name',u.name)}${field('Zona horaria','profile-timezone',u.timezone)}</div><p class="field-help">Usamos tu zona horaria para la agenda y los resúmenes diarios.</p><button class="btn btn-primary mt-3">Guardar perfil</button></form>`) + panel('Contraseña', `<p class="section-description">Protege tu espacio personal. Al cambiarla se cerrarán tus sesiones activas.</p><form id="password-change-form">${field('Contraseña actual','current-password','','password',{help:'Confirma tu contraseña actual para continuar.'})}<div class="field-grid">${field('Nueva contraseña','new-password','','password',{help:'Al menos 12 caracteres.'})}${field('Repite la nueva contraseña','confirm-password','','password')}</div><p id="password-change-error" class="error-text" role="alert"></p><button class="btn btn-primary mt-3">Cambiar contraseña</button></form>`);
  const content = {
    goals: parts.goals,
    account,
    data: parts.data,
    application: parts.application
  };
  return heading('Ajustes', 'Tu espacio, tus reglas. Personaliza cómo quieres cuidarte.') + `<div class="settings-layout"><div class="settings-rail"><div class="settings-categories" role="tablist" aria-label="Secciones de Ajustes">${categories.map(([id, label, description, glyph]) => `<button role="tab" id="setting-tab-${id}" data-setting-tab="${id}" aria-controls="setting-${id}" aria-selected="${id === settingsSection}" tabindex="${id === settingsSection ? 0 : -1}" class="setting-category ${id === settingsSection ? 'active' : ''}"><span class="setting-icon">${icon(glyph)}</span><span><strong>${label}</strong><small>${description}</small></span></button>`).join('')}</div><div class="privacy-card">${icon('shield')}<strong>Tu espacio es privado</strong><p>Tus metas, tus registros y tus datos. Siempre bajo tu control.</p></div></div><div class="settings-content">${categories.map(([id]) => `<section id="setting-${id}" role="tabpanel" aria-labelledby="setting-tab-${id}" ${id === settingsSection ? '' : 'hidden'}>${content[id]}</section>`).join('')}</div></div>`;
}

function bindSettings() {
  const selectSection = id => {
    settingsSection = id;
    document.querySelectorAll('[data-setting-tab]').forEach(button => {
      const selected = button.dataset.settingTab === id;
      button.classList.toggle('active', selected);
      button.setAttribute('aria-selected', String(selected));
      button.tabIndex = selected ? 0 : -1;
    });
    document.querySelectorAll('.settings-content > section').forEach(section => section.hidden = section.id !== 'setting-' + id);
  };
  document.querySelectorAll('[data-setting-tab]').forEach(button => {
    button.onclick = () => selectSection(button.dataset.settingTab);
    button.onkeydown = e => {
      if (!['ArrowDown', 'ArrowUp', 'ArrowLeft', 'ArrowRight', 'Home', 'End'].includes(e.key)) return;
      e.preventDefault();
      const buttons = [...document.querySelectorAll('[data-setting-tab]')];
      const index = buttons.indexOf(button);
      const target = e.key === 'Home' ? 0 : e.key === 'End' ? buttons.length - 1 : (index + (['ArrowDown', 'ArrowRight'].includes(e.key) ? 1 : -1) + buttons.length) % buttons.length;
      selectSection(buttons[target].dataset.settingTab);
      buttons[target].focus();
    };
  });
  $('#profile-form').onsubmit = async e => {
    e.preventDefault();
    try {
      const user = await api('/profile', {
        method: 'PUT',
        body: {
          name: $('[name="profile-name"]').value,
          timezone: $('[name="profile-timezone"]').value
        }
      });
      Object.assign(session(), user);
      toast('Perfil actualizado');
      enter();
    } catch (error) {
      toast(error.message);
    }
  };
  $('#password-change-form').onsubmit = async e => {
    e.preventDefault();
    const currentPassword = $('[name="current-password"]').value;
    const newPassword = $('[name="new-password"]').value;
    const confirmation = $('[name="confirm-password"]').value;
    const error = $('#password-change-error');
    error.textContent = '';
    if (newPassword !== confirmation) {
      error.textContent = 'Las nuevas contraseñas no coinciden';
      return;
    }
    try {
      await api('/auth/password/change', {
        method: 'POST',
        body: {
          current_password: currentPassword,
          new_password: newPassword
        }
      });
      forget();
      toast('Contraseña actualizada. Inicia sesión de nuevo.');
      showAuth();
    } catch (requestError) {
      error.textContent = requestError.message;
    }
  };
}
const resetFromHash = location.hash.match(/^#reset\/([^/?#]+)$/)?.[1];
if (resetFromHash) {
  showAuth();
  showPasswordReset(decodeURIComponent(resetFromHash));
} else {
  try {
    await refresh();
    enter();
  } catch {
    showAuth();
  }
}

$('#editor').addEventListener('close', () => {
  $('#editor-form').querySelector('[type="submit"]').textContent = 'Guardar cambios';
  $('#editor-form').querySelector('[type="submit"]').disabled = false;
});
setInterval(() => pollReminders(toast), 60000);
window.addEventListener('offline', () => toast('Sin conexión. Puedes consultar tu resumen cifrado desde Ajustes o la pantalla sin conexión.'));
window.addEventListener('online', () => {
  if (session()) {
    toast('Conexión recuperada');
    render();
  }
});
