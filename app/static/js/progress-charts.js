import {esc} from './forms.js';
import {number} from './ui.js';
import {chartSVG, fullChartDate} from './chart-geometry.js';

function dataTable(model) {
  return `<details class="chart-data"><summary>Ver datos</summary><div class="chart-table-scroll"><table><caption>${esc(model.title)} · datos registrados</caption><thead><tr><th scope="col">${model.kind==='weight'?'Fecha':'Periodo'}</th><th scope="col">${esc(model.unit)}</th></tr></thead><tbody>${model.points.map(point=>`<tr><th scope="row">${esc(point.label)}</th><td>${esc(number(point.value))}</td></tr>`).join('')}</tbody></table></div></details>`;
}

function chartPanel(model) {
  return `<section class="panel progress-insight ${model.kind}" aria-label="${esc(model.title)}"><div class="chart-panel-heading"><h2>${esc(model.title)}</h2><p>${esc(model.description)}</p></div>${model.points.length ? `<div class="chart-canvas" data-chart="${model.kind}"></div>${model.kind==='weight'?`<label class="chart-selector">Consultar medición<select class="form-select" aria-label="Consultar medición" data-measurement>${model.points.map((point,index)=>`<option value="${index}" ${index===model.points.length-1?'selected':''}>${esc(point.label)} · ${esc(number(point.value))} kg</option>`).join('')}</select></label><output class="chart-selection" aria-live="polite"></output>`:''}${dataTable(model)}` : `<p class="chart-empty">${model.kind==='weight'?'Añade tu primera medida para ver tu evolución de peso.':'No hay datos de actividad disponibles para este gráfico.'}</p>`}<p class="chart-explanation">${esc(model.explanation)}</p></section>`;
}

export function createProgressCharts() {
  let models = [], observer = null, events = null;
  function disconnect() {
    observer?.disconnect();
    events?.abort();
    observer = null;
    events = null;
  }
  function render(stats) {
    const points = (stats.measurements || []).map(row=>({date:row.date, value:row.weight_kg, label:fullChartDate(row.date)}));
    const delta = points.length ? points.at(-1).value-points[0].value : 0;
    const variation = points.length>1 ? `Variación: ${delta<0?'−':delta>0?'+':''}${number(Math.abs(delta))} kg entre ${points[0].label} y ${points.at(-1).label}.` : 'Necesitas al menos dos registros para comparar cambios.';
    const goal = Number.isFinite(stats.weight_goal_kg) ? stats.weight_goal_kg : null;
    const periods = stats.activity_periods || [];
    models = [{kind:'weight', title:'Tu evolución de peso', unit:'Peso (kg)', points, goal,
      description:variation,
      explanation:`Escala vertical ajustada. La línea une tus registros; no estima días sin medición.${goal==null?'':` Línea discontinua: objetivo personal de ${number(goal)} kg.`}${stats.measurements_truncated?' Se muestran las últimas 365 mediciones.':''}`},
      ...[['sessions','Constancia de entrenamiento','Sesiones'],['volume_kg','Volumen de entrenamiento','Volumen (kg)']].map(([key,title,unit])=>({
        kind:key, title, unit, points:periods.map(row=>({date:row.start_date,end:row.end_date,value:row[key],label:fullChartDate(row.start_date)+' – '+fullChartDate(row.end_date)})),
        description:'Últimos 28 días · cuatro periodos de siete días.',
        explanation:key==='sessions'?'Sesiones finalizadas registradas en FitLife. No incluye borradores ni entrenamientos sin fecha.':'Carga × repeticiones de las series completas. No incluye series solo temporizadas; más volumen no implica un entrenamiento mejor.'
      }))];
    return `<div class="progress-chart-grid" id="progress-charts">${models.map(chartPanel).join('')}</div>`;
  }
  function bind() {
    disconnect();
    const root = document.querySelector('#progress-charts');
    if (!root) return;
    events = new AbortController();
    const signal = events.signal;
    const draw = canvas => {
      if (!canvas.isConnected || signal.aborted) return;
      const model = models.find(item=>item.kind===canvas.dataset.chart);
      if (!model?.points.length) return;
      const select = root.querySelector('[data-measurement]');
      const selected = model.kind==='weight' ? Number(select.value) : -1;
      canvas.innerHTML = chartSVG(model, Math.max(220,Math.floor(canvas.clientWidth)), selected);
      if (model.kind==='weight') {
        const point = model.points[selected];
        root.querySelector('output').textContent = point.label + ': ' + number(point.value) + ' kg';
      }
    };
    observer = new ResizeObserver(entries=>entries.forEach(entry=>draw(entry.target)));
    root.querySelectorAll('.chart-canvas').forEach(canvas=>{observer.observe(canvas);draw(canvas);});
    root.addEventListener('change', event=>{
      if (event.target.matches('[data-measurement]')) draw(root.querySelector('[data-chart="weight"]'));
    }, {signal});
    root.addEventListener('click', event=>{
      const point = event.target.closest('[data-point-index]');
      if (!point) return;
      root.querySelector('[data-measurement]').value = point.dataset.pointIndex;
      draw(root.querySelector('[data-chart="weight"]'));
    }, {signal});
  }
  function reset() {
    disconnect();
    models = [];
  }
  return {render,bind,reset};
}
