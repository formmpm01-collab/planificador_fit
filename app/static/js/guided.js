import {startRest, closeRest} from './rest-timer.js';
import {api, session} from './api.js';
import {esc, field, resourceForm, readResource} from './forms.js';
const days = ['', 'Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado', 'Domingo'];
let active = null, dirty = false, saving = null, tick = null, owner = null;
let seriesTimer = null;
let exerciseIndex = 0;
const $ = s => document.querySelector(s);
const formatSet = s => `${s.weight_kg ?? '—'} kg × ${s.reps ?? '—'} rep${s.duration_seconds != null ? ` · ${s.duration_seconds} s` : ''}`;
const date = value => value ? new Date(value).toLocaleString('es-ES', {timeZone: session().timezone}) : 'Sin fecha';
const input = (label, name, value, max, step = 1) => field(label, name, value ?? '', 'number', {required:false, min:0, max, step});
window.addEventListener('beforeunload', e => {if (dirty) {e.preventDefault(); e.returnValue = '';}});

export function resetGuided() {
  clearInterval(tick); closeRest();
  active = null; dirty = false; seriesTimer = null;
}

export async function leaveGuided() {
  if (active && owner === session()?.id && dirty) await save();
  resetGuided();
}

export async function guidedIntro(kind) {
  if (kind === 'workouts' || kind === 'routine') {
    const drafts = (await api('/training-sessions')).items;
    return `<section class="panel guided-intro"><span class="eyebrow">DE TU PLAN A LA ACCIÓN</span><h2>Iniciar entrenamiento</h2><p>Sube tu Excel o crea una rutina. Elige un día y registra cada serie mientras entrenas; los datos pendientes no cuentan como realizados.</p><a class="btn btn-primary" href="#routine">Elegir mi rutina</a> <a class="btn btn-light" href="#workouts">Ver entrenamientos</a>${drafts.map(d => `<div class="mini-row"><div><strong>${esc(d.data.title)}</strong><small>${days[d.day]} · En curso · ${esc(date(d.created_at))}</small></div><a class="btn btn-light" href="#session?id=${d.id}">Continuar entrenamiento</a></div>`).join('')}</section>`;
  }
  if (kind === 'nutrition' || kind === 'diet') {
    const p = await api('/wellness/progress');
    return `<section class="panel guided-intro"><span class="eyebrow">TU DIARIO DE ALIMENTACIÓN</span><h2>Del plan a tu plato</h2><p>Importa tu dieta en Plan semanal. Pulsa «Registrar esta comida», ajusta los ingredientes y gramos que realmente has tomado y guarda. El plan no se contabiliza hasta que registras la comida.</p><a class="btn btn-primary" href="#diet">Elegir comida del plan</a> <a class="btn btn-light" href="#nutrition">Ver mi diario</a><details><summary>Mi alimentación esta semana</summary><div class="guided-history">${p.week.filter(d => !d.future).map(d => `<div class="mini-row"><strong>${esc(d.date)}</strong><span>${Math.round(d.calories)} kcal registradas / ${d.calorie_goal ?? '—'} objetivo</span></div>`).join('')}</div></details></section>`;
  }
  return '';
}

export function dayActions(kind, record, day) {
  if (kind === 'routine') return `<button class="btn btn-primary btn-sm" data-start-routine="${record.id}" data-day="${day.day}">Iniciar entrenamiento · ${days[day.day]}</button>`;
  return day.meals.map((meal, index) => `<button class="btn btn-light btn-sm" data-log-diet="${record.id}" data-day="${day.day}" data-meal="${index}">Registrar esta comida: ${esc(meal.title)}</button>`).join(' ');
}

