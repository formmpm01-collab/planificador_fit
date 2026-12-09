import {esc,dateToday} from './forms.js';
import {upcomingView} from './upcoming.js';
export function summaryTasks(window,tasks) {
  const undated=tasks.filter(t=>!t.due_date),overdue=tasks.filter(t=>t.due_date && t.due_date<dateToday());
  const mini=task=>`<div class="mini-row"><input class="task-check" type="checkbox" data-task="${esc(task.id)}" aria-label="Completar ${esc(task.title)}"><div class="row-body"><strong>${esc(task.title)}</strong><small>${task.due_date?'Vencida · '+esc(task.due_date):'Sin fecha'} · Prioridad ${{high:'alta',medium:'media',low:'baja'}[task.priority]}</small></div></div>`;
  return `<section id="summary-tasks" class="panel summary-tasks" aria-label="Mis tareas y recordatorios"><div class="panel-head"><div><h2>Mis tareas</h2><small>Lo pendiente, por día</small></div><button class="btn btn-light btn-sm" type="button" id="quick-task">Crear tarea</button></div><div class="summary-task-tabs" role="group" aria-label="Día de tareas">${['Hoy','Mañana','Pasado mañana'].map((label,i)=>`<button type="button" data-summary-day="${i}" aria-pressed="${i===0}">${label}</button>`).join('')}<button type="button" data-summary-day="undated" aria-pressed="false">Sin fecha (${undated.length})</button></div><div class="summary-task-content">${overdue.length?`<section class="summary-overdue"><h3>Vencidas (${overdue.length})</h3>${overdue.map(mini).join('')}</section>`:''}${upcomingView(window)}<section id="summary-undated" hidden>${undated.length?undated.map(mini).join(''):'<p>No tienes tareas sin fecha.</p>'}</section></div><a class="summary-task-more" href="#tasks">Ver todas las tareas →</a></section>`;
}
export function bindSummaryTasks() {
  const root=document.querySelector('#summary-tasks');if(!root)return;
  const change=value=>{
    root.querySelectorAll('[data-upcoming-day]').forEach(day=>day.hidden=day.dataset.upcomingDay!==value);
    root.querySelector('#summary-undated').hidden=value!=='undated';
    const overdue=root.querySelector('.summary-overdue');if(overdue)overdue.hidden=value!=='0';
    root.querySelectorAll('[data-summary-day]').forEach(button=>button.setAttribute('aria-pressed',String(button.dataset.summaryDay===value)));
  };
  root.querySelectorAll('[data-summary-day]').forEach(button=>button.onclick=()=>change(button.dataset.summaryDay));change('0');
}
