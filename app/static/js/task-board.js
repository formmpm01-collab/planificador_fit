import {api} from './api.js';
import {esc, dateToday} from './forms.js';

const states = [['pending', 'Pendientes'], ['in_progress', 'En curso'], ['done', 'Completadas']];
const priorities = [['high', '↑ Alta'], ['medium', '= Media'], ['low', '↓ Baja']];
let dispose = () => {};
export function destroyTaskBoard() { dispose(); dispose = () => {}; }

async function fetchColumn(filters, status, offset = 0) {
  const params = new URLSearchParams({...Object.fromEntries(Object.entries(filters).filter(([, value]) => value)), status, offset, limit: 51});
  const result = await api('/tasks?' + params);
  return {items: result.items.slice(0, 50), more: result.items.length > 50};
}

function taskCard(task) {
  const date = task.due_date ? new Intl.DateTimeFormat('es-ES', {day: 'numeric', month: 'short', timeZone: 'UTC'}).format(new Date(task.due_date + 'T12:00:00Z')) : 'Sin vencimiento';
  const overdue = task.due_date && task.due_date < dateToday() && task.status !== 'done';
  const options = (items, selected) => items.map(([value, label]) => `<option value="${value}" ${value === selected ? 'selected' : ''}>${label}</option>`).join('');
  return `<article class="record-card task-card priority-${task.priority}" data-board-task="${task.id}" draggable="true" aria-label="Tarea ${esc(task.title)}">
    <div class="task-card-top"><small>TAREA · ${task.id.slice(0, 6).toUpperCase()}</small><button type="button" class="task-drag-handle" aria-label="Mover ${esc(task.title)}" title="Arrastra o pulsa para cambiar el estado">⠿</button></div>
    <h3>${esc(task.title)}</h3>${task.notes ? `<p class="task-excerpt">${esc(task.notes.slice(0, 160))}${task.notes.length > 160 ? '…' : ''}</p>` : ''}
    <p class="task-due ${overdue ? 'overdue' : ''}">${overdue ? 'Vencida · ' : ''}${date}</p>
    <div class="task-card-fields"><div><label for="priority-${task.id}">Prioridad</label><select id="priority-${task.id}" class="form-select task-priority" data-task-priority aria-label="Prioridad de ${esc(task.title)}">${options(priorities, task.priority)}</select></div><div><label for="status-${task.id}">Estado</label><select id="status-${task.id}" class="form-select" data-task-status aria-label="Estado de ${esc(task.title)}">${options(states, task.status)}</select></div></div>
    <div class="task-card-actions"><button type="button" class="text-button" data-board-edit>Editar</button><button type="button" class="text-button" data-board-delete aria-label="Eliminar ${esc(task.title)}">Eliminar</button></div></article>`;
}

function columnHTML(column) {
  return `<section class="task-column" data-task-column="${column.status}" aria-labelledby="column-${column.status}">
    <header class="task-column-head"><span class="task-status-dot"></span><h2 id="column-${column.status}">${column.label}</h2><span class="visually-hidden">Tareas mostradas</span><span class="task-column-count">${column.filtered ? '—' : column.items.length + (column.more ? '+' : '')}</span><button type="button" class="task-column-add" data-board-add="${column.status}" aria-label="Añadir tarea en ${column.label}">＋</button></header>
    <div class="task-column-list">${column.items.map(taskCard).join('')}${!column.items.length ? `<div class="task-column-empty">${column.filtered ? 'Este estado está oculto por el filtro.' : 'Suelta aquí una tarea o crea una nueva.'}</div>` : ''}</div>
    ${column.more ? `<button type="button" class="btn btn-light btn-sm task-column-more" data-board-more="${column.status}">Cargar más · ${column.label}</button>` : ''}</section>`;
}

