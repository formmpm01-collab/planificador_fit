import {createShell} from './shell.js';
import {createPageBindings} from './page-bindings.js';
import {api, session, refresh} from './api.js';
import {$} from './ui.js';
import {modules, titles, legacyRoutes, createNavigation} from './navigation.js';
import {heading} from './ui.js';

import {createAuth} from './authentication.js';
import {createSettings} from './settings.js';
import {panel} from './ui.js';
import {createEditor} from './resource-editor.js';
import {createSummaryPage} from './summary-page.js';
import {createShoppingPage} from './shopping-page.js';
import {createResourcePage} from './resource-page.js';
import {createOrganizationPage} from './organization-page.js';
import {createCalendarPage} from './calendar-page.js';
import {createResourceActions} from './resource-actions.js';
import {sessionPage, leaveGuided, resetGuided} from './guided.js';
import {loadTaskBoard, destroyTaskBoard} from './task-board.js';
import {taskViewControls} from './simple-ui.js';

import {bindWellness, pollReminders} from './wellness.js';
import {resetShoppingNotice} from './shopping-notice.js';
export function createApplication() {
  const state = {
    current: 'summary',
    subtab: null,
    records: [],
    filters: {},
    generation: 0,
    taskBoard: null
  };
  const events = new AbortController();
  let started = false,
    reminderTimer;
  const nav = createNavigation(state);
  const {
    activeKind,
    initialFilters,
    workspaceTabs,
    filterBar
  } = nav;
  const shell = createShell({
    route,
    signOut
  });
  const {
    toast,
    enter,
    toggleTheme
  } = shell;
  const editor = createEditor({
    render,
    toast
  });
  const {
    openEditor,
    confirmDelete
  } = editor;
  const summary = createSummaryPage({
    state,
    render,
    openEditor
  });
  const shopping = createShoppingPage({
    state,
    nav,
    render,
    toast,
    openEditor,
    bindPage,
    bindExtras
  });
  const resource = createResourcePage({
    state,
    nav,
    toast,
    bindPage,
    bindExtras
  });
  const organization = createOrganizationPage({state,nav,render,toast,openEditor,confirmDelete});
  const calendar = createCalendarPage({
    state,
    nav,
    render,
    toast,
    openEditor,
    confirmDelete
  });
  const actions = createResourceActions({
    state,
    nav,
    render,
    toast,
    openEditor,
    confirmDelete
  });
  const availableModules = () => modules;
  const {
    showAuth,
    showPasswordReset
  } = createAuth({
    enter,
    beforeAuth: () => {
      ++state.generation;
      $('#main').replaceChildren();
      $('#summary-toolbar')?.replaceChildren();
      resetGuided();
      resetShoppingNotice();
      summary.reset();
      shopping.reset();
      editor.reset();
      state.records = [];
      state.filters = {};
      destroyTaskBoard();
      resource.reset();
      organization.reset();
    }
  });
  async function signOut() {
    try {
      await leaveGuided();
      await api('/auth/logout', {
        method: 'POST'
      });
      showAuth();
    } catch (error) {
      toast(error.message);
    }
  }
  $('#logout').onclick = signOut;
  window.addEventListener('session-expired', showAuth, {
    signal: events.signal
  });
  async function route() {
    if (!session()) return;
    const hash = location.hash.slice(1).split('?')[0] || 'summary';
    const legacy = legacyRoutes[hash];
    if (hash === 'habits') settingsUI.selectSection('goals');
    state.current = legacy ? legacy[0] : (availableModules().some(([id]) => id === hash) || hash ===
      'settings' ? hash : 'summary');
    state.subtab = legacy ? legacy[1] : null;
    state.filters = initialFilters();
    document.querySelectorAll('[data-nav]').forEach(a => a.classList.toggle('active', a.dataset.nav ===
      state.current));
    document.querySelectorAll('[data-mobile-nav]').forEach(a => {
      const selected = a.dataset.mobileNav === state.current;
      a.classList.toggle('active', selected);
      if (selected) a.setAttribute('aria-current', 'page');
      else a.removeAttribute('aria-current');
    });
    document.querySelectorAll('[data-nav]').forEach(a => {
      if (a.dataset.nav === state.current) a.setAttribute('aria-current', 'page');
      else a.removeAttribute('aria-current');
    });
    $('#breadcrumb').textContent = state.current === 'settings' ? 'Ajustes' : titles[state.current];
    await render();
  }
  window.addEventListener('hashchange', route, {
    signal: events.signal
  });
  async function render() {
    try {
      await leaveGuided();
    } catch (error) {
      toast(error.message);
      return;
    }
    const generation = ++state.generation;
    destroyTaskBoard();
    resource.reset();
    organization.unbind();
    if(state.current!=='planning')organization.reset();
    $('#main').innerHTML = '<div class="loading-state" role="status">Cargando tu espacio…</div>';
    try {
      let html, loadedTaskBoard = null;
      if (state.subtab === 'session') html = await sessionPage();
      else if (state.current === 'summary') html = await summary.render();
      else if (state.current === 'planning' && activeKind() === 'tasks') {
        const page = await tasksPage();
        html = page.html;
        loadedTaskBoard = page.board;
      } else if (['plan', 'planning'].includes(state.current)) html = await workspacePage();
      else if (state.current === 'settings') html = await settingsPage();
      else html = await resource.render();
      if (generation !== state.generation) return;
      state.taskBoard = loadedTaskBoard;
      $('#main').innerHTML = html;
      bindPage();
      bindExtras();
    } catch (error) {
      if (generation === state.generation) {
        $('#main').innerHTML = heading('No hemos podido cargar esta vista', error.message,
          '<button class="btn btn-light" id="retry">Reintentar</button>');
        $('#retry').onclick = render;
      }
    }
  }
  async function workspacePage() {
    const kind = activeKind();
    if (kind === 'organizer') return await organization.render();
    if (kind === 'calendar') return await calendar.render();
    if (kind === 'shopping') return await shopping.render();
    return resource.render();
  }
  async function tasksPage() {
    const pageGeneration = state.generation;
    const board = await loadTaskBoard(state.filters);
    if (pageGeneration !== state.generation) return '';
    state.records = board.columns.flatMap(column => column.items);
    return {
      board,
      html: heading('Organización', 'Da prioridad a lo importante y avanza a tu ritmo.',
          '<button class="btn btn-primary" id="new-record">Crear tarea</button>') + workspaceTabs('tasks') +
        taskViewControls() + filterBar('tasks') + board.html
    };
  }

  function bindPage() {
    bindings.bind();
  }
  const settingsUI = createSettings({
    panel,
    heading,
    getTheme: shell.getTheme,
    toggleTheme,
    enter,
    showAuth,
    signOut,
    toast
  });
  const {
    settingsPage,
    bindSettings
  } = settingsUI;
  const bindings = createPageBindings({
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
  });
  async function start() {
    if (started) return;
    started = true;
    const resetFromHash = location.hash.match(/^#reset\/([^/?#]+)$/)?.[1];
    if (resetFromHash) {
      showAuth();
      showPasswordReset(decodeURIComponent(resetFromHash));
    } else {
      try {
        await refresh();
        enter();
      } catch {
        showAuth();
      }
    }
    reminderTimer = setInterval(() => pollReminders(toast), 60000);
  }
  window.addEventListener('offline', () => toast(
    'Sin conexión. Puedes consultar tu resumen cifrado desde Ajustes o la pantalla sin conexión.'), {
    signal: events.signal
  });
  window.addEventListener('online', () => {
    if (session()) {
      toast('Conexión recuperada');
      render();
    }
  }, {
    signal: events.signal
  });

  function bindExtras() {
    bindWellness({
      render,
      toast,
      records: state.records,
      kind: activeKind(),
      openEditor
    });
  }

  function destroy() {
    ++state.generation;
    events.abort();
    clearInterval(reminderTimer);
    shell.destroy();
    destroyTaskBoard();
    resource.reset();
    organization.reset();
    resetGuided();
    editor.reset();
    summary.reset();
    shopping.reset();
    state.records = [];
  }
  return {
    start,
    destroy
  };
}