export async function sessionPage() {
  const id = new URLSearchParams(location.hash.split('?')[1]).get('id');
  const draft = await api('/training-sessions/' + encodeURIComponent(id || ''));
  if (draft.finished) return '<h1>Entrenamiento finalizado</h1><a href="#workouts">Ver el historial</a>';
  active = draft; owner = session().id; dirty = false;
  const incomplete = draft.data.exercises.findIndex(e => e.set_details.some(s => s.reps == null && s.duration_seconds == null));
  exerciseIndex = incomplete < 0 ? 0 : incomplete;
  const recent = (await api('/workouts?limit=200')).items.sort((a,b) => (b.occurred_at || '').localeCompare(a.occurred_at || ''));
  return `<div class="page-heading"><div><span class="eyebrow">ENTRENAMIENTO EN CURSO</span><h1>${esc(draft.data.title)}</h1><p>${days[draft.day]} · Registra solo lo que has realizado. Guarda tu avance antes de cerrar.</p></div><a href="#routine">Volver a mis rutinas</a></div><form id="guided-session"><section class="panel session-toolbar" id="session-toolbar" hidden><div><span class="eyebrow">TIEMPO TRANSCURRIDO</span><strong id="session-clock" class="session-clock"></strong><output id="session-progress"></output></div><div>${input('Descanso (segundos)', 'rest-duration', 60, 3600)}<button type="button" class="btn btn-light" id="start-rest">Iniciar descanso</button></div></section><section id="exercise-intro" class="panel exercise-intro"><span id="exercise-step" class="eyebrow"></span><span class="exercise-intro-icon" aria-hidden="true">↗</span><h2 id="next-exercise-name" tabindex="-1"></h2><p id="next-exercise-target"></p><p id="next-exercise-notes" class="muted"></p><button type="button" class="btn btn-primary" id="begin-exercise">Empezar ejercicio</button><button type="button" class="text-button" id="skip-exercise">Saltar por ahora</button></section><div class="session-exercises">${draft.data.exercises.map((e, i) => {
    const lastWorkout = recent.find(w => w.occurred_at && w.exercises.some(x => x.name.toLocaleLowerCase() === e.name.toLocaleLowerCase()));
    const last = lastWorkout?.exercises.find(x => x.name.toLocaleLowerCase() === e.name.toLocaleLowerCase());
    return `<section class="panel session-exercise" data-exercise="${i}" hidden><div class="panel-head"><h2 tabindex="-1">${i+1}. ${esc(e.name)}</h2><button type="button" class="btn btn-light btn-sm" data-exercise-history="${esc(e.name)}">Ver evolución</button></div><p>${esc(e.target || `${e.sets} series`)}${e.notes ? ' · ' + esc(e.notes) : ''}</p><p class="previous-performance">Última sesión: ${last ? esc(date(lastWorkout.occurred_at)) + ' · ' + esc(last.set_details?.length ? last.set_details.map(formatSet).join(' / ') : `${last.sets} × ${last.reps} · ${last.weight_kg} kg`) : 'Todavía no hay registros fechados de este ejercicio.'}</p>${e.set_details.map((s,j) => `<fieldset class="live-set" data-set="${j}"><legend>Serie ${j+1}</legend><div class="live-set-inputs">${input('Peso (kg)', 'weight_kg', s.weight_kg,100000,0.1)}${input('Repeticiones', 'reps',s.reps,1000)}${input('Tiempo (s)', 'duration_seconds',s.duration_seconds,86400)}</div><div class="heading-actions"><button type="button" class="btn btn-primary btn-sm" data-save-series>Guardar serie</button><button type="button" class="btn btn-light btn-sm" data-time-series>Medir serie</button><button type="button" class="btn btn-light btn-sm" data-rest="${e.rest_seconds}">Descansar ${e.rest_seconds} s</button></div></fieldset>`).join('')}</section>`;
  }).join('')}</div><div class="exercise-navigation"><button type="button" class="btn btn-light" id="previous-exercise">← Ejercicio anterior</button><button type="button" class="btn btn-primary" id="next-exercise" hidden>Guardar y siguiente ejercicio →</button></div><section class="panel" id="session-review" hidden><span class="eyebrow">ÚLTIMO PASO</span><h2 tabindex="-1">Revisa tu entrenamiento</h2><p id="review-summary"></p><div class="field-grid">${input('Duración total (min, opcional)', 'session-duration',draft.data.duration_minutes,1440)}${input('Esfuerzo (1–10, opcional)', 'session-effort',draft.data.effort,10)}</div>${field('Notas de la sesión','session-notes',draft.data.notes,'text',{required:false})}<button type="submit" class="btn btn-primary mt-3">Finalizar entrenamiento</button></section><footer class="session-save"><p id="session-status" role="status">Avance guardado. Las casillas vacías quedan pendientes.</p><div class="heading-actions"><button type="button" class="btn btn-light" id="save-session">Guardar avance</button><button type="button" class="text-button" id="discard-session">Descartar sesión</button></div></footer></form>`;
}

