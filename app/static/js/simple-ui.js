import {esc} from './forms.js';

export function dailyHabits(progress) {
  return `<section class="panel daily-habits" aria-label="Hábitos de hoy"><div class="panel-head"><h2>Hábitos de hoy</h2><a href="#habits">Añadir o editar hábitos</a></div>${progress.habits_today.length ? progress.habits_today.map(h=>`<label class="habit-check ${h.done?'is-done':''}"><input type="checkbox" data-habit="${esc(h.id)}" ${h.done?'checked':''}><span>${esc(h.title)}</span><small>${h.done?'Hecho':'Pendiente'}</small></label>`).join(''):'<p>Elige una acción sencilla que quieras repetir cada día.</p><a href="#habits">Crear mi primer hábito →</a>'}</section>`;
}
export function taskViewControls() {
  return '<div class="task-view-controls" role="group" aria-label="Vista de tareas"><button type="button" class="btn btn-light" data-task-view="list">Lista sencilla</button><button type="button" class="btn btn-light" data-task-view="board">Tablero</button></div>';
}
export function bindTaskView() {
  const board=document.querySelector('.task-board-wrap');if(!board)return;
  let mode='list';try{mode=localStorage.getItem('fitlife-task-view')||mode;}catch{}
  const apply=value=>{
    mode=value==='board'?'board':'list';board.classList.toggle('task-list-view',mode==='list');
    document.querySelectorAll('[data-task-view]').forEach(button=>button.setAttribute('aria-pressed',String(button.dataset.taskView===mode)));
  };
  apply(mode);
  document.querySelectorAll('[data-task-view]').forEach(button=>button.onclick=()=>{apply(button.dataset.taskView);try{localStorage.setItem('fitlife-task-view',mode);}catch{}});
}
