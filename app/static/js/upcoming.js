import {esc} from './forms.js';
import {session} from './api.js';
import {icon} from './icons.js';

export function upcomingView(window) {
  if (!window) return '';
  const dateLabel = date => new Intl.DateTimeFormat('es-ES', {
    weekday: 'short', day: 'numeric', month: 'short', timeZone: 'UTC'
  }).format(new Date(date + 'T12:00:00Z'));
  const clock = date => new Intl.DateTimeFormat('es-ES', {
    hour: '2-digit', minute: '2-digit', timeZone: session().timezone
  }).format(new Date(date));
  return `<section class="panel upcoming-panel" id="upcoming-panel" aria-labelledby="upcoming-title">
    <div class="panel-head"><div><span class="eyebrow">TU ORGANIZACIÓN</span><h2 id="upcoming-title">Hoy y próximos 2 días</h2><p class="field-help">Tareas pendientes con vencimiento y recordatorios activos.</p></div><a href="#planning">Organizar ↗</a></div>
    <div class="upcoming-grid">${window.days.map((day, i) => `<article class="upcoming-day" data-upcoming-day="${i}">
      <div class="upcoming-day-head"><div><h3>${['Hoy', 'Mañana', 'Pasado mañana'][i]}</h3><small>${dateLabel(day.date)}</small></div><span class="tag">${day.tasks.length + day.reminders.length} pendientes</span></div>
      <div class="upcoming-items">${day.tasks.map(task => `<div class="mini-row upcoming-item"><input type="checkbox" class="task-check" data-task="${task.id}" aria-label="Completar ${esc(task.title)}"><div class="row-body"><strong>${esc(task.title)}</strong><small>Tarea · ${{pending: 'Pendiente', in_progress: 'En curso'}[task.status]}</small><span class="tag ${task.priority === 'high' ? 'orange' : ''}">Prioridad ${{high:'alta', medium:'media', low:'baja'}[task.priority]}</span></div></div>`).join('')}
      ${day.reminders.map(reminder => `<div class="mini-row upcoming-item"><span class="upcoming-reminder-icon">${icon('plan')}</span><div class="row-body"><strong>${esc(reminder.title)}</strong><small>Recordatorio · ${clock(reminder.occurs_at)} · ${{none:'Una vez', daily:'Cada día', weekly:'Cada semana'}[reminder.repeat]}</small></div><button type="button" class="text-button" data-reminder-edit="${reminder.id}" aria-label="Editar recordatorio ${esc(reminder.title)}">Editar</button></div>`).join('')}
      ${!day.tasks.length && !day.reminders.length ? '<p class="upcoming-empty">Sin tareas ni recordatorios para este día.</p>' : ''}</div></article>`).join('')}</div>
    ${window.truncated ? '<p class="field-help">Hay más de 500 tareas o recordatorios. Consulta los listados completos en Organización.</p>' : ''}
    <div class="upcoming-links"><a href="#tasks">Todas las tareas ↗</a><a href="#reminders">Recordatorios ↗</a></div></section>`;
}
