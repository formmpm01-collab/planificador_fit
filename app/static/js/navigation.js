import {
  icon
} from './icons.js';
import {
  field,
  dateToday
} from './forms.js';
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
  organizer: ['planning', 'organizer'],
  tasks: ['planning', 'tasks'],
  shopping: ['planning', 'shopping'],
  calendar: ['planning', 'calendar'],
  reminders: ['planning', 'reminders']
};
export {
  modules,
  titles,
  legacyRoutes
};
export function createNavigation(state) {
  const planArea = () => ['nutrition', 'diet', 'nutrition/goals', 'foods', 'food-preferences'].includes(state
    .subtab) ? 'nutrition' : state.subtab === 'calendar' ? 'calendar' : 'training';

  function planNavigation() {
    if (state.current !== 'plan') return '';
    const areas = [
      ['training', 'progress', 'Entrenamiento'],
      ['nutrition', 'nutrition', 'Nutrición']
    ];
    return `<div class="plan-navigation" role="navigation" aria-label="Áreas del plan"><div class="plan-area-links">${areas.map(([area, route, label]) => `<a href="#${route}" class="${planArea() === area ? 'active' : ''}" ${planArea() === area ? 'aria-current="page"' : ''}>${label}</a>`).join('')}</div><div class="mobile-plan-picker"><label class="visually-hidden" for="plan-area">Sección del plan</label><select id="plan-area" class="form-select">${areas.map(([area, route, label]) => `<option value="${route}" ${planArea() === area ? 'selected' : ''}>${label}</option>`).join('')}</select></div></div>`;
  }

  function workspaceTabs(kind) {
    const tools = state.current === 'planning' ? `<details class="organization-tools" ${['tasks','calendar','reminders'].includes(kind)?'open':''}><summary>Gestionar por tipo</summary><div class="tabs">${[['tasks','Tareas · lista y tablero'],['calendar','Calendario'],['reminders','Recordatorios']].map(([id,label])=>`<button data-tab="${id}" aria-pressed="${id===kind}" class="${id===kind?'active':''}">${label}</button>`).join('')}</div></details>` : '';
    return planNavigation() + (state.current === 'plan' && kind === 'calendar' ? '' :
      `<div class="tabs workspace-tabs">${tabsFor().map(([id,label]) => `<button data-tab="${id}" class="${id === kind ? 'active' : ''}" aria-pressed="${id === kind}">${label}</button>`).join('')}</div>`
      ) + tools;
  }

  function planTools(kind) {
    if (state.current !== 'plan') return '';
    const advanced = planArea() === 'nutrition' ? [
      ['foods', 'Mis alimentos'],
      ['food-preferences', 'Preferencias']
    ] : planArea() === 'training' ? [
      ['limitations', 'Limitaciones']
    ] : [];
    return `<details class="advanced-tools" ${advanced.some(([id]) => id === kind) ? 'open' : ''}><summary>Más opciones</summary><div class="heading-actions"><button id="copy-week" class="btn btn-light btn-sm">Copiar semana</button>${['workouts'].includes(kind) ? '<button class="btn btn-light btn-sm" id="use-favorite">☆ Favoritos</button>' : ''}</div>${advanced.length ? `<div class="tabs">${advanced.map(([id,label]) => `<button data-tab="${id}" class="${id === kind ? 'active' : ''}">${label}</button>`).join('')}</div>` : ''}</details>`;
  }

  function tabsFor() {
    if (state.current === 'plan') return planArea() === 'nutrition' ? [
      ['nutrition', 'Registro'],
      ['diet', 'Plan semanal'],
      ['nutrition/goals', 'Objetivos']
    ] : [
      ['progress', 'Evolución'],
      ['routine', 'Rutinas'],
      ['workouts', 'Historial']
    ];
    return {
      planning: [
        ['organizer', 'Mi día'],
        ['shopping', 'Compra']
      ]
    } [state.current];
  }

  function activeKind() {
    return state.subtab || tabsFor()?.[0]?.[0] || state.current;
  }

  function initialFilters() {
    return activeKind() === 'nutrition' ? {
      start: dateToday(),
      end: dateToday()
    } : {};
  }

  function filterParams(offset = 0) {
    return new URLSearchParams({
      ...Object.fromEntries(Object.entries(state.filters).filter(([, v]) => v)),
      offset,
      limit: 50
    });
  }

  function filterBar(kind) {
    const dates = ['workouts', 'nutrition', 'progress', 'nutrition/goals', 'routine', 'diet', 'tasks',
      'shopping', 'reminders'
    ].includes(kind);
    return `<details class="filter-panel" ${(state.filters.q || state.filters.status || state.filters.priority || state.filters.category) ? 'open' : ''}><summary>Buscar y filtrar</summary><form id="filter-form" class="filter-fields">${field('Buscar por nombre', 'q', state.filters.q || '', 'text', {required: false})}${dates ? field('Desde', 'start', state.filters.start || '', 'date', {required: false}) + field('Hasta', 'end', state.filters.end || '', 'date', {required: false}) : ''}${kind === 'tasks' ? field('Filtrar por estado', 'status', state.filters.status || '', 'select', {required: false, items: [['', 'Todos'], ['pending', 'Pendiente'], ['in_progress', 'En curso'], ['done', 'Completada']]}) + field('Filtrar por prioridad', 'priority', state.filters.priority || '', 'select', {required: false, items: [['', 'Todas'], ['high', 'Alta'], ['medium', 'Media'], ['low', 'Baja']]}) : ''}${kind === 'shopping' ? field('Filtrar por categoría', 'category', state.filters.category || '', 'text', {required: false}) : ''}<div class="heading-actions"><button class="btn btn-primary btn-sm">Aplicar filtros</button><button type="button" class="btn btn-light btn-sm" id="clear-filters">Limpiar</button></div></form></details>`;
  }
  return {
    planArea,
    planNavigation,
    workspaceTabs,
    planTools,
    tabsFor,
    activeKind,
    initialFilters,
    filterParams,
    filterBar
  };
}
