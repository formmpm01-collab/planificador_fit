import {api} from './api.js';
import {dateToday} from './forms.js';
import {$, heading, panel, empty, metric, number} from './ui.js';
import {titles} from './navigation.js';
import {recordCard, createLabel} from './resource-cards.js';
import {guidedIntro} from './guided.js';
import {excelImportCard} from './excel.js';
export function createResourcePage({
  state,
  nav,
  toast,
  bindPage,
  bindExtras
}) {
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
    let html = heading(state.current === 'plan' ? titles[planArea()] : titles[state.current], {
      plan: 'Organiza tu semana y consulta tu progreso.',
      training: 'Sesiones, rutinas y evolución en un mismo espacio.',
      nutrition: 'Alimenta tus objetivos, disfruta del proceso.',
      planning: 'Tareas, compras y recordatorios para organizar tu día.'
    } [state.current], `<button class="btn btn-primary" id="new-record">${createLabel(kind)}</button>`);
    html = `<div class="resource-workspace ${state.current === 'plan' ? 'plan-workspace' : ''}">` + html +
      workspaceTabs(kind) + await guidedIntro(kind) + planTools(kind) + (excelImportCard(kind) ?
        `<details class="excel-tools secondary-section"><summary>Importar o descargar Excel</summary>${excelImportCard(kind)}</details>` :
        '') + (kind === 'nutrition' ?
        `<div class="history-controls"><button type="button" class="btn btn-light" id="meals-today">Hoy</button><button type="button" class="btn btn-light" id="meals-history">Ver historial</button><button type="button" class="btn btn-light" id="use-favorite">☆ Favoritos</button><span>${state.filters.start === dateToday() && state.filters.end === dateToday() ? 'Comidas de hoy' : 'Historial de comidas'}</span></div>` :
        '') + filterBar(kind);
    if (kind === 'progress') {
      const stats = await api('/progress/stats');
      html +=
        `<div class="metric-grid">${metric('Últimos 28 días',stats.sessions,'sesiones','Constancia que suma','↗')}${metric('Tiempo activo',number(stats.minutes),'minutos','Tiempo para cuidarte','◷')}${metric('Volumen',number(stats.volume_kg),'kg','Series × repeticiones × carga','◇')}${metric('Adherencia',stats.adherence_percent===null?'—':stats.adherence_percent+'%','','Sesiones de tus planes activos','☑')}</div>`;
      if (stats.measurements.length > 1) {
        const weights = stats.measurements.map(x => x.weight_kg);
        const min = Math.min(...weights) - 1,
          max = Math.max(...weights) + 1;
        const points = weights.map((v, i) => `${20+i/(weights.length-1)*760},${120-(v-min)/(max-min)*100}`)
          .join(' ');
        html += panel('Tu evolución de peso',
          `<svg class="sparkline" viewBox="0 0 800 145" role="img" aria-label="Evolución de ${weights[0]} a ${weights.at(-1)} kilogramos"><line x1="20" x2="780" y1="120" y2="120" stroke="var(--line)"/><polyline points="${points}" fill="none" stroke="var(--primary)" stroke-width="3"/></svg><p class="muted">${number(weights[0])} kg → ${number(weights.at(-1))} kg</p>`
          );
      }
    }
    html += state.records.length ?
      `<div class="record-grid mt-3">${state.records.map(r=>recordCard(kind,r)).join('')}</div>` : panel(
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
        grid.className = 'record-grid mt-3';
        $('#load-more').parentElement.before(grid);
      }
      grid.insertAdjacentHTML('beforeend', data.items.map(r => recordCard(activeKind(), r)).join(''));
      bindPage();
      bindExtras();
    } catch (error) {
      if (generation === state.generation) toast(error.message);
    } finally {
      btn.disabled = false;
    }
  }
  return {
    render: resourcePage,
    loadMore
  };
}