export async function loadTaskBoard(filters) {
  const columns = await Promise.all(states.map(async ([status, label]) => {
    const filtered = Boolean(filters.status && filters.status !== status);
    return {status, label, filtered, ...(filtered ? {items: [], more: false} : await fetchColumn(filters, status))};
  }));
  return {columns, filters: {...filters}, html: `<section class="task-board-wrap" aria-label="Tablero de tareas">
    <div class="task-board-intro"><div><span class="eyebrow">TU TABLERO PERSONAL</span><h2>Una tarea, un paso adelante</h2><p id="task-board-help" tabindex="-1">Arrastra las tarjetas entre columnas para cambiar su estado. Se ordenan por prioridad. También puedes usar el selector Estado con teclado o móvil.</p></div><span class="task-board-badge">3 estados · 3 prioridades</span></div>
    <p class="field-help" id="task-board-status" role="status" aria-live="polite"></p>
    <div class="task-board" id="task-board" aria-describedby="task-board-help">${columns.map(columnHTML).join('')}</div></section>`};
}

export function bindTaskBoard(state, {refresh, notify, edit, add, remove}) {
  const root = document.querySelector('#task-board');
  if (!root) return;
  destroyTaskBoard();
  const controller = new AbortController();
  const {signal} = controller;
  let busy = false, dragged = null, touch = null, ghost = null, frame = null, suppressClickUntil = 0;
  const allTasks = () => state.columns.flatMap(column => column.items);
  const cardFor = target => target.closest('[data-board-task]');
  const taskFor = element => allTasks().find(task => task.id === cardFor(element)?.dataset.boardTask);
  const highlight = column => root.querySelectorAll('.task-column').forEach(item => item.classList.toggle('drop-active', item === column));
  function cleanDrag() {
    dragged = null;
    touch = null;
    if (frame) cancelAnimationFrame(frame);
    frame = null;
    ghost?.remove(); ghost = null;
    root.querySelectorAll('.is-dragging').forEach(card => card.classList.remove('is-dragging'));
    highlight(null);
  }
  dispose = () => { controller.abort(); cleanDrag(); };

  async function change(task, values, focusSelector) {
    if (busy || !task || Object.entries(values).every(([key, value]) => task[key] === value)) return;
    busy = true;
    cleanDrag();
    root.setAttribute('aria-busy', 'true');
    root.querySelectorAll('button,select').forEach(control => { control.disabled = true; });
    root.querySelectorAll('[draggable]').forEach(card => { card.draggable = false; });
    const status = document.querySelector('#task-board-status');
    status.textContent = 'Guardando el cambio…';
    try {
      await api('/tasks/' + task.id, {method: 'PATCH', headers: {'If-Match': String(task.version)}, body: values});
      await refresh();
      notify(values.status ? `Tarea movida a ${states.find(([value]) => value === values.status)[1]}` : 'Prioridad actualizada');
      const target = document.querySelector(`[data-board-task="${task.id}"] ${focusSelector}`) || document.querySelector('#task-board-help');
      target?.focus();
    } catch (error) {
      if (error.status === 409) await refresh();
      const message = error instanceof TypeError ? 'No se pudo confirmar el cambio. Comprueba la conexión y recarga el tablero.' : error.message;
      notify(message);
      status.textContent = message;
      const card = root.querySelector(`[data-board-task="${task.id}"]`);
      if (card) {
        card.querySelector('[data-task-status]').value = task.status;
        card.querySelector('[data-task-priority]').value = task.priority;
      }
    } finally {
      busy = false;
      root.removeAttribute('aria-busy');
      root.querySelectorAll('button,select').forEach(control => { control.disabled = false; });
      root.querySelectorAll('[draggable]').forEach(card => { card.draggable = true; });
    }
  }
  root.addEventListener('change', event => {
    if (event.target.matches('[data-task-status]')) change(taskFor(event.target), {status: event.target.value}, '[data-task-status]');
    if (event.target.matches('[data-task-priority]')) change(taskFor(event.target), {priority: event.target.value}, '[data-task-priority]');
  }, {signal});
  root.addEventListener('click', async event => {
    const target = event.target.closest('button');
    if (!target || busy) return;
    const task = taskFor(target);
    if (target.matches('.task-drag-handle') && performance.now() > suppressClickUntil) cardFor(target).querySelector('[data-task-status]').focus();
    if (target.hasAttribute('data-board-edit')) edit(task);
    if (target.hasAttribute('data-board-delete')) remove(task);
    if (target.hasAttribute('data-board-add')) add(target.dataset.boardAdd);
    if (target.hasAttribute('data-board-more')) {
      target.disabled = true;
      const column = state.columns.find(column => column.status === target.dataset.boardMore);
      try {
        const page = await fetchColumn(state.filters, column.status, column.items.length);
        column.items.push(...page.items);
        column.more = page.more;
        const element = target.closest('.task-column');
        element.querySelector('.task-column-list').insertAdjacentHTML('beforeend', page.items.map(taskCard).join(''));
        element.querySelector('.task-column-count').textContent = column.items.length + (column.more ? '+' : '');
        if (!column.more) target.remove();
      } catch (error) { notify(error.message); }
      finally { target.disabled = false; }
    }
  }, {signal});

  root.addEventListener('dragstart', event => {
    const task = taskFor(event.target);
    if (busy || !task || event.target.closest('select,button') && !event.target.closest('.task-drag-handle')) {
      event.preventDefault(); return;
    }
    dragged = task;
    event.dataTransfer.effectAllowed = 'move';
    event.dataTransfer.setData('text/plain', task.id);
    cardFor(event.target).classList.add('is-dragging');
  }, {signal});
  root.addEventListener('dragover', event => {
    const column = event.target.closest('[data-task-column]');
    if (!dragged || !column || busy) return;
    event.preventDefault();
    event.dataTransfer.dropEffect = 'move';
    highlight(column);
  }, {signal});
  root.addEventListener('drop', event => {
    const column = event.target.closest('[data-task-column]');
    if (!dragged || !column || busy) return;
    event.preventDefault();
    const task = dragged;
    cleanDrag();
    change(task, {status: column.dataset.taskColumn}, '[data-task-status]');
  }, {signal});
  root.addEventListener('dragend', cleanDrag, {signal});
  root.addEventListener('dragleave', event => { if (!root.contains(event.relatedTarget)) highlight(null); }, {signal});

  // Touch/pen dragging starts only from the handle; the rest of each card keeps normal scrolling.
  root.addEventListener('pointerdown', event => {
    if (event.pointerType === 'mouse' || busy || !event.target.closest('.task-drag-handle')) return;
    const task = taskFor(event.target);
    if (!task) return;
    touch = {id: event.pointerId, task, startX: event.clientX, startY: event.clientY, x: event.clientX, y: event.clientY, active: false};
  }, {signal});
  function touchColumn() {
    return touch ? document.elementFromPoint(touch.x, touch.y)?.closest('[data-task-column]') : null;
  }
  function autoScroll() {
    if (!touch?.active) return;
    const delta = touch.y < 100 ? -14 : touch.y > innerHeight - 110 ? 14 : 0;
    if (delta) window.scrollBy({top: delta, behavior: 'instant'});
    highlight(touchColumn());
    frame = requestAnimationFrame(autoScroll);
  }
  window.addEventListener('pointermove', event => {
    if (!touch || touch.id !== event.pointerId) return;
    touch.x = event.clientX; touch.y = event.clientY;
    if (!touch.active && Math.hypot(touch.x - touch.startX, touch.y - touch.startY) > 8) {
      touch.active = true;
      ghost = document.createElement('div');
      ghost.className = 'task-drag-preview';
      ghost.textContent = touch.task.title;
      document.body.append(ghost);
      root.querySelector(`[data-board-task="${touch.task.id}"]`)?.classList.add('is-dragging');
      autoScroll();
    }
    if (touch.active) {
      event.preventDefault();
      ghost.style.left = Math.max(8, Math.min(innerWidth - 228, touch.x + 12)) + 'px';
      ghost.style.top = Math.max(8, Math.min(innerHeight - 70, touch.y + 12)) + 'px';
      highlight(touchColumn());
    }
  }, {signal, passive: false});
  window.addEventListener('pointerup', event => {
    if (!touch || touch.id !== event.pointerId) return;
    touch.x = event.clientX; touch.y = event.clientY;
    const task = touch.task;
    const column = touch.active ? touchColumn() : null;
    if (touch.active) suppressClickUntil = performance.now() + 400;
    cleanDrag();
    if (column) change(task, {status: column.dataset.taskColumn}, '[data-task-status]');
  }, {signal});
  window.addEventListener('pointercancel', event => {
    if (touch && touch.id === event.pointerId) cleanDrag();
  }, {signal});
  window.addEventListener('keydown', event => {
    if (event.key === 'Escape') cleanDrag();
  }, {signal});
}
