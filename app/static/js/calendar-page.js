import {
  api
} from './api.js';
import {
  esc,
  field,
  dateToday,
  localDateTime
} from './forms.js';
import {
  $,
  heading,
  panel,
  empty,
  hour,
  dateLabel
} from './ui.js';
export function createCalendarPage({
  state,
  nav,
  render,
  toast,
  openEditor,
  confirmDelete
}) {
  let calendarMonth = new Date(),
    calendarMode = 'month',
    calendarDay = null;
  const {
    workspaceTabs
  } = nav;
  async function calendarPage() {
    const pageGeneration = state.generation;
    const y = calendarMonth.getFullYear(),
      m = calendarMonth.getMonth();
    const first = new Date(y, m, 1),
      last = new Date(y, m + 1, 0);
    const iso = d =>
      `${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`;
    calendarDay = calendarDay || dateToday();
    const data = await api('/calendar/agenda?start=' + (calendarMode === 'agenda' ? calendarDay : iso(
      first)) + '&end=' + (calendarMode === 'agenda' ? calendarDay : iso(last)));
    if (pageGeneration !== state.generation) return '';
    state.records = data.items;
    let html = heading('Tu tiempo, en equilibrio', 'Haz espacio para tus objetivos y para ti.',
        '<button id="new-event" class="btn btn-primary">＋ Crear evento</button>') + workspaceTabs(
        'calendar') +
      `<div class="calendar-toolbar"><div class="heading-actions"><button class="btn btn-light btn-sm" id="prev-month" aria-label="Mes anterior">←</button><h2 class="m-0">${new Intl.DateTimeFormat('es-ES',{month:'long',year:'numeric'}).format(first)}</h2><button class="btn btn-light btn-sm" id="next-month" aria-label="Mes siguiente">→</button></div><div class="heading-actions"><button id="calendar-today" class="btn btn-light btn-sm">Hoy</button><button id="calendar-view" class="btn btn-light btn-sm">${calendarMode==='month'?'Ver día':'Ver mes'}</button></div></div>`;
    if (calendarMode === 'agenda') return html + field('Día de la agenda', 'calendar-day', calendarDay,
      'date') + panel('Tu agenda', data.items.length ? data.items.map(e =>
      `<div class="mini-row"><span class="time-marker">${dateLabel(e.start_at || e.start_date)}</span><div class="row-body"><strong>${esc(e.title)}</strong><small>${hour(e.start_at)} · ${esc(e.location || 'Sin ubicación')}</small></div><button class="btn btn-light btn-sm" data-event="${e.id}">Ver</button></div>`
      ).join('') : empty('No tienes eventos este día.'));
    const start = new Date(first);
    start.setDate(start.getDate() - ((start.getDay() + 6) % 7));
    html += '<div class="calendar-grid">' + ['LUN', 'MAR', 'MIÉ', 'JUE', 'VIE', 'SÁB', 'DOM'].map(d =>
      `<div class="calendar-weekday">${d}</div>`).join('');
    for (let i = 0; i < 42; i++) {
      const d = new Date(start);
      d.setDate(start.getDate() + i);
      const day = iso(d);
      const events = state.records.filter(e => e.start_date ? (e.start_date <= day && e.end_date > day) :
        localDateTime(e.start_at).slice(0, 10) === day);
      html +=
        `<div class="calendar-cell ${d.getMonth()!==m?'other':''} ${day===dateToday()?'today':''}"><button class="calendar-day-select" data-calendar-day="${day}" aria-label="${day}: ${events.length} eventos">${d.getDate()}<small class="mobile-event-count">${events.length ? '● ' + events.length : ''}</small></button>${events.map(e=>`<button class="calendar-event" data-event="${e.id}" title="${esc(e.title)}">${e.start_at?hour(e.start_at)+' ':''}${esc(e.title)}</button>`).join('')}</div>`;
    }
    return html +
      '</div><p class="field-help mt-3">Las ediciones de eventos recurrentes se aplican a toda la serie.</p>';
  }

  function bindCalendar() {
    document.querySelectorAll('[data-calendar-day]').forEach(button => button.onclick = () => {
      calendarDay = button.dataset.calendarDay;
      calendarMode = 'agenda';
      render();
    });
    if ($('[name="calendar-day"]')) $('[name="calendar-day"]').onchange = e => {
      calendarDay = e.target.value;
      render();
    };
    $('#new-event').onclick = () => openEditor('calendar');
    $('#prev-month').onclick = () => {
      calendarMonth.setMonth(calendarMonth.getMonth() - 1);
      render();
    };
    $('#next-month').onclick = () => {
      calendarMonth.setMonth(calendarMonth.getMonth() + 1);
      render();
    };
    $('#calendar-today').onclick = () => {
      calendarMonth = new Date();
      calendarDay = dateToday();
      render();
    };
    $('#calendar-view').onclick = () => {
      calendarMode = calendarMode === 'month' ? 'agenda' : 'month';
      render();
    };
    document.querySelectorAll('[data-event]').forEach(b => b.onclick = async () => {
      try {
        const event = await api('/calendar/' + b.dataset.event);
        await openEditor('calendar', event);
        const remove = document.createElement('button');
        remove.type = 'button';
        remove.className = 'btn btn-light';
        remove.textContent = 'Eliminar evento';
        remove.onclick = async () => {
          if (await confirmDelete()) {
            try {
              await api('/calendar/' + event.id, {
                method: 'DELETE',
                headers: {
                  'If-Match': String(event.version)
                }
              });
              $('#editor').close();
              render();
            } catch (error) {
              $('#editor-error').textContent = error.message;
            }
          }
        };
        $('#editor-fields').append(remove);
      } catch (error) {
        toast(error.message);
      }
    });
  }
  return {
    render: calendarPage,
    bind: bindCalendar
  };
}
