import {api, session} from './api.js';
import {dateToday} from './forms.js';
import {$, heading, panel, eventRows, empty} from './ui.js';
import {summaryStatus} from './summary-status.js';
import {summaryNutrition} from './summary-nutrition.js';
import {trainingPicker, bindTrainingPicker} from './summary-training.js';
import {summaryTasks, bindSummaryTasks} from './summary-tasks.js';
import {shoppingNotice, bindShoppingNotice} from './shopping-notice.js';
import {dailyHabits} from './simple-ui.js';
import {weatherWidget} from './weather-widget.js';
import {externalServices, bindExternalServices} from './external-services.js';
import {progressView} from './wellness.js';
export function createSummaryPage({
  state,
  render,
  openEditor
}) {
  let summaryTrainingState = null;
  async function dashboard() {
    const pageGeneration = state.generation;
    const [data, progress, plans, drafts] = await Promise.all([api('/summary/today'), api(
      '/wellness/progress'), api('/routine?limit=200').catch(() => ({
      items: [],
      error: true
    })), api('/training-sessions').catch(() => ({
      items: []
    }))]);
    if (pageGeneration !== state.generation) return '';
    state.records = [...new Map([...data.tasks, ...(data.upcoming?.days.flatMap(day => day.tasks) || [])]
      .map(task => [task.id, task])).values()];
    const today = dateToday(),
      rank = plan => plan.active && plan.week_start <= today ? 0 : plan.active ? 2 : 1;
    summaryTrainingState = {
      routines: [...plans.items].sort((a, b) => rank(a) - rank(b) || b.week_start.localeCompare(a
        .week_start)),
      drafts: drafts.items,
      error: plans.error,
      progress
    };
    const nutrition = summaryNutrition(data.nutrition);
    return `<div id="summary-dashboard"><div class="summary-top"><div class="summary-greeting">${heading(`Hola, ${session().name.split(' ')[0]} ✨`, 'Tu día de un vistazo · '+new Intl.DateTimeFormat('es-ES',{weekday:'short',day:'numeric',month:'long',timeZone:session().timezone}).format(new Date()))}<nav class="quick-actions" aria-label="Acciones del día"><button type="button" id="choose-summary-training">↗ Entrenar ahora</button><a href="#nutrition">◉ Registrar comida</a><button type="button" id="summary-quick-task" aria-label="Crear tarea rápida">＋ Tarea</button><a class="summary-cart-link" href="#shopping">🛒 Mi compra (${data.shopping.pending_count})</a></nav>${shoppingNotice(data.shopping.pending_count)}</div><section id="weekly-progress">${summaryStatus(progress)}</section></div><div class="summary-workspace"><div class="summary-main"><div class="summary-health">${trainingPicker(summaryTrainingState)}${panel('Tu alimentación de hoy',nutrition,'#nutrition')}</div><div class="summary-organization">${summaryTasks(data.upcoming,data.tasks)}<div class="summary-utilities">${dailyHabits(progress)}<section class="panel summary-agenda"><div class="panel-head"><h2>Tu agenda de hoy</h2><a href="#calendar">Ver todo ↗</a></div><div class="summary-agenda-events">${data.events.length?eventRows(data.events):empty('No tienes eventos para hoy.')}</div></section></div></div></div><aside id="summary-assistant" aria-label="Asistente de FitLife">${externalServices({bot:true})}</aside></div><dialog id="weekly-dialog"><div class="dialog-head"><h2>Tu evolución semanal</h2><button class="icon-button" type="button" id="weekly-close" aria-label="Cerrar evolución">×</button></div><div id="weekly-dialog-body"></div></dialog></div>`;
  }

  function bind() {
    const toolbar = $('#summary-toolbar');
    if (toolbar) {
      toolbar.replaceChildren();
      if ($('#summary-dashboard')) {
        toolbar.innerHTML = weatherWidget({
          compact: true
        });
        const launcher = $('#assistant-launcher');
        if (launcher) toolbar.append(launcher);
      }
    }
    if ($('#weekly-open')) {
      const dialog = $('#weekly-dialog');
      $('#weekly-open').onclick = () => {
        $('#weekly-dialog-body').innerHTML = progressView(summaryTrainingState.progress, {
          showHabits: false
        });
        dialog.showModal();
      };
      $('#weekly-close').onclick = () => dialog.close();
      dialog.onclose = () => {
        $('#weekly-dialog-body').replaceChildren();
        $('#weekly-open')?.focus();
      };
    }
    if (summaryTrainingState) bindTrainingPicker(summaryTrainingState);
    bindSummaryTasks();
    if ($('#summary-retry')) $('#summary-retry').onclick = render;
    if ($('#choose-summary-training')) $('#choose-summary-training').onclick = () => {
      const select = $('#summary-routine');
      if (select) {
        select.focus();
        select.scrollIntoView({
          block: 'nearest'
        });
      } else location.hash = 'routine';
    };
    bindShoppingNotice();
    bindExternalServices();
    document.querySelectorAll('[data-summary-meal]').forEach(button => button.onclick = () => openEditor(
      'nutrition', {
        title: button.dataset.summaryMeal
      }));
    if ($('#summary-quick-task')) $('#summary-quick-task').onclick = () => openEditor('tasks');
  }

  function reset() {
    summaryTrainingState = null;
  }
  return {
    render: dashboard,
    bind,
    reset
  };
}
