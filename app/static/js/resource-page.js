import {createProgressCharts} from './progress-charts.js';
import {trainingOverview, trainingHistoryHeading, trainingRecordCount} from './training-history.js';
import {api} from './api.js';
import {dateToday} from './forms.js';
import {$, heading, panel, empty, metric, number} from './ui.js';
import {titles, toolSummary} from './navigation.js';
import {recordCard, createLabel} from './resource-cards.js';
import {bindTrainingPicker, routinePicker, orderedRoutines} from './summary-training.js';
import {guidedIntro} from './guided.js';
import {excelImportCard} from './excel.js';
export function createResourcePage({
  state,
  nav,
  toast,
  bindPage,
  bindExtras
}) {
  const charts = createProgressCharts();
  let picker;
  const {
    activeKind,
    filterParams,
    planArea,
    workspaceTabs,
    planTools,
    filterBar
  } = nav;
  async function resourcePage() {
    const pageGeneration = state.generation;
    const kind = activeKind();
    const data = await api('/' + kind + '?' + filterParams());
    if (pageGeneration !== state.generation) return '';
    state.records = data.items;
    let launch = '';
    if (kind === 'routine') {
      const drafts = await api('/training-sessions');
      if (pageGeneration !== state.generation) return '';
      picker = {routines: orderedRoutines(state.records), drafts: drafts.items};
      launch = routinePicker(picker);
    } else if (kind !== 'workouts') {
      launch = await guidedIntro(kind);
    }
    if (kind === 'workouts') {
      let stats = null;
      try {stats = await api('/progress/stats');} catch {}
      launch = trainingOverview(stats);
    }
    if (pageGeneration !== state.generation) return '';
    let html = heading(state.current === 'plan' ? titles[planArea()] : titles[state.current], {
      plan: kind === 'workouts' ? 'Consulta tus sesiones, el volumen y las series registradas.' : 'Organiza tu semana y consulta tu progreso.',
      training: 'Sesiones, rutinas y evolución en un mismo espacio.',
      nutrition: 'Alimenta tus objetivos, disfruta del proceso.',
      planning: 'Tareas, compras y recordatorios para organizar tu día.'
    } [state.current], `<button class="btn ${kind === 'workouts' ? 'btn-light' : 'btn-primary'}" id="new-record">${createLabel(kind)}</button>`);
    html = `<div class="resource-workspace ${state.current === 'plan' ? 'plan-workspace' : ''} ${kind === 'workouts' ? 'training-workspace' : ''}">` + html +
      workspaceTabs(kind) + launch + (kind === 'nutrition' ?
        `<div class="history-controls"><button type="button" class="btn btn-light" id="meals-today">Hoy</button><button type="button" class="btn btn-light" id="meals-history">Ver historial</button><button type="button" class="btn btn-light" id="use-favorite">☆ Favoritos</button><span>${state.filters.start === dateToday() && state.filters.end === dateToday() ? 'Comidas de hoy' : 'Historial de comidas'}</span></div>` :
        '') + `<div class="resource-tools">` + planTools(kind) + (excelImportCard(kind) ?
        `<details class="excel-tools">${toolSummary('sheet', 'Importar o descargar Excel', 'Excel')}${excelImportCard(kind)}</details>` :
        '') + filterBar(kind, true) + '</div>';
    if (kind === 'progress') {
      const stats = await api('/progress/stats');
      html +=
        `<div class="metric-grid">${metric('Últimos 28 días',stats.sessions,'sesiones','Constancia que suma','↗')}${metric('Tiempo activo',number(stats.minutes),'minutos','Tiempo para cuidarte','◷')}${metric('Volumen',number(stats.volume_kg),'kg','Series × repeticiones × carga','◇')}${metric('Adherencia',stats.adherence_percent===null?'—':stats.adherence_percent+'%','','Sesiones de tus planes activos','☑')}</div>`;
      if (pageGeneration !== state.generation) return '';
      html += charts.render(stats);
    }
    if (kind === 'workouts') html += trainingHistoryHeading(state.records.length);
    html += state.records.length ?
      `<div class="record-grid mt-3 ${kind === 'workouts' ? 'workout-history-list' : ''}">${state.records.map(r=>recordCard(kind,r)).join('')}</div>` : panel(
        titles[kind], empty('Aquí empieza tu próximo hábito. Añade tu primer registro.'));
    html +=
      `<div class="heading-actions mt-4"><button class="btn btn-light btn-sm" id="load-more" ${state.records.length < 50 ? 'hidden' : ''}>Cargar más registros</button></div>`;
    return html + '</div>';
  }
  async function loadMore() {
    const generation = state.generation;
    const btn = $('#load-more');
    btn.disabled = true;
    try {
      const data = await api('/' + activeKind() + '?' + filterParams(state.records.length));
      if (generation !== state.generation) return;
      if (!data.items.length) {
        toast('Ya estás al día. No hay más registros.');
        return;
      }
      state.records.push(...data.items);
      let grid = $('.record-grid');
      if (!grid) {
        grid = document.createElement('div');
        grid.className = 'record-grid mt-3' + (activeKind() === 'workouts' ? ' workout-history-list' : '');
        $('#load-more').parentElement.before(grid);
      }
      grid.insertAdjacentHTML('beforeend', data.items.map(r => recordCard(activeKind(), r)).join(''));
      if (activeKind() === 'workouts' && $('#training-record-count')) {
        $('#training-record-count').textContent = trainingRecordCount(state.records.length);
      }
      bindPage();
      bindExtras();
    } catch (error) {
      if (generation === state.generation) toast(error.message);
    } finally {
      btn.disabled = false;
    }
  }
  return {
    bind() {
      charts.bind();
      const root = document.querySelector('#routine-launch');
      if (root && picker) {
        picker.routines = orderedRoutines(state.records);
        bindTrainingPicker(picker, root);
      }
    },
    reset: charts.reset,
    render: resourcePage,
    loadMore
  };
}
