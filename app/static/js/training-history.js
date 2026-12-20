import {session} from './api.js';
import {esc} from './forms.js';
import {number, hour} from './ui.js';
import {icon} from './icons.js';

function dateBadge(value) {
  if (!value) return '<div class="workout-date"><span>Sin fecha</span><strong>—</strong></div>';
  const options = {timeZone: session()?.timezone || 'Europe/Madrid'};
  const instant = new Date(value);
  const parts = Object.fromEntries(new Intl.DateTimeFormat('es-ES', {
    ...options, day:'numeric', month:'short', year:'numeric', weekday:'short'
  }).formatToParts(instant).map(part => [part.type, part.value]));
  const label = new Intl.DateTimeFormat('es-ES', {...options, dateStyle:'full'}).format(instant);
  return `<time class="workout-date" datetime="${esc(value)}" ><span class="visually-hidden">${esc(label)}</span><span aria-hidden="true">${esc(parts.weekday)}</span><strong aria-hidden="true">${esc(parts.day)}</strong><small aria-hidden="true">${esc(parts.month)} ${esc(parts.year)}</small></time>`;
}

export function trainingOverview(launch, stats) {
  const activity = stats ? `<dl class="training-activity-values">${[
    ['Sesiones', number(stats.sessions), 'registradas', 'move'],
    ['Tiempo activo', number(stats.minutes), 'minutos', 'plan'],
    ['Volumen', number(stats.volume_kg), 'kg registrados', 'target']
  ].map(([label, value, unit, glyph]) => `<div><dt>${icon(glyph)} ${label}</dt><dd><strong>${value}</strong><span>${unit}</span></dd></div>`).join('')}</dl>` : '<p class="muted">El resumen de actividad no está disponible. Puedes seguir consultando y registrando entrenamientos.</p>';
  return `<div class="training-overview">${launch}<section class="training-activity panel" aria-label="Actividad de los últimos 28 días"><div class="training-activity-heading"><div><span class="eyebrow">CONSTANCIA QUE SUMA</span><h2>Tu actividad</h2></div><span>Últimos 28 días</span></div>${activity}<a href="#progress">Ver mi evolución ${icon('arrow')}</a></section></div>`;
}

export function trainingRecordCount(count) {
  return `${count} ${count === 1 ? 'registro cargado' : 'registros cargados'}`;
}

export function trainingHistoryHeading(count) {
  return `<div class="workout-history-heading"><div><h2>Tu historial</h2><p>Del más reciente al más antiguo. Abre una sesión para ver tus series.</p></div><span id="training-record-count">${trainingRecordCount(count)}</span></div>`;
}

export function workoutHistoryCard(record, details) {
  const count = record.exercises.length;
  return `<article class="record-card workout-record" aria-labelledby="workout-title-${record.id}"><div class="workout-record-head">${dateBadge(record.occurred_at)}<div class="workout-identity"><span class="workout-label">Entrenamiento registrado${record.occurred_at ? ' · ' + hour(record.occurred_at) : ''}</span><h3 id="workout-title-${record.id}">${esc(record.title)}</h3></div><dl class="workout-metrics"><div><dt>Duración</dt><dd>${record.duration_minutes == null ? 'Sin duración' : number(record.duration_minutes) + ' min'}</dd></div><div><dt>Ejercicios</dt><dd>${count} ${count === 1 ? 'ejercicio' : 'ejercicios'}</dd></div><div><dt>Volumen</dt><dd>${number(record.volume_kg)} kg</dd></div><div><dt>Esfuerzo</dt><dd>${record.effort == null ? '—' : number(record.effort) + '/10'}</dd></div></dl><button class="btn btn-light btn-sm workout-edit" aria-describedby="workout-title-${record.id}" data-edit="${record.id}" aria-label="Editar">Editar</button></div><details class="record-details"><summary aria-describedby="workout-title-${record.id}">Ver ejercicios y series</summary>${details}${record.notes ? `<p class="workout-notes"><strong>Notas</strong><br>${esc(record.notes)}</p>` : ''}<div class="record-actions"><button class="text-button" data-favorite="${record.id}" aria-label="Guardar ${esc(record.title)} como favorito">☆ Guardar como favorito</button><button class="text-button" data-delete="${record.id}" aria-label="Eliminar ${esc(record.title)}">Eliminar entrenamiento</button></div></details></article>`;
}
