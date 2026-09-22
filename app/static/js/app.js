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
} from './forms.js?v=20260922-admin';
const $ = s => document.querySelector(s);
const modules = [
  ['summary', 'Resumen', '◫'],
  ['workouts', 'Entrenamiento', '↗'],
  ['routine', 'Rutinas', '▤'],
  ['nutrition', 'Nutrición', '◉'],
  ['diet', 'Plan de alimentación', '♧'],
  ['tasks', 'Mis tareas', '☑'],
  ['shopping', 'Lista de la compra', '🛒'],
  ['calendar', 'Calendario', '▦'],
  ['chat', 'Asistente IA', '✦'],
  ['clients', 'Profesionales y clientes', '♙'],
  ['admin', 'Administración', '⚙']
];
const titles = {
  ...Object.fromEntries(modules.map(([id, title]) => [id, title])),
  'progress': 'Evolución',
  'limitations': 'Lesiones y limitaciones',
  'foods': 'Mis alimentos',
  'nutrition/goals': 'Objetivos diarios',
  'food-preferences': 'Preferencias e intolerancias'
};
let registerMode = false,
  current = 'summary',
  subtab = null,
  owner = null,
  records = [],
  renderCounter = 0;
let calendarMonth = new Date(),
  calendarMode = 'month',
  calendarDay = null,
  toastTimer;
let adminOffset = 0;
const availableModules = () => modules.filter(([id]) => id !== 'admin' || session()?.is_admin);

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
const source = s => ({
  ai: 'Personal · IA',
  professional: 'Profesional',
  manual: 'Personal'
} [s] || 'Personal');

function showAuth() {
  forget();
  $('#shell').hidden = true;
  $('#auth-screen').hidden = false;
}

function enter() {
  const u = session();
  $('#auth-screen').hidden = true;
  $('#shell').hidden = false;
  $('#profile-name').textContent = u.name;
  $('#profile-role').textContent = u.is_admin ? 'Administración' : u.professional ? 'Perfil profesional' : 'Mi espacio personal';
  $('#navigation').innerHTML = availableModules().map(([id, title, icon]) => `<a href="#${id}" data-nav="${id}" class="${id==='chat'?'nav-group':''}"><span class="nav-icon" aria-hidden="true">${icon}</span>${title}</a>`).join('');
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
  loadNotifications();
}

