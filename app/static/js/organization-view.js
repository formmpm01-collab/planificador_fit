import {esc} from './forms.js';
import {dateLabel, hour, empty} from './ui.js';

const types = {tasks:'Tarea', reminders:'Recordatorio', calendar:'Evento'};
const priority = {high:'Alta', medium:'Media', low:'Baja'};
export function organizationItem(kind, record) {
  const time = kind==='calendar' ? (record.start_at?hour(record.start_at):'Todo el día') :
    kind==='reminders'?hour(record.occurs_at || record.remind_at):record.due_date?dateLabel(record.due_date):'Sin fecha';
  return `<article class="organizer-item ${kind}"><div class="organizer-item-mark" aria-hidden="true">${kind==='tasks'?'✓':kind==='reminders'?'◷':'▦'}</div><div class="organizer-item-body"><span class="organizer-type">${types[kind]} · ${esc(time)}</span><h3>${esc(record.title)}</h3><small>${kind==='tasks'?`Prioridad ${priority[record.priority]} · ${record.status==='in_progress'?'En curso':'Pendiente'}`:kind==='reminders'?({none:'Una vez',daily:'Cada día',weekly:'Cada semana'}[record.repeat] || ''):esc(record.location || 'Sin ubicación')}${kind==='calendar' && record.recurrence?.length?' · Serie recurrente':''}</small></div><div class="organizer-item-actions">${kind==='tasks'?`<button class="btn btn-light btn-sm" data-org-complete="${esc(record.id)}" aria-label="Completar tarea" title="Completar ${esc(record.title)}">✓</button>`:''}<button class="btn btn-light btn-sm" data-org-edit="${esc(record.id)}" data-kind="${kind}">Editar</button><button class="btn btn-light btn-sm organizer-delete" data-org-delete="${esc(record.id)}" data-kind="${kind}" aria-label="Eliminar ${types[kind].toLowerCase()}: ${esc(record.title)}">×</button></div></article>`;
}
export function dayItems(day) {
  return [...day.tasks.map(record=>({kind:'tasks',record})),
    ...day.reminders.map(record=>({kind:'reminders',record})),
    ...day.events.map(record=>({kind:'calendar',record}))].sort((a,b)=>{
      const aTime=a.record.occurs_at || a.record.start_at || '';
      const bTime=b.record.occurs_at || b.record.start_at || '';
      return (aTime && bTime ? Date.parse(aTime)-Date.parse(bTime) : aTime?1:bTime?-1:0) || a.record.id.localeCompare(b.record.id);
    });
}
export function dayPanel(day, index, start, today) {
  const items=dayItems(day);
  const heading=start===today?['Hoy','Mañana','Pasado mañana'][index]:dateLabel(day.date);
  const rows=items.map(({kind,record})=>organizationItem(kind,record));
  return `<section class="panel organizer-day" aria-label="${esc(heading)}"><header><div><h2>${esc(heading)}</h2><p>${esc(dateLabel(day.date))}</p></div><span class="tag">${items.length} ${items.length===1?'elemento':'elementos'}</span></header><div class="organizer-day-list">${rows.slice(0,8).join('') || empty('Un día sin pendientes.')} ${rows.length>8?`<details class="organizer-more"><summary>Ver ${rows.length-8} más</summary>${rows.slice(8).join('')}</details>`:''}</div></section>`;
}
export function backlog(title,data) {
  return `<details class="panel organizer-backlog"><summary>${title}<span>${data.items.length}${data.has_more?'+':''}</span></summary>${data.items.map(row=>organizationItem('tasks',row)).join('') || empty('No hay tareas en este grupo.')}<a href="#tasks">Gestionar todas las tareas →</a>${data.has_more?'<p class="field-help">Se muestran las primeras 50. Abre Tareas para consultar el resto.</p>':''}</details>`;
}
