import {api} from './api.js';
import {$} from './ui.js';
import {bindGuided} from './guided.js';
import {bindTaskBoard} from './task-board.js';
import {bindTaskView} from './simple-ui.js';
import {bindExcelImports} from './excel.js';
export function createPageBindings({
  state,
  nav,
  summary,
  shopping,
  actions,
  resource,
  calendar,
  organization,
  render,
  toast,
  openEditor,
  confirmDelete,
  bindSettings
}) {
  const {
    activeKind,
    initialFilters
  } = nav;

  function bindPage() {
    $('#summary-toolbar')?.replaceChildren();
    if ($('#summary-dashboard')) summary.bind();
    resource.bind();
    organization.bind();
    shopping.bind();
    actions.bind();
    bindTaskView();
    if ($('#quick-task')) $('#quick-task').onclick = () => openEditor('tasks');
    if ($('#meals-today')) $('#meals-today').onclick = () => {
      state.filters = initialFilters();
      render();
    };
    if ($('#meals-history')) $('#meals-history').onclick = () => {
      state.filters = {};
      render();
    };
    document.querySelectorAll('[data-repeat-meal]').forEach(button => button.onclick = () => {
      const meal = state.records.find(row => row.id === button.dataset.repeatMeal);
      if (meal) openEditor('nutrition', {
        title: meal.title,
        items: structuredClone(meal.items),
        estimated: meal.estimated,
        notes: meal.notes,
        occurred_at: new Date().toISOString()
      });
    });
    if ($('#plan-area')) $('#plan-area').onchange = e => {
      location.hash = e.target.value;
    };
    bindGuided({
      toast,
      render,
      records: state.records,
      confirmDelete
    });
    if (state.taskBoard && document.querySelector('#task-board')) bindTaskBoard(state.taskBoard, {
      refresh: render,
      notify: toast,
      edit: record => openEditor('tasks', record),
      add: status => openEditor('tasks', {
        status
      }),
      remove: async record => {
        if (!(await confirmDelete())) return;
        try {
          await api('/tasks/' + record.id, {
            method: 'DELETE',
            headers: {
              'If-Match': String(record.version)
            }
          });
          toast('Tarea eliminada');
          await render();
        } catch (error) {
          toast(error.message);
        }
      }
    });
    if ($('#load-more')) $('#load-more').onclick = resource.loadMore;
    bindExcelImports(kind => {
      if (location.hash === '#' + kind) render();
      else location.hash = '#' + kind;
    }, toast);
    if (activeKind() === 'calendar') calendar.bind();
    if ($('#filter-form')) $('#filter-form').onsubmit = e => {
      e.preventDefault();
      state.filters = Object.fromEntries(new FormData(e.target).entries());
      render();
    };
    if ($('#clear-filters')) $('#clear-filters').onclick = () => {
      state.filters = {};
      render();
    };
    if (state.current === 'settings') bindSettings();
  }
  return {
    bind: bindPage
  };
}