function collect() {
  const data = structuredClone(active.data);
  document.querySelectorAll('[data-exercise]').forEach(section => {
    const exercise = data.exercises[Number(section.dataset.exercise)];
    exercise.set_details = [...section.querySelectorAll('[data-set]')].map(row => Object.fromEntries(['weight_kg','reps','duration_seconds'].map(k => {
      const value = row.querySelector(`[name="${k}"]`).value;
      return [k, value === '' ? null : Number(value)];
    })));
  });
  data.duration_minutes = $('[name="session-duration"]').value ? Number($('[name="session-duration"]').value) : null;
  data.effort = $('[name="session-effort"]').value ? Number($('[name="session-effort"]').value) : null;
  data.notes = $('[name="session-notes"]').value;
  return data;
}
async function save() {
  if (saving) await saving;
  if (!dirty || !active) return;
  const form = $('#guided-session');
  if (!form.reportValidity()) throw new Error('Revisa los valores de la sesión antes de continuar.');
  const data = collect();
  const controls = [...form.querySelectorAll('input,button')];
  controls.forEach(c => c.disabled = true);
  $('#session-status').textContent = 'Guardando avance…';
  saving = api('/training-sessions/' + active.id, {method:'PUT',headers:{'If-Match':String(active.version)},body:data});
  try {
    active = await saving; dirty = false;
    $('#session-status').textContent = 'Avance guardado. Puedes salir y continuar después.';
  } catch(error) {
    $('#session-status').textContent = error.status === 409 ? 'La sesión cambió en otra ventana. Copia tus cambios y recarga para ver la versión guardada.' : 'No se pudo guardar. Conservamos tus cambios en esta pantalla; vuelve a intentarlo.';
    throw error;
  } finally {saving = null; controls.forEach(c => c.disabled = false);}
}

async function history(name) {
  const records = (await api('/workouts?limit=200')).items.sort((a,b) => (b.occurred_at || '').localeCompare(a.occurred_at || ''));
  const matches = records.flatMap(w => w.exercises.filter(e => e.name.toLocaleLowerCase() === name.toLocaleLowerCase()).map(e => ({w,e})));
  $('#editor-title').textContent = 'Evolución · ' + name;
  $('#editor-error').textContent = '';
  $('#editor-fields').innerHTML = `<p>Comparación en tus últimos 200 entrenamientos registrados, ordenados por fecha. Usa el mismo nombre de ejercicio para seguir su evolución.</p>${matches.length ? matches.map(({w,e}) => `<section class="panel"><h3>${esc(date(w.occurred_at))}</h3><p>${esc(w.title)}</p><div>${e.set_details?.length ? e.set_details.map((s,i) => `<p>Serie ${i+1}: ${esc(formatSet(s))}</p>`).join('') : esc(`${e.sets} × ${e.reps} · ${e.weight_kg} kg`)}</div></section>`).join('') : '<p>Aún no has registrado este ejercicio.</p>'}`;
  $('#editor-form [type="submit"]').disabled = true;
  $('#editor-form').onsubmit = e => e.preventDefault();
  $('#editor').showModal();
}