function toggleAuth() {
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
      professional: $('#auth-professional').checked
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
$('#logout').onclick = async () => {
  try {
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
  const open = $('#sidebar').classList.contains('open');
  $('#sidebar').inert = mobileQuery.matches && !open;
  $('#menu-toggle').setAttribute('aria-expanded', String(open));
}
mobileQuery.addEventListener('change', syncMenu);
syncMenu();
$('#menu-toggle').onclick = () => {
  $('#sidebar').classList.toggle('open');
  syncMenu();
};
$('#menu-close').onclick = () => {
  $('#sidebar').classList.remove('open');
  syncMenu();
  $('#menu-toggle').focus();
};
let theme = localStorage.getItem('fitlife-theme') || (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
document.documentElement.dataset.bsTheme = theme;
$('#theme-toggle').onclick = () => {
  theme = theme === 'dark' ? 'light' : 'dark';
  document.documentElement.dataset.bsTheme = theme;
  localStorage.setItem('fitlife-theme', theme);
};
async function route() {
  if (!session()) return;
  const hash = location.hash.slice(1).split('?')[0] || 'summary';
  if (hash.startsWith('invite/')) {
    await acceptInvitation(hash.slice(7));
    return;
  }
  current = availableModules().some(([id]) => id === hash) || hash === 'settings' ? hash : 'summary';
  subtab = null;
  owner = null;
  $('#sidebar').classList.remove('open');
  syncMenu();
  document.querySelectorAll('[data-nav]').forEach(a => a.classList.toggle('active', a.dataset.nav === current));
  $('#breadcrumb').textContent = current === 'settings' ? 'Ajustes' : titles[current];
  await render();
}
window.addEventListener('hashchange', route);
async function render() {
  const generation = ++renderCounter;
  $('#main').innerHTML = '<div class="loading-state" role="status">Cargando tu espacio…</div>';
  try {
    let html;
    if (current === 'summary') html = await dashboard();
    else if (current === 'calendar') html = await calendarPage();
    else if (current === 'chat') html = await chatPage();
    else if (current === 'clients') html = await clientsPage();
    else if (current === 'shopping') html = await shoppingPage();
    else if (current === 'admin') html = await adminPage();
    else if (current === 'settings') html = await settingsPage();
    else html = await resourcePage();
    if (generation !== renderCounter) return;
    $('#main').innerHTML = html;
    bindPage();
  } catch (error) {
    if (generation === renderCounter) {
      $('#main').innerHTML = heading('No hemos podido cargar esta vista', error.message, '<button class="btn btn-light" id="retry">Reintentar</button>');
      $('#retry').onclick = render;
    }
  }
}
const leafArt = `<svg viewBox="0 0 260 180" aria-hidden="true"><circle cx="157" cy="88" r="64" fill="#dbe6cf"/><circle cx="157" cy="88" r="80" fill="none" stroke="#cbd8bd" stroke-dasharray="3 6"/><path d="M133 149C139 104 158 75 188 36M144 118C98 117 80 89 86 62C122 58 148 81 144 118M162 88C165 47 196 27 221 32C225 67 202 91 162 88M146 112C179 95 208 102 219 129C194 151 164 142 146 112" fill="#789667"/><path d="M134 151C145 101 161 72 190 36M143 116L92 70M165 86L213 40M147 113L208 128" fill="none" stroke="#e7eedf" stroke-width="2"/><circle cx="72" cy="133" r="13" fill="#f4f5e9"/><path d="M66 133h12m-6-6v12" stroke="#95ad7f" stroke-width="2"/></svg>`;

function metric(label, value, unit, foot, icon, color = '') {
  return `<section class="metric"><div class="metric-head">${label}<span class="metric-icon ${color}">${icon}</span></div><div class="metric-value"><strong>${value}</strong><span>${unit}</span></div><div class="metric-foot">${foot}</div></section>`;
}

function taskRows(items) {
  return items.slice(0, 5).map(t => `<div class="mini-row"><input type="checkbox" class="task-check" data-task="${t.id}" aria-label="Completar ${esc(t.title)}" ${t.status==='done'?'checked':''}><div class="row-body"><strong>${esc(t.title)}</strong><small>${t.due_date?dateLabel(t.due_date):'Sin fecha límite'}</small></div><span class="tag ${t.priority==='high'?'orange':''}">${{high:'Alta',medium:'Media',low:'Baja'}[t.priority]}</span></div>`).join('');
}

function eventRows(items) {
  return items.slice(0, 5).map((e, i) => `<div class="mini-row"><span class="time-marker">${hour(e.start_at)}</span><div class="event-line ${i%2?'purple':''}"><strong>${esc(e.title)}</strong><small>${esc(e.location || (e.end_at?`${hour(e.start_at)} – ${hour(e.end_at)}`:'Todo el día'))}</small></div></div>`).join('');
}
async function dashboard() {
  const data = await api('/summary/today');
  records = data.tasks;
  const n = data.nutrition,
    goal = n.goals,
    percent = goal?.calories ? Math.min(100, n.totals.calories / goal.calories * 100) : 0;
  const bars = [
    ['Proteínas', 'protein', '#a9c18d'],
    ['Carbohidratos', 'carbs', '#d7b887'],
    ['Grasas', 'fat', '#b7a6cc']
  ].map(([label, key, color]) => `<div class="macro-row"><div class="macro-row-head"><span>${label}</span><span>${number(n.totals[key])} / ${goal?number(goal[key]):'—'} g</span></div><div class="thin-track"><span style="width:${goal?.[key]?Math.min(100,n.totals[key]/goal[key]*100):0}%;background:${color}"></span></div></div>`).join('');
  const nutrition = `<div class="macro-layout"><div class="calorie-ring"><svg viewBox="0 0 140 140" aria-label="${Math.round(percent)}% del objetivo calórico"><circle cx="70" cy="70" r="58" fill="none" stroke="var(--line)" stroke-width="9"/><circle cx="70" cy="70" r="58" fill="none" stroke="#a3bd83" stroke-width="9" stroke-linecap="round" stroke-dasharray="${percent*3.644} 365"/></svg><div class="ring-label"><strong>${number(n.totals.calories)}</strong><small>de ${goal?number(goal.calories):'—'} kcal</small></div></div><div class="macro-bars">${bars}</div></div><div class="meal-list">${n.meals.length?n.meals.slice(0,3).map(m=>`<div class="mini-row"><span class="row-badge">◉</span><div class="row-body"><strong>${esc(m.title)}</strong><small>${m.items.length} alimentos · ${hour(m.occurred_at)}</small></div><span class="row-meta">${number(m.totals.calories)} kcal</span></div>`).join(''):empty('Todavía no has registrado comidas.','#nutrition','Registrar mi primera comida')}</div>`;
  const pendingShopping = data.shopping?.pending || [];
  const shopping = pendingShopping.length ? pendingShopping.slice(0, 4).map(item => `<div class="mini-row"><span class="row-badge">🛒</span><div class="row-body"><strong>${esc(item.title)}</strong><small>${number(item.quantity)} ${esc(item.unit)} · ${esc(item.category)}</small></div></div>`).join('') : empty('Tu lista está vacía.','#shopping','Crear lista');
  return heading(`Hola, ${session().name.split(' ')[0]} ☀`, 'Cada pequeño paso cuenta. Así va tu día.', `<span class="date-pill">▦ &nbsp; ${new Intl.DateTimeFormat('es-ES',{weekday:'long',day:'numeric',month:'long',timeZone:session().timezone}).format(new Date())}</span>`) + `<section class="hero-banner"><div><span class="eyebrow">HOY ES UN BUEN DÍA PARA CUIDARTE</span><h2>Encuentra tu equilibrio,<br>construye tu mejor versión.</h2><p>Escucha a tu cuerpo, alimenta tus hábitos y haz espacio para lo que te hace bien.</p></div><div class="hero-art">${leafArt}</div><span class="hero-chip">✧ A tu ritmo, siempre</span></section><div class="metric-grid">${metric('Energía de hoy',number(n.totals.calories),'kcal',goal?`Objetivo: ${number(goal.calories)} kcal`:'Define tu objetivo diario','♧','orange')}${metric('Entrenamiento',number(data.workouts.reduce((s,w)=>s+w.duration_minutes,0)),'minutos',`${data.workouts.length} sesiones registradas`,'↗')}${metric('Tareas pendientes',number(data.tasks.length),'tareas','Un paso cada vez','☑','purple')}${metric('Lista de la compra',number(pendingShopping.length),'artículos','Pendientes por comprar','🛒','blue')}</div><div class="dashboard-grid"><div class="stack">${panel('Tu nutrición de hoy',nutrition,'#nutrition')}${panel('Movimiento que suma',data.workouts.length?data.workouts.map(w=>`<div class="mini-row"><span class="row-badge">↗</span><div class="row-body"><strong>${esc(w.title)}</strong><small>${w.duration_minutes} min · ${w.exercises.length} ejercicios</small></div><span class="tag">Completado</span></div>`).join(''):empty('Tu próxima sesión empieza con un pequeño paso.','#workouts','Registrar entrenamiento'),'#workouts')}</div><div class="stack">${panel('Lista de la compra',shopping,'#shopping')}${panel('Lo que tienes por hacer',data.tasks.length?taskRows(data.tasks):empty('Todo al día. Haz espacio para ti.'),'#tasks')}${panel('Tu agenda de hoy',data.events.length?eventRows(data.events):empty('Un día con espacio para lo que importa.'),'#calendar')}<section class="assistant-card"><h3>✦ Un momento para ti</h3><p>${data.recommendation?esc(data.recommendation):'Tu asistente puede ayudarte a organizar el día, crear una rutina o encontrar ideas para tus comidas.'}</p><a href="#chat">Hablar con mi asistente ↗</a><button id="recommend-today" class="text-button d-block mt-3">✦ Recomendaciones para hoy</button></section></div></div>`;
}

async function shoppingPage() {
  const [list, history] = await Promise.all([api('/shopping'), api('/shopping/history')]);
  records = list.items.filter(item => item.status === 'pending');
  const pending = records.length ? `<div class="record-grid mt-3">${records.map(item => recordCard('shopping', item)).join('')}</div>` : panel('Tu lista', empty('No tienes nada pendiente. Añade lo que necesites comprar.'));
  const past = history.items.length ? `<div class="record-grid mt-3">${history.items.map(item => `<article class="record-card"><div class="record-top"><span class="eyebrow">Comprado</span><small>${dateLabel(item.purchased_at)}</small></div><h3>${esc(item.title)}</h3><p>${number(item.quantity)} ${esc(item.unit)} <span class="tag">${esc(item.category)}</span></p></article>`).join('')}</div>` : empty('Todavía no hay compras registradas.');
  return heading('Lista de la compra', 'Prepara lo que necesitas y conserva el historial de tus compras.', '<button class="btn btn-primary" id="new-record">＋ Añadir artículo</button>') + panel('Pendiente de comprar', pending) + panel('Historial de compras', past);
}

function tabsFor() {
  return {
    workouts: [
      ['workouts', 'Sesiones'],
      ['progress', 'Evolución'],
      ['limitations', 'Limitaciones']
    ],
    nutrition: [
      ['nutrition', 'Mis comidas'],
      ['nutrition/goals', 'Objetivos'],
      ['foods', 'Mis alimentos'],
      ['food-preferences', 'Preferencias']
    ],
    routine: [
      ['routine', 'Mis rutinas']
    ],
    diet: [
      ['diet', 'Plan semanal']
    ],
    tasks: [
      ['tasks', 'Todas mis tareas']
    ]
  } [current];
}

function activeKind() {
  return subtab || tabsFor()?.[0]?.[0] || current;
}

function clientWritable(kind) {
  return !owner || ['routine', 'diet', 'nutrition/goals'].includes(kind);
}
async function resourcePage() {
  const kind = activeKind();
  const suffix = owner ? '?owner_id=' + owner : '';
  const [data, links] = await Promise.all([api('/' + kind + suffix), api('/links')]);
  records = data.items;
  const scopes = ['workouts', 'routine'].includes(current) ? 'training' : 'nutrition';
  const clients = links.items.filter(l => l.status === 'active' && l.professional_id === session().id && l.scopes.includes(scopes));
  let html = heading(titles[current], {
    workouts: 'Cada sesión es una inversión en ti.',
    routine: 'Una dirección clara para tu entrenamiento.',
    nutrition: 'Alimenta tus objetivos, disfruta del proceso.',
    diet: 'Una semana para comer bien y sentirte mejor.',
    tasks: 'Libera tu mente. Dale a cada cosa su momento.'
  } [current], `${['routine','diet'].includes(current)&&!owner?'<button class="btn btn-light" id="generate-plan">✦ Crear con IA</button>':''}${['routine','diet'].includes(current)?'<button class="btn btn-light" id="import-excel">Importar Excel</button>':''}${clientWritable(kind)?'<button class="btn btn-primary" id="new-record">＋ Añadir</button>':''}`);
  if (session().professional && clients.length && current !== 'tasks') html += `<div class="owner-bar"><span>Estás viendo</span><select class="form-select" id="owner-select"><option value="">Mi espacio personal</option>${clients.map(l=>`<option value="${l.client_id}" ${owner===l.client_id?'selected':''}>${esc(l.name)}</option>`).join('')}</select><small>Solo se muestran los datos autorizados.</small></div>`;
  html += `<div class="tabs">${tabsFor().map(([id,label])=>`<button data-tab="${id}" class="${id===kind?'active':''}">${label}</button>`).join('')}</div>`;
  if (kind === 'progress') {
    const stats = await api('/progress/stats' + suffix);
    html += `<div class="metric-grid">${metric('Últimos 28 días',stats.sessions,'sesiones','Constancia que suma','↗')}${metric('Tiempo activo',number(stats.minutes),'minutos','Tiempo para cuidarte','◷')}${metric('Volumen',number(stats.volume_kg),'kg','Series × repeticiones × carga','◇')}${metric('Adherencia',stats.adherence_percent===null?'—':stats.adherence_percent+'%','','Sesiones de tus planes activos','☑')}</div>`;
    if (stats.measurements.length > 1) {
      const weights = stats.measurements.map(x => x.weight_kg);
      const min = Math.min(...weights) - 1,
        max = Math.max(...weights) + 1;
      const points = weights.map((v, i) => `${20+i/(weights.length-1)*760},${120-(v-min)/(max-min)*100}`).join(' ');
      html += panel('Tu evolución de peso', `<svg class="sparkline" viewBox="0 0 800 145" role="img" aria-label="Evolución de ${weights[0]} a ${weights.at(-1)} kilogramos"><line x1="20" x2="780" y1="120" y2="120" stroke="var(--line)"/><polyline points="${points}" fill="none" stroke="#a0b985" stroke-width="3"/></svg><p class="muted">${number(weights[0])} kg → ${number(weights.at(-1))} kg</p>`);
    }
  }
  html += records.length ? `<div class="record-grid mt-3">${records.map(r=>recordCard(kind,r)).join('')}</div>` : panel(titles[kind], empty('Aquí empieza tu próximo hábito. Añade tu primer registro.'));
  html += `<div class="heading-actions mt-4"><button class="btn btn-light btn-sm" id="load-more">Cargar más registros</button></div>`;
  return html;
}

function recordCard(kind, r) {
  let details = '';
  if (kind === 'workouts') details = `<p class="muted">${r.duration_minutes} min · Esfuerzo ${r.effort ?? '—'}/10 · ${number(r.volume_kg)} kg de volumen</p><ul class="detail-list">${r.exercises.map(e=>`<li>${esc(e.name)} · ${e.sets} × ${e.reps} · ${number(e.weight_kg)} kg</li>`).join('')}</ul>`;
  if (kind === 'nutrition') details = `<p>${number(r.totals.calories)} kcal <span class="tag">${r.estimated?'Estimación editable':'Registro manual'}</span></p><p class="muted">P ${number(r.totals.protein)} g · C ${number(r.totals.carbs)} g · G ${number(r.totals.fat)} g</p><ul class="detail-list">${r.items.map(i=>`<li>${esc(i.name)} · ${number(i.grams)} g</li>`).join('')}</ul>`;
  if (['foods', 'nutrition/goals'].includes(kind)) details = `<p>${number(r.calories)} kcal ${kind==='foods'?'/ 100 g':'al día'}</p><p class="muted">Proteínas ${number(r.protein)} g · Carbohidratos ${number(r.carbs)} g · Grasas ${number(r.fat)} g</p>`;
  if (kind === 'tasks') details = `<p><span class="tag ${r.priority==='high'?'orange':''}">Prioridad ${{high:'alta',medium:'media',low:'baja'}[r.priority]}</span> <span class="tag purple">${{pending:'Pendiente',in_progress:'En curso',done:'Completada'}[r.status]}</span></p>`;
  if (kind === 'shopping') details = `<p>${number(r.quantity)} ${esc(r.unit)} <span class="tag">${esc(r.category)}</span></p>`;
  if (kind === 'progress') details = `<p>${number(r.weight_kg)} kg${r.waist_cm?' · Cintura '+number(r.waist_cm)+' cm':''}${r.body_fat_percent?' · Grasa '+number(r.body_fat_percent)+'%':''}</p>`;
  if (['routine', 'diet'].includes(kind)) details = `<p><span class="tag">${source(r.source)}</span> <span class="tag ${r.active?'':'orange'}">${r.active?'Activo':'Borrador'}</span> <span class="muted">v${r.version}</span></p>` + r.days.map(d => `<details class="mt-2"><summary>${['','Lunes','Martes','Miércoles','Jueves','Viernes','Sábado','Domingo'][d.day]} · ${kind==='routine'?d.exercises.length+' ejercicios':d.meals.length+' comidas'}</summary><ul class="detail-list">${(kind==='routine'?d.exercises.map(e=>`${e.name} · ${e.sets} × ${e.reps}`):d.meals.map(m=>`${m.title}: ${m.items.map(i=>i.name+' ('+i.grams+' g)').join(', ')}`)).map(t=>`<li>${esc(t)}</li>`).join('')}</ul>${kind==='diet'?`<small>${number(r.daily_totals.find(t=>t.day===d.day)?.calories)} kcal en este día</small>`:''}</details>`).join('');
  if (kind === 'limitations') details = `<span class="tag">${r.active?'Activa':'Archivada'}</span>`;
  if (kind === 'food-preferences') details = `<span class="tag">${{allergy:'Alergia',intolerance:'Intolerancia',preference:'Preferencia',avoid:'Evitar'}[r.kind]}</span>`;
  return `<article class="record-card"><div class="record-top"><span class="eyebrow">${esc(titles[kind])}</span><small>${dateLabel(r.occurred_at || r.date || r.due_date || r.week_start || r.created_at)}</small></div><h3>${esc(r.title || r.name || (kind==='progress'?'Registro corporal':'Objetivo nutricional'))}</h3>${details}${r.notes?`<p class="muted mt-3">${esc(r.notes)}</p>`:''}${clientWritable(kind)?`<div class="record-actions">${kind==='tasks'&&r.status!=='done'?`<button class="btn btn-light btn-sm" data-complete="${r.id}">✓ Completar</button>`:''}${kind==='shopping'?`<button class="btn btn-primary btn-sm" data-purchase="${r.id}">✓ Comprado</button>`:''}<button class="btn btn-light btn-sm" data-edit="${r.id}">Editar</button><button class="text-button" data-delete="${r.id}" aria-label="Eliminar ${esc(r.title || r.name || 'registro')}">Eliminar</button></div>`:''}</article>`;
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
        await api('/' + kind + (record.id ? '/' + record.id : owner ? '?owner_id=' + owner : ''), {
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
      headers: {'If-Match': String(item.version)}
    });
    toast('Compra guardada en tu historial');
    render();
  } catch (error) {
    toast(error.message);
  }
}

function bindPage() {
  if ($('#recommend-today')) $('#recommend-today').onclick = async e => {
    e.target.disabled = true;
    try {
      await api('/summary/recommendation', {
        method: 'POST',
        headers: {
          'Idempotency-Key': crypto.randomUUID()
        }
      });
      render();
    } catch (error) {
      toast(error.message);
      e.target.disabled = false;
    }
  };
  document.querySelectorAll('[data-tab]').forEach(b => b.onclick = () => {
    subtab = b.dataset.tab;
    render();
  });
  if ($('#new-record')) $('#new-record').onclick = () => openEditor(activeKind());
  if ($('#owner-select')) $('#owner-select').onchange = e => {
    owner = e.target.value || null;
    render();
  };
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
  document.querySelectorAll('[data-purchase]').forEach(b => b.onclick = () => purchaseShopping(b.dataset.purchase));
  if ($('#load-more')) $('#load-more').onclick = loadMore;
  if ($('#generate-plan')) $('#generate-plan').onclick = () => {
    sessionStorage.setItem('fitlife-chat-draft', current === 'routine' ? 'Quiero crear y guardar una rutina semanal. Pregúntame lo necesario para adaptarla a mi nivel y mis limitaciones.' : 'Quiero crear y guardar una dieta semanal. Pregúntame lo necesario sobre mis objetivos e intolerancias.');
    location.hash = 'chat';
  };
  if ($('#import-excel')) $('#import-excel').onclick = () => importExcel(current === 'diet' ? 'diet' : 'routine');
  if (current === 'admin') bindAdmin();
  if (current === 'calendar') bindCalendar();
  if (current === 'chat') bindChat();
  if (current === 'clients') bindClients();
  if (current === 'settings') bindSettings();
}
async function loadMore() {
  const btn = $('#load-more');
  btn.disabled = true;
  try {
    const data = await api('/' + activeKind() + '?offset=' + records.length + (owner ? '&owner_id=' + owner : ''));
    if (!data.items.length) {
      toast('Ya estás al día. No hay más registros.');
      return;
    }
    records.push(...data.items);
    const grid = $('.record-grid');
    grid.insertAdjacentHTML('beforeend', data.items.map(r => recordCard(activeKind(), r)).join(''));
    bindPage();
  } catch (error) {
    toast(error.message);
  } finally {
    btn.disabled = false;
  }
}
async function importExcel(kind = 'routine') {
  const dialog = $('#editor');
  const isDiet = kind === 'diet';
  $('#editor-title').textContent = isDiet ? 'Importar un plan de alimentación' : 'Importar una rutina';
  $('#editor-error').textContent = '';
  $('#editor-fields').innerHTML = '<p class="muted mt-3">Usa la plantilla de FitLife. Revisaremos cada fila antes de guardar.</p><button type="button" class="btn btn-light btn-sm" id="download-template">↓ Descargar plantilla</button>' + field(isDiet ? 'Nombre del plan' : 'Nombre de la rutina', 'import-title', isDiet ? 'Mi plan semanal' : 'Mi rutina') + field('Inicio de la semana', 'import-week', dateToday(), 'date') + '<label class="form-label" for="excel-file">Archivo Excel (.xlsx, hasta 2 MB)</label><input class="form-control" type="file" accept=".xlsx" id="excel-file" required><button type="button" class="btn btn-light mt-3" id="preview-excel">Revisar archivo</button><div id="excel-preview" class="mt-3"></div>';
  let valid = false;
  $('#editor-form').querySelector('[type="submit"]').disabled = true;
  dialog.showModal();
  $('#download-template').onclick = async () => {
    try {
      const blob = await api('/imports/' + kind + '/template', {
        blob: true
      });
      const a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = (isDiet ? 'dieta' : 'rutina') + '-fitlife.xlsx';
      a.click();
      setTimeout(() => URL.revokeObjectURL(a.href), 1000);
    } catch (e) {
      $('#editor-error').textContent = e.message;
    }
  };
  $('#excel-file').onchange = () => {
    valid = false;
    $('#editor-form').querySelector('[type="submit"]').disabled = true;
  };
  $('#preview-excel').onclick = async () => {
    try {
      const file = $('#excel-file').files[0];
      if (!file) throw new Error('Selecciona un archivo');
      const body = new FormData();
      body.append('file', file);
      const result = await api('/imports/' + kind + '/preview', {
        method: 'POST',
        body
      });
      valid = result.valid;
      $('#excel-preview').innerHTML = result.valid ? `<p class="tag">✓ ${result.rows} filas válidas</p><ul class="detail-list">${result.days.map(d=>`<li>Día ${d.day}: ${isDiet?d.meals.map(m=>esc(m.title)+' ('+m.items.length+' alimentos)').join(', '):d.exercises.map(e=>esc(e.name)).join(', ')}</li>`).join('')}</ul>` : `<p class="error-text">${result.errors.map(e=>'Fila '+e.row+': '+esc(e.message)).join('<br>')}</p>`;
      $('#editor-form').querySelector('[type="submit"]').disabled = !valid;
    } catch (e) {
      $('#editor-error').textContent = e.message;
    }
  };
  $('#editor-form').onsubmit = async e => {
    e.preventDefault();
    if (!valid) return;
    const body = new FormData();
    body.append('file', $('#excel-file').files[0]);
    body.append('title', $('[name="import-title"]').value);
    body.append('week_start', $('[name="import-week"]').value);
    if (owner) body.append('owner_id', owner);
    e.submitter.disabled = true;
    try {
      await api('/imports/' + kind + '/confirm', {
        method: 'POST',
        body
      });
      dialog.close();
      toast(isDiet ? 'Plan de alimentación importado' : 'Rutina importada');
      render();
    } catch (error) {
      $('#editor-error').textContent = error.message;
    } finally {
      e.submitter.disabled = false;
    }
  };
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
  let html = heading('Tu tiempo, en equilibrio', 'Haz espacio para tus objetivos y para ti.', '<button id="sync-calendar" class="btn btn-light">↻ Sincronizar</button><button id="new-event" class="btn btn-primary">＋ Crear evento</button>') + `<div class="calendar-toolbar"><div class="heading-actions"><button class="btn btn-light btn-sm" id="prev-month" aria-label="Mes anterior">←</button><h2 class="m-0">${new Intl.DateTimeFormat('es-ES',{month:'long',year:'numeric'}).format(first)}</h2><button class="btn btn-light btn-sm" id="next-month" aria-label="Mes siguiente">→</button></div><div class="heading-actions"><button id="calendar-today" class="btn btn-light btn-sm">Hoy</button><button id="calendar-view" class="btn btn-light btn-sm">${calendarMode==='month'?'Ver día':'Ver mes'}</button></div></div>`;
  if (calendarMode === 'agenda') return html + field('Día de la agenda', 'calendar-day', calendarDay, 'date') + panel('Tu agenda', data.items.length ? data.items.map(e => `<div class="mini-row"><span class="time-marker">${dateLabel(e.start_at || e.start_date)}</span><div class="row-body"><strong>${esc(e.title)}</strong><small>${hour(e.start_at)} · ${esc(e.location || 'Sin ubicación')}</small></div><button class="btn btn-light btn-sm" data-event="${e.id}">Ver</button></div>`).join('') : empty('No tienes eventos este día.'));
  const start = new Date(first);
  start.setDate(start.getDate() - ((start.getDay() + 6) % 7));
  html += '<div class="calendar-grid">' + ['LUN', 'MAR', 'MIÉ', 'JUE', 'VIE', 'SÁB', 'DOM'].map(d => `<div class="calendar-weekday">${d}</div>`).join('');
  for (let i = 0; i < 42; i++) {
    const d = new Date(start);
    d.setDate(start.getDate() + i);
    const day = iso(d);
    const events = records.filter(e => e.start_date ? (e.start_date <= day && e.end_date > day) : localDateTime(e.start_at).slice(0, 10) === day);
    html += `<div class="calendar-cell ${d.getMonth()!==m?'other':''} ${day===dateToday()?'today':''}"><strong>${d.getDate()}</strong>${events.map(e=>`<button class="calendar-event" data-event="${e.id}" title="${esc(e.title)}">${e.start_at?hour(e.start_at)+' ':''}${esc(e.title)}</button>`).join('')}</div>`;
  }
  return html + '</div><p class="field-help mt-3">Las ediciones de eventos recurrentes se aplican a toda la serie. Las excepciones de Google se muestran por separado.</p>';
}

function bindCalendar() {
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
  $('#sync-calendar').onclick = async e => {
    e.target.disabled = true;
    try {
      await api('/google/sync', {
        method: 'POST'
      });
      toast('Calendarios sincronizados');
      render();
    } catch (error) {
      toast(error.message);
      e.target.disabled = false;
    }
  };
  document.querySelectorAll('[data-event]').forEach(b => b.onclick = async () => {
    try {
      const event = await api('/calendar/' + b.dataset.event);
      if (event.owner_id !== session().id) {
        toast('Cita compartida: solo su creador puede editarla');
        return;
      }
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
async function chatPage() {
  const [status, history] = await Promise.all([api('/chat/status'), api('/chat')]);
  return heading('Un poco de ayuda, cuando la necesitas', 'Tu asistente para entrenar, alimentarte y organizarte mejor.') + `<div class="chat-layout">${!status.configured?'<div class="info-box">La IA aún no está conectada. Configura las credenciales de OpenAI en el servidor para empezar a conversar. El resto de FitLife sigue disponible.</div>':''}<div class="chat-messages" id="chat-messages">${history.items.length?history.items.map(m=>`<div class="chat-message ${m.role==='user'?'user':''}"><small>${m.role==='user'?'Tú':'✦ Asistente FitLife'}</small>${esc(m.content)}</div>`).join(''):empty('Hola. ¿Qué te gustaría cuidar hoy? Puedo ayudarte a crear un plan, registrar una comida o preparar tu día.')}</div><form id="chat-form" class="chat-compose"><label class="visually-hidden" for="chat-input">Tu mensaje</label><textarea id="chat-input" class="form-control" placeholder="Por ejemplo: crea una tarea para preparar mis comidas…" maxlength="6000" required ${!status.configured?'disabled':''}></textarea><button class="btn btn-primary" ${!status.configured?'disabled':''}>Enviar ↗</button></form><div class="suggestions"><button class="btn btn-light btn-sm" data-suggestion="¿Qué tengo en mi agenda hoy?">▦ Preparar mi día</button><button class="btn btn-light btn-sm" data-suggestion="Quiero una rutina semanal. Pregúntame lo necesario antes de guardarla.">↗ Crear una rutina</button><button class="btn btn-light btn-sm" data-suggestion="Ayúdame a planificar mis comidas según mis preferencias.">◉ Planificar comidas</button></div><p class="field-help mt-3">Las peticiones explícitas pueden guardar registros. Las estimaciones nutricionales y los planes personales IA son editables.</p></div>`;
}

function bindChat() {
  const draft = sessionStorage.getItem('fitlife-chat-draft');
  if (draft) {
    $('#chat-input').value = draft;
    sessionStorage.removeItem('fitlife-chat-draft');
  }
  document.querySelectorAll('[data-suggestion]').forEach(b => b.onclick = () => {
    $('#chat-input').value = b.dataset.suggestion;
    $('#chat-input').focus();
  });
  $('#chat-form').onsubmit = async e => {
    e.preventDefault();
    const input = $('#chat-input'),
      button = e.submitter,
      message = input.value.trim();
    if (!message) return;
    button.disabled = true;
    input.disabled = true;
    const key = crypto.randomUUID();
    $('#chat-messages').insertAdjacentHTML('beforeend', `<div class="chat-message user"><small>Tú</small>${esc(message)}</div><div class="chat-message" id="chat-wait"><small>✦ Asistente FitLife</small>Estoy revisando tu petición…</div>`);
    $('#chat-wait').scrollIntoView({
      block: 'nearest'
    });
    try {
      const result = await api('/chat', {
        method: 'POST',
        headers: {
          'Idempotency-Key': key
        },
        body: {
          message
        }
      });
      $('#chat-wait').innerHTML = '<small>✦ Asistente FitLife</small>' + esc(result.reply) + (result.actions.length ? `<div class="mt-3">${result.actions.map(a=>`<a class="tag" href="#${a.type==='nutrition'?'nutrition':a.type}">✓ ${esc(a.title)}</a>`).join(' ')}</div>` : '');
      input.value = '';
    } catch (error) {
      $('#chat-wait').textContent = error.message;
    } finally {
      button.disabled = false;
      input.disabled = false;
      input.focus();
    }
  };
  $('#chat-messages').scrollTop = $('#chat-messages').scrollHeight;
}
async function clientsPage() {
  const links = await api('/links');
  records = links.items;
  return heading('Acompañados, llegamos más lejos', 'Tú decides con quién compartir tu progreso.', session().professional ? '<button class="btn btn-primary" id="invite-client">＋ Invitar cliente</button>' : '') + `<div class="info-box">Los vínculos permiten compartir entrenamiento y nutrición. Tus tareas, conversaciones y agenda personal siguen siendo privadas; las citas se comparten individualmente.</div>` + (links.items.length ? `<div class="record-grid">${links.items.map(l=>`<article class="record-card"><span class="eyebrow">${l.professional_id===session().id?'CLIENTE':'PROFESIONAL'}</span><h3>${esc(l.name)}</h3><p><span class="tag">${{active:'Vínculo activo',pending:'Invitación pendiente',revoked:'Acceso revocado'}[l.status]}</span></p><p class="muted">${l.scopes.map(s=>s==='training'?'Entrenamiento':'Nutrición').join(' · ')}</p>${l.status!=='revoked'?`<button class="btn btn-light btn-sm" data-revoke="${l.id}">Revocar acceso</button>`:''}</article>`).join('')}</div>` : panel('Tu red de apoyo', empty(session().professional ? 'Invita a tu primer cliente para empezar a trabajar juntos.' : 'Acepta el enlace de invitación de tu profesional para conectar.')));
}

function bindClients() {
  if ($('#invite-client')) $('#invite-client').onclick = () => {
    const dialog = $('#editor');
    $('#editor-title').textContent = 'Invitar a un cliente';
    $('#editor-error').textContent = '';
    $('#editor-fields').innerHTML = '<p class="muted mt-3">El cliente elegirá qué permisos acepta. El enlace caduca en 7 días.</p>' + field('Entrenamiento', 'training', true, 'checkbox') + field('Nutrición', 'nutrition', true, 'checkbox') + '<div id="invitation-result"></div>';
    dialog.showModal();
    $('#editor-form').onsubmit = async e => {
      e.preventDefault();
      const scopes = ['training', 'nutrition'].filter(s => $(`[name="${s}"]`).checked);
      e.submitter.disabled = true;
      try {
        const result = await api('/invitations', {
          method: 'POST',
          body: {
            scopes
          }
        });
        $('#invitation-result').innerHTML = field('Comparte este enlace', 'invitation-url', result.url, 'text', {
          required: false
        });
        $('[name="invitation-url"]').readOnly = true;
        $('[name="invitation-url"]').select();
        toast('Invitación creada. Copia el enlace y compártelo.');
      } catch (error) {
        $('#editor-error').textContent = error.message;
        e.submitter.disabled = false;
      }
    };
  };
  document.querySelectorAll('[data-revoke]').forEach(b => b.onclick = async () => {
    try {
      await api('/links/' + b.dataset.revoke, {
        method: 'DELETE'
      });
      toast('Acceso revocado');
      render();
    } catch (error) {
      toast(error.message);
    }
  });
}
async function adminPage() {
  if (!session()?.is_admin) throw new Error('Acceso reservado a administración');
  const [overview, directory] = await Promise.all([
    api('/admin/overview'),
    api('/admin/users?offset=' + adminOffset + '&limit=20')
  ]);
  const cards = directory.items.map(user => `<article class="record-card"><div class="record-top"><span class="eyebrow">${user.is_admin?'ADMINISTRACIÓN':user.professional?'PROFESIONAL':'CLIENTE'}</span><small>${dateLabel(user.created_at)}</small></div><h3>${esc(user.name)}</h3><p class="muted">${esc(user.email)}</p><p><span class="tag ${user.active?'':'orange'}">${user.active?'Cuenta activa':'Cuenta desactivada'}</span></p>${user.id===session().id?'<small>Tu cuenta</small>':`<button class="btn btn-light btn-sm" data-admin-user="${esc(user.id)}" data-admin-active="${user.active?'false':'true'}">${user.active?'Desactivar cuenta':'Reactivar cuenta'}</button>`}</article>`).join('');
  return heading('Administración', 'Gestiona cuentas y consulta el estado general del servicio.') + `<div class="metric-grid">${metric('Usuarios', overview.users, 'cuentas', 'Cuentas registradas', '♙')}${metric('Activos', overview.active_users, 'cuentas', 'Con acceso a FitLife', '✓')}${metric('Profesionales', overview.professionals, 'cuentas', 'Perfiles profesionales', '↗')}${metric('Administradores', overview.admins, 'cuentas', 'Acceso a este panel', '⚙')}</div>` + `<div class="info-box mt-4">La administración muestra datos de cuenta. Los registros de salud conservan sus permisos privados.</div>` + panel('Cuentas registradas', cards ? `<div class="record-grid">${cards}</div>` : empty('No hay cuentas en esta página.')) + `<div class="heading-actions mt-4"><button class="btn btn-light btn-sm" id="admin-previous" ${adminOffset===0?'disabled':''}>← Anterior</button><span class="muted">${adminOffset+1}–${Math.min(adminOffset+directory.items.length,overview.users)} de ${overview.users}</span><button class="btn btn-light btn-sm" id="admin-next" ${adminOffset+directory.items.length>=overview.users?'disabled':''}>Siguiente →</button></div>`;
}

function bindAdmin() {
  $('#admin-previous').onclick = () => { adminOffset = Math.max(0, adminOffset - 20); render(); };
  $('#admin-next').onclick = () => { adminOffset += 20; render(); };
  document.querySelectorAll('[data-admin-user]').forEach(button => button.onclick = async () => {
    button.disabled = true;
    try {
      await api('/admin/users/' + button.dataset.adminUser, {
        method: 'PATCH',
        body: {active: button.dataset.adminActive === 'true'}
      });
      toast(button.dataset.adminActive === 'true' ? 'Cuenta reactivada' : 'Cuenta desactivada');
      render();
    } catch (error) {
      toast(error.message);
      button.disabled = false;
    }
  });
}

async function acceptInvitation(token) {
  try {
    const details = await api('/invitations/' + encodeURIComponent(token));
    $('#main').innerHTML = heading('Una invitación para cuidarte', details.professional + ' quiere acompañarte en FitLife.') + panel('Elige qué compartir', `<form id="accept-invite">${details.scopes.map(s=>field(s==='training'?'Entrenamiento y progreso':'Nutrición y preferencias',s,true,'checkbox')).join('')}<button class="btn btn-primary mt-3">Aceptar vínculo</button></form>`);
    $('#accept-invite').onsubmit = async e => {
      e.preventDefault();
      try {
        await api('/invitations/accept', {
          method: 'POST',
          body: {
            token,
            scopes: details.scopes.filter(s => $(`[name="${s}"]`).checked)
          }
        });
        toast('Ya estáis conectados');
        location.hash = 'clients';
      } catch (error) {
        toast(error.message);
      }
    };
  } catch (error) {
    toast(error.message);
    location.hash = 'clients';
  }
}
async function settingsPage() {
  const [google, ai, calendars, conflicts] = await Promise.all([api('/google/status'), api('/chat/status'), api('/google/calendars'), api('/google/conflicts')]);
  const u = session();
  return heading('Tu espacio, a tu manera', 'Perfil, conexiones y preferencias de FitLife.') + `<div class="settings-grid">${panel('Tu perfil',`<form id="profile-form">${field('Nombre','profile-name',u.name)}${field('Zona horaria','profile-timezone',u.timezone)}${field('También soy profesional','profile-professional',u.professional,'checkbox')}<p class="field-help">Usamos tu zona horaria para la agenda y los resúmenes diarios.</p><button class="btn btn-primary mt-3">Guardar perfil</button></form>`)}<div class="stack">${panel('Google Calendar',`<div class="connection-icon">▦</div><p class="muted">Tu agenda conectada, en ambos sentidos.</p><p><span class="tag">${google.connected?'Conectado':google.configured?'Listo para conectar':'Pendiente de configurar'}</span></p>${google.error?`<p class="error-text">${esc(google.error)}</p>`:''}${google.connected?'<div class="heading-actions"><button class="btn btn-light" id="refresh-calendars">Cargar calendarios</button><button class="text-button" id="disconnect-google">Desconectar</button></div>':`<button class="btn btn-primary" id="connect-google" ${!google.configured?'disabled':''}>Conectar con Google ↗</button>`}${calendars.items.map(c=>`<label class="check-line"><input type="checkbox" data-calendar-select="${c.id}" ${c.selected?'checked':''}>${esc(c.name)} <small>${c.writable?'Lectura y escritura':'Solo lectura'}</small></label>`).join('')}`)}${panel('Asistente OpenAI',`<div class="connection-icon">✦</div><p class="muted">Ideas y acciones para tus hábitos diarios.</p><span class="tag">${ai.configured?'Configurado':'Pendiente de configurar en el servidor'}</span><p class="field-help mt-3">Las claves permanecen en el servidor y nunca se envían al navegador.</p>`)}</div></div>` + (conflicts.items.length ? `<section class="mt-4">${panel('Cambios que necesitan tu atención',conflicts.items.map(c=>`<article class="record-card mb-3"><h3>${esc(c.local.title)}</h3><div class="conflict-columns"><div><strong>FitLife</strong><p>${esc(c.local.title)}<br>${esc(c.local.start_at || c.local.start_date || '')}<br>${esc(c.local.notes || '')}${c.local.deleted?'<br>Eliminado':''}</p><button class="btn btn-light btn-sm" data-conflict="${c.id}" data-choice="local">Conservar FitLife</button></div><div><strong>Google</strong><p>${esc(c.remote.summary || '(Eliminado)')}<br>${esc(c.remote.start?.dateTime || c.remote.start?.date || '')}<br>${esc(c.remote.description || '')}</p><button class="btn btn-light btn-sm" data-conflict="${c.id}" data-choice="remote">Conservar Google</button></div></div></article>`).join(''))}</section>` : '');
}

function bindSettings() {
  $('#profile-form').onsubmit = async e => {
    e.preventDefault();
    try {
      const user = await api('/profile', {
        method: 'PUT',
        body: {
          name: $('[name="profile-name"]').value,
          timezone: $('[name="profile-timezone"]').value,
          professional: $('[name="profile-professional"]').checked
        }
      });
      Object.assign(session(), user);
      toast('Perfil actualizado');
      enter();
    } catch (error) {
      toast(error.message);
    }
  };
  if ($('#connect-google')) $('#connect-google').onclick = async () => {
    try {
      const result = await api('/google/connect', {
        method: 'POST'
      });
      location.assign(result.url);
    } catch (error) {
      toast(error.message);
    }
  };
  if ($('#disconnect-google')) $('#disconnect-google').onclick = async () => {
    try {
      await api('/google/connection', {
        method: 'DELETE'
      });
      render();
    } catch (e) {
      toast(e.message);
    }
  };
  if ($('#refresh-calendars')) $('#refresh-calendars').onclick = async e => {
    e.target.disabled = true;
    try {
      await api('/google/calendars/refresh', {
        method: 'POST'
      });
      render();
    } catch (error) {
      toast(error.message);
      e.target.disabled = false;
    }
  };
  document.querySelectorAll('[data-calendar-select]').forEach(c => c.onchange = async () => {
    try {
      await api('/google/calendars/' + c.dataset.calendarSelect, {
        method: 'PUT',
        body: {
          selected: c.checked
        }
      });
    } catch (error) {
      c.checked = !c.checked;
      toast(error.message);
    }
  });
  document.querySelectorAll('[data-conflict]').forEach(b => b.onclick = async () => {
    try {
      await api('/google/conflicts/' + b.dataset.conflict + '/resolve', {
        method: 'POST',
        body: {
          choice: b.dataset.choice
        }
      });
      toast('Conflicto resuelto');
      render();
    } catch (error) {
      toast(error.message);
    }
  });
}
async function loadNotifications() {
  try {
    const {
      items
    } = await api('/notifications');
    $('#notification-dot').hidden = !items.some(n => !n.read);
  } catch {}
}
$('#notification-toggle').onclick = async () => {
  try {
    const {
      items
    } = await api('/notifications');
    $('#editor-title').textContent = 'Tus notificaciones';
    $('#editor-error').textContent = '';
    $('#editor-fields').innerHTML = items.length ? items.map(n => `<div class="mini-row"><span class="row-badge">✦</span><div class="row-body"><strong>${esc(n.content)}</strong><small>${dateLabel(n.created_at)}</small></div></div>`).join('') : empty('No tienes notificaciones pendientes.');
    $('#editor-form').onsubmit = e => {
      e.preventDefault();
      $('#editor').close();
    };
    $('#editor').showModal();
    await Promise.all(items.filter(n => !n.read).map(n => api('/notifications/' + n.id + '/read', {
      method: 'POST'
    })));
    loadNotifications();
  } catch (error) {
    toast(error.message);
  }
};
try {
  await refresh();
  enter();
} catch {
  showAuth();
}

$('#editor').addEventListener('close', () => {
  $('#editor-form').querySelector('[type="submit"]').disabled = false;
});