export function bindGuided({toast, render, records, confirmDelete}) {
  document.querySelectorAll('[data-start-routine]').forEach(b => b.onclick = async () => {
    b.disabled = true;
    b.dataset.sessionId ||= crypto.randomUUID();
    try {
      const draft = await api('/training-sessions/' + b.dataset.sessionId, {method:'POST',body:{routine_id:b.dataset.startRoutine,day:Number(b.dataset.day)}});
      location.hash = 'session?id=' + draft.id;
    } catch(e) {toast(e.message); b.disabled = false;}
  });
  document.querySelectorAll('[data-exercise-history]').forEach(b => b.onclick = () => history(b.dataset.exerciseHistory).catch(e => toast(e.message)));
  document.querySelectorAll('[data-log-diet]').forEach(b => b.onclick = async () => {
    const plan = records.find(r => r.id === b.dataset.logDiet);
    const meal = plan.days.find(d => d.day === Number(b.dataset.day)).meals[Number(b.dataset.meal)];
    const record = {...structuredClone(meal),occurred_at:new Date().toISOString(),notes:'Del plan: ' + plan.title};
    $('#editor-title').textContent = 'Registrar comida del plan';
    $('#editor-error').textContent = '';
    $('#editor-form [type="submit"]').disabled = false;
    $('#editor-form').onsubmit = e => e.preventDefault();
    $('#editor').showModal();
    try {await resourceForm($('#editor-fields'), 'nutrition', record);} catch(e) {$('#editor-error').textContent = e.message; return;}
    const key = crypto.randomUUID();
    $('#editor-form').onsubmit = async e => {
      e.preventDefault(); e.submitter.disabled = true;
      try {
        await api('/diary/meals', {method:'POST',headers:{'Idempotency-Key':key},body:readResource($('#editor-fields'),'nutrition',record)});
        $('#editor').close(); toast('Comida guardada en tu diario'); await render();
      } catch(error) {$('#editor-error').textContent = error.message;}
      finally {e.submitter.disabled = false;}
    };
  });
  if (!$('#guided-session') || !active) return;
  const status = message => $('#session-status').textContent = message;
  const progress = () => {
    const sets = [...document.querySelectorAll('.live-set')];
    let done = 0;
    sets.forEach(row => {
      const filled = ['reps','duration_seconds'].some(k => row.querySelector(`[name="${k}"]`).value !== '');
      row.classList.toggle('series-recorded', filled); if (filled) done++;
    });
    $('#session-progress').textContent = `${done} / ${sets.length} series con datos`;
  };
  progress();
  const sections = [...document.querySelectorAll('.session-exercise')];
  const showStep = (register = false, focus = true) => {
    const review = exerciseIndex >= sections.length;
    sections.forEach((section, i) => section.hidden = !register || i !== exerciseIndex);
    $('#exercise-intro').hidden = review || register;
    $('#session-toolbar').hidden = review || !register;
    $('#session-review').hidden = !review;
    $('#next-exercise').hidden = review || !register;
    $('#previous-exercise').hidden = exerciseIndex === 0;
    if (review) {
      const total = active.data.exercises.reduce((n,e) => n + e.set_details.length, 0);
      const done = active.data.exercises.reduce((n,e) => n + e.set_details.filter(s => s.reps != null || s.duration_seconds != null).length, 0);
      $('#review-summary').textContent = `${done} de ${total} series con datos. ${total - done} pendientes. Puedes volver a los ejercicios para completarlas o finalizar con lo realizado.`;
      if (focus) $('#session-review h2').focus();
    } else {
      const exercise = active.data.exercises[exerciseIndex];
      $('#exercise-step').textContent = `EJERCICIO ${exerciseIndex+1} DE ${sections.length}`;
      $('#next-exercise-name').textContent = exercise.name;
      $('#next-exercise-target').textContent = exercise.target || `${exercise.sets} series · ${exercise.reps ? exercise.reps + ' repeticiones · ' : ''}${exercise.rest_seconds} s de descanso`;
      $('#next-exercise-notes').textContent = exercise.notes || 'Concéntrate en este ejercicio. Después pasaremos al siguiente.';
      $('[name="rest-duration"]').value = exercise.rest_seconds;
      $('#next-exercise').textContent = exerciseIndex === sections.length - 1 ? 'Guardar y revisar entrenamiento →' : 'Guardar y siguiente ejercicio →';
      if (focus) (register ? sections[exerciseIndex].querySelector('h2') : $('#next-exercise-name')).focus();
    }
    if (focus) window.scrollTo({top:0, behavior:'instant'});
  };
  const move = async delta => {
    if (seriesTimer) {toast('Detén el cronómetro de la serie antes de cambiar de ejercicio.'); return;}
    try {await save(); exerciseIndex = Math.max(0,Math.min(sections.length,exerciseIndex+delta)); showStep();}
    catch (error) {toast(error.message);}
  };
  $('#begin-exercise').onclick = () => showStep(true);
  $('#next-exercise').onclick = () => move(1);
  $('#skip-exercise').onclick = () => move(1);
  $('#previous-exercise').onclick = () => move(-1);
  showStep(false, false);
  $('#guided-session').oninput = e => {
    if (e.target.name === 'rest-duration') return;
    dirty = true; progress(); status('Cambios pendientes: pulsa Guardar avance.');
  };
  $('#discard-session').onclick = async () => {
    if (!(await confirmDelete())) return;
    try {
      await api('/training-sessions/' + active.id, {method:'DELETE', headers:{'If-Match':String(active.version)}});
      resetGuided(); location.hash = 'routine';
    } catch (e) {toast(e.message);}
  };
  document.querySelectorAll('[data-save-series]').forEach(b => b.onclick = () => save().then(() => toast('Avance de las series guardado')).catch(e => toast(e.message)));
  $('#save-session').onclick = () => save().catch(e => toast(e.message));
  const rest = seconds => {
    if (seriesTimer) {toast('Detén el cronómetro de la serie antes de descansar.'); return;}
    startRest(seconds, active.data.exercises[exerciseIndex].name);
  };
  $('#start-rest').onclick = () => {
    const control = $('[name="rest-duration"]');
    if (control.reportValidity()) rest(Number(control.value));
  };
  document.querySelectorAll('[data-rest]').forEach(b => b.onclick = () => rest(Number(b.dataset.rest)));
  document.querySelectorAll('[data-time-series]').forEach(b => b.onclick = () => {
    if (seriesTimer && seriesTimer.button !== b) {toast('Detén el cronómetro de la otra serie primero.'); return;}
    if (!seriesTimer) {seriesTimer = {button:b, start:Date.now()}; b.textContent = 'Detener serie';}
    else {
      b.closest('[data-set]').querySelector('[name="duration_seconds"]').value = Math.min(86400, Math.max(1, Math.round((Date.now()-seriesTimer.start)/1000)));
      seriesTimer = null; b.textContent = 'Medir serie'; dirty = true; progress(); status('Tiempo registrado. Guarda tu avance.');
    }
  });
  const update = () => {
    const seconds = Math.max(0, Math.floor((Date.now()-new Date(active.created_at).getTime())/1000));
    $('#session-clock').textContent = `${Math.floor(seconds/60)}:${String(seconds%60).padStart(2,'0')}`;
    if (seriesTimer) seriesTimer.button.textContent = `Detener serie · ${Math.floor((Date.now()-seriesTimer.start)/1000)} s`;
  };
  update(); tick = setInterval(update,1000);
  $('#guided-session').onsubmit = async e => {
    e.preventDefault();
    if (exerciseIndex < sections.length) {await save().catch(error => toast(error.message)); return;}
    if (seriesTimer) {toast('Detén el cronómetro de la serie antes de finalizar.'); return;}
    try {
      await save();
      $('#guided-session').querySelectorAll('input,button').forEach(c => c.disabled = true);
      await api('/training-sessions/' + active.id + '/finish', {method:'POST',headers:{'If-Match':String(active.version)}});
      dirty = false; clearInterval(tick); active = null;
      toast('Entrenamiento guardado en el historial'); location.hash = 'workouts';
    } catch(error) {toast(error.message); $('#guided-session')?.querySelectorAll('input,button').forEach(c => c.disabled = false);}
  };
}
