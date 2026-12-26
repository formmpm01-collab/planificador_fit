import {
  api,
  session
} from './api.js';
export const esc = value => String(value ?? '').replace(/[&<>"']/g, char => ({
  '&': '&amp;',
  '<': '&lt;',
  '>': '&gt;',
  '"': '&quot;',
  "'": '&#39;'
} [char]));
let seq = 0;
export function field(label, name, value = '', type = 'text', options = {}) {
  const id = 'field-' + seq++;
  const common = `id="${id}" name="${esc(name)}" ${options.required === false ? '' : 'required'}`;
  let control;
  if (type === 'textarea') control = `<textarea class="form-control" ${common} rows="3" maxlength="5000">${esc(value)}</textarea>`;
  else if (type === 'select') control = `<select class="form-select" ${common}>${options.items.map(([v,t]) => `<option value="${esc(v)}" ${String(v) === String(value) ? 'selected' : ''}>${esc(t)}</option>`).join('')}</select>`;
  else if (type === 'checkbox') return `<label class="check-line" for="${id}"><input id="${id}" name="${esc(name)}" type="checkbox" ${value ? 'checked' : ''}>${esc(label)}</label>`;
  else control = `<input class="form-control" ${common} type="${type}" value="${esc(value)}" ${type === 'number' ? `step="${options.step || 'any'}" min="${options.min ?? 0}" max="${options.max ?? 100000}"` : ''} ${type === 'text' ? 'maxlength="160"' : ''}>`;
  return `<div><label class="form-label" for="${id}">${esc(label)}</label>${control}${options.help ? `<p class="field-help">${esc(options.help)}</p>` : ''}</div>`;
}
export function dateToday() {
  return new Intl.DateTimeFormat('en-CA', {
    timeZone: session()?.timezone || 'Europe/Madrid',
    year: 'numeric',
    month: '2-digit',
    day: '2-digit'
  }).format(new Date());
}
export function localDateTime(iso) {
  const d = iso ? new Date(iso) : new Date();
  const parts = new Intl.DateTimeFormat('sv-SE', {
    timeZone: session()?.timezone || 'Europe/Madrid',
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    hourCycle: 'h23'
  }).format(d);
  return parts.replace(' ', 'T');
}
export function toISO(value) {
  // Resolve the entered wall clock in the profile timezone, independent of the browser timezone.
  const target = Date.parse(value + ':00Z');
  let guess = target;
  for (let i = 0; i < 4; i++) {
    const wall = Date.parse(localDateTime(new Date(guess).toISOString()) + ':00Z');
    guess += target - wall;
  }
  if (localDateTime(new Date(guess).toISOString()) !== value) throw new Error('Esa hora no existe por el cambio de horario. Elige otra hora.');
  return new Date(guess).toISOString();
}
const num = (root, name) => Number(root.querySelector(`[name="${name}"]`).value);
const val = (root, name) => root.querySelector(`[name="${name}"]`)?.value || '';

function isBlankIngredient(row) {
  const defaults = {name: '', grams: '100', calories: '0', protein: '0', carbs: '0', fat: '0'};
  return [...row.querySelectorAll('input')].every(input => {
    if (input.type === 'checkbox') return !input.checked && !input.defaultChecked;
    return !input.validity.badInput && input.value === input.defaultValue && input.value === defaults[input.name];
  });
}

function ingredientRow(item = {}) {
  const box = document.createElement('div');
  box.className = 'repeat-row ingredient-row';
  box.innerHTML = `<div class="repeat-row-head"><strong>Alimento · valores por 100 g</strong><button type="button" class="text-button remove-row">Quitar</button></div><div class="field-grid">${field('Alimento','name',item.name)}${field('Cantidad (g)','grams',item.grams ?? 100,'number',{min:.1})}${field('Calorías (kcal)','calories',item.calories ?? 0,'number')}${field('Proteínas (g)','protein',item.protein ?? 0,'number')}${field('Carbohidratos (g)','carbs',item.carbs ?? 0,'number')}${field('Grasas (g)','fat',item.fat ?? 0,'number')}</div>${field('Valores estimados','estimated',item.estimated,'checkbox')}`;
  box.querySelector('.remove-row').onclick = () => box.remove();
  return box;
}

function exerciseRow(item = {}) {
  const box = document.createElement('div');
  box.className = 'repeat-row exercise-row';
  box.innerHTML = `<div class="repeat-row-head"><strong>Ejercicio</strong><button type="button" class="text-button remove-row">Quitar</button></div>${field('Nombre','name',item.name)}<div class="field-grid">${field('Grupo muscular','muscle',item.muscle || '', 'text', {required:false})}${field('Objetivo (por ejemplo, 3 × 8-12)','target',item.target || '', 'text', {required:false})}</div>${field('Registrar peso y repeticiones por serie','detailed',Boolean(item.set_details?.length),'checkbox')}<div class="field-grid exercise-summary-fields">${field('Series','sets',item.sets ?? 3,'number',{min:1,step:1,max:100})}${field('Repeticiones','reps',item.reps ?? 10,'number',{step:1,max:1000})}${field('Carga (kg)','weight_kg',item.weight_kg ?? 0,'number')}</div><div class="exercise-series" hidden><div class="exercise-set-list"></div><button type="button" class="btn btn-light btn-sm add-set">+ Añadir serie</button><p class="field-help">Deja vacío lo que todavía no sepas. Solo las series con peso y repeticiones suman volumen.</p></div>${field('Descanso (s)','rest_seconds',item.rest_seconds ?? 60,'number',{step:1,max:3600})}${field('Notas','notes',item.notes,'text',{required:false})}`;
  box.querySelector('.remove-row').onclick = () => box.remove();
  const list = box.querySelector('.exercise-set-list');
  const renumber = () => [...list.children].forEach((row, i) => {
    row.querySelector('legend').textContent = 'Serie ' + (i + 1);
    row.querySelector('.remove-set').disabled = list.children.length <= 1;
  });
  const add = (entry = {}) => {
    if (list.children.length >= 100) return;
    const row = document.createElement('fieldset');
    row.className = 'exercise-set';
    row.innerHTML = `<legend></legend><div class="field-grid">${field('Peso (kg)', 'set_weight', entry.weight_kg ?? '', 'number', {required:false})}${field('Tiempo de la serie (s)', 'set_time', entry.duration_seconds ?? '', 'number', {required:false,step:1,max:86400})}${field('Repeticiones de la serie', 'set_reps', entry.reps ?? '', 'number', {required:false,step:1,max:1000})}</div><button type="button" class="text-button remove-set">Quitar serie</button>`;
    row.querySelector('.remove-set').onclick = () => { row.remove(); renumber(); };
    list.append(row);
    renumber();
  };
  (item.set_details || []).forEach(add);
  const update = () => {
    const detailed = box.querySelector('[name="detailed"]').checked;
    const summary = box.querySelector('.exercise-summary-fields');
    summary.hidden = detailed;
    summary.querySelectorAll('input').forEach(input => { input.disabled = detailed; });
    box.querySelector('.exercise-series').hidden = !detailed;
    list.querySelectorAll('input').forEach(input => { input.disabled = !detailed; });
    if (detailed && !list.children.length) {
      const count = Math.min(100, Math.max(1, num(box, 'sets')));
      for (let i = 0; i < count; i++) add({weight_kg: num(box, 'weight_kg'), reps: num(box, 'reps')});
    }
  };
  box.querySelector('[name="detailed"]').onchange = update;
  box.querySelector('.add-set').onclick = () => add();
  update();
  return box;
}

function repeat(container, type, items = []) {
  const list = document.createElement('div');
  list.className = type + '-list';
  container.append(list);
  const button = document.createElement('button');
  button.type = 'button';
  button.className = 'btn btn-sm btn-light';
  button.textContent = type === 'ingredient' ? '+ Añadir alimento' : '+ Añadir ejercicio';
  container.append(button);
  const creator = type === 'ingredient' ? ingredientRow : exerciseRow;
  button.onclick = () => list.append(creator());
  (items.length ? items : [{}]).forEach(item => list.append(creator(item)));
}

function readIngredients(root) {
  return [...root.querySelectorAll('.ingredient-row')].map(r => ({
    name: val(r, 'name'),
    grams: num(r, 'grams'),
    calories: num(r, 'calories'),
    protein: num(r, 'protein'),
    carbs: num(r, 'carbs'),
    fat: num(r, 'fat'),
    estimated: r.querySelector('[name="estimated"]').checked
  }));
}

function readExercises(root) {
  return [...root.querySelectorAll('.exercise-row')].map(r => ({
    name: val(r, 'name'),
    sets: num(r, 'sets'),
    reps: num(r, 'reps'),
    weight_kg: num(r, 'weight_kg'),
    rest_seconds: num(r, 'rest_seconds'),
    notes: val(r, 'notes'),
    muscle: val(r, 'muscle'),
    target: val(r, 'target'),
    set_details: r.querySelector('[name="detailed"]').checked ? [...r.querySelectorAll('.exercise-set')].map(entry => ({
      duration_seconds: val(entry, 'set_time') === '' ? null : num(entry, 'set_time'),
      weight_kg: val(entry, 'set_weight') === '' ? null : num(entry, 'set_weight'),
      reps: val(entry, 'set_reps') === '' ? null : num(entry, 'set_reps')
    })) : []
  }));
}

function planDay(kind, day = {}) {
  const box = document.createElement('section');
  box.className = 'repeat-row plan-day';
  box.innerHTML = `<div class="repeat-row-head"><strong>Día del plan</strong><button type="button" class="text-button remove-day">Quitar día</button></div>${field('Día','day',day.day ?? 1,'select',{items:[[1,'Lunes'],[2,'Martes'],[3,'Miércoles'],[4,'Jueves'],[5,'Viernes'],[6,'Sábado'],[7,'Domingo']]})}<div class="day-content"></div>`;
  box.querySelector('.remove-day').onclick = () => box.remove();
  const content = box.querySelector('.day-content');
  if (kind === 'routine') repeat(content, 'exercise', day.exercises);
  else {
    const meals = document.createElement('div');
    meals.className = 'plan-meals';
    content.append(meals);
    const addMeal = (meal = {}) => {
      const m = document.createElement('div');
      m.className = 'plan-meal form-section';
      m.innerHTML = field('Comida', 'meal_title', meal.title || 'Desayuno') + '<div class="meal-items"></div><button type="button" class="text-button remove-meal">Quitar comida</button>';
      repeat(m.querySelector('.meal-items'), 'ingredient', meal.items);
      m.querySelector('.remove-meal').onclick = () => m.remove();
      meals.append(m);
    };
    (day.meals || [{}]).forEach(addMeal);
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'btn btn-light btn-sm mt-3';
    btn.textContent = '+ Añadir comida';
    btn.onclick = () => addMeal();
    content.append(btn);
  }
  return box;
}
export async function resourceForm(root, kind, record = {}) {
  const r = record;
  const text = (label, name, value, type = 'text', opt = {}) => field(label, name, value, type, opt);
  let html = '';
  if (!['progress', 'nutrition/goals', 'foods'].includes(kind)) html += text('Título', 'title', r.title);
  if (['workouts', 'nutrition'].includes(kind)) html += text('Fecha y hora', 'occurred_at', kind === 'workouts' && r.id && !r.occurred_at ? '' : localDateTime(r.occurred_at), 'datetime-local', {
    required: kind !== 'workouts', help: `Zona horaria: ${session().timezone}${kind === 'workouts' ? '. Puedes dejarla vacía si desconoces la fecha.' : ''}`
  });
  if (kind === 'workouts') html += `<div class="field-grid">${text('Duración (min)','duration_minutes',r.id ? r.duration_minutes ?? '' : 45,'number',{required:false,min:1,step:1,max:1440})}${text('Esfuerzo (1–10)','effort',r.effort ?? '', 'number',{required:false,min:1,step:1,max:10})}</div><div id="exercises" class="form-section"></div>`;
  if (kind === 'nutrition') html += '<div id="ingredients" class="form-section"></div>';
  if (['foods', 'nutrition/goals'].includes(kind)) {
    html += kind === 'foods' ? text('Alimento', 'name', r.name) : text('Objetivos desde', 'date', r.date || dateToday(), 'date');
    html += `<p class="field-help">${kind==='foods'?'Valores por 100 gramos':'Objetivos diarios; se aplican hasta que definas otros nuevos'}</p><div class="field-grid">${[['Calorías (kcal)','calories',2000],['Proteínas (g)','protein',120],['Carbohidratos (g)','carbs',240],['Grasas (g)','fat',65]].map(([label,name,value])=>text(label,name,r[name] ?? (kind==='foods'?0:value),'number')).join('')}</div>`;
    if (kind === 'foods') html += text('Valores estimados', 'estimated', r.estimated, 'checkbox');
  }
  if (kind === 'progress') html += text('Fecha', 'date', r.date || dateToday(), 'date') + text('Peso (kg)', 'weight_kg', r.weight_kg || '', 'number', {
    min: 1,
    max: 500
  }) + `<div class="field-grid">${text('Cintura (cm)','waist_cm',r.waist_cm ?? '','number',{required:false,max:400})}${text('Grasa corporal (%)','body_fat_percent',r.body_fat_percent ?? '','number',{required:false,max:99})}</div>`;
  if (kind === 'tasks') html += `<div class="field-grid">${text('Prioridad','priority',r.priority || 'medium','select',{items:[['low','Baja'],['medium','Media'],['high','Alta']]})}${text('Estado','status',r.status || 'pending','select',{items:[['pending','Pendiente'],['in_progress','En curso'],['done','Completada']]})}</div>${text('Fecha límite','due_date',r.due_date || '','date',{required:false})}`;
  if (kind === 'shopping') html += `<div class="field-grid">${text('Cantidad','quantity',r.quantity ?? 1,'number',{min:.01})}${text('Unidad','unit',r.unit || 'ud','text')}</div>${text('Categoría','category',r.category || 'Otros','text')}${text('Supermercado (opcional)','supermarket',r.supermarket || '', 'text', {required:false,maxlength:120})}`;
  if (kind === 'reminders') html += text('Cuándo avisar', 'remind_at', localDateTime(r.remind_at), 'datetime-local', {help: `Zona horaria: ${session().timezone}`}) + text('Repetición', 'repeat', r.repeat || 'none', 'select', {items: [['none', 'Una vez'], ['daily', 'Cada día'], ['weekly', 'Cada semana']]}) + text('Recordatorio activo', 'enabled', r.enabled ?? true, 'checkbox') + '<p class="field-help">Los avisos se muestran mientras FitLife esté abierto. Activa las notificaciones en Ajustes para recibirlos también fuera de la pestaña.</p>';
  if (['routine', 'diet'].includes(kind)) html += text('Lunes de la semana', 'week_start', r.week_start || dateToday(), 'date') + text('Activar plan', 'active', r.active, 'checkbox') + '<div id="plan-days"></div><button type="button" id="add-day" class="btn btn-light btn-sm mt-3">+ Añadir día</button>';
  if (kind === 'limitations') html += text('Limitación activa', 'active', r.active ?? true, 'checkbox');
  if (kind === 'food-preferences') html += text('Tipo', 'kind', r.kind || 'preference', 'select', {
    items: [
      ['preference', 'Preferencia'],
      ['intolerance', 'Intolerancia'],
      ['allergy', 'Alergia'],
      ['avoid', 'Evitar']
    ]
  });
  if (kind === 'calendar') {
    html += text('Todo el día', 'all_day', Boolean(r.start_date), 'checkbox') + `<div id="timed-fields" class="field-grid">${text('Inicio','start_at',localDateTime(r.start_at),'datetime-local')}${text('Fin','end_at',localDateTime(r.end_at || new Date(Date.now()+3600000).toISOString()),'datetime-local')}</div><div id="date-fields" class="field-grid">${text('Primer día','start_date',r.start_date || dateToday(),'date')}${text('Día final (no incluido)','end_date',r.end_date || dateToday(),'date')}</div>` + text('Lugar', 'location', r.location || '', 'text', {
      required: false
    }) + text('Repetición', 'repeat', r.recurrence?.[0]?.includes('FREQ=DAILY') ? 'daily' : r.recurrence?.length ? 'weekly' : 'none', 'select', {
      items: [
        ['none', 'No se repite'],
        ['daily', 'Cada día'],
        ['weekly', 'Cada semana']
      ]
    }) + text('Hasta (opcional)', 'until', '', 'date', {
      required: false
    }) + '<div id="calendar-options"></div>';
  }
  if (!['progress', 'foods', 'nutrition/goals', 'reminders'].includes(kind)) html += text('Notas', 'notes', r.notes || '', 'textarea', {
    required: false
  });
  root.innerHTML = html;
  if (kind === 'workouts') {
    repeat(root.querySelector('#exercises'), 'exercise', r.exercises);
    const routines = await api('/routine');
    const target = document.createElement('div');
    target.innerHTML = field('Rutina asociada', 'routine_id', r.routine_id || '', 'select', {
      required: false,
      items: [
        ['', 'Sin rutina'], ...routines.items.map(x => [x.id, x.title])
      ]
    });
    root.append(target);
  }
  if (kind === 'nutrition') {
    repeat(root.querySelector('#ingredients'), 'ingredient', r.items);
    const foods = await api('/foods');
    if (foods.items.length) {
      const chooser = document.createElement('div');
      chooser.innerHTML = field('Añadir de mis alimentos', 'food_choice', '', 'select', {
        required: false,
        items: [
          ['', 'Selecciona un alimento'], ...foods.items.map(f => [f.id, f.name])
        ]
      });
      chooser.querySelector('select').onchange = e => {
        const f = foods.items.find(f => f.id === e.target.value);
        if (!f) return;
        const list = root.querySelector('.ingredient-list');
        const blank = [...list.children].find(isBlankIngredient);
        const added = ingredientRow(f);
        if (blank) blank.replaceWith(added);
        else list.append(added);
        const grams = added.querySelector('[name="grams"]');
        grams.focus();
        grams.select();
        e.target.value = '';
      };
      root.querySelector('#ingredients').prepend(chooser);
    }
  }
  if (['routine', 'diet'].includes(kind)) {
    const days = root.querySelector('#plan-days');
    (r.days || [{
      day: 1
    }]).forEach(d => days.append(planDay(kind, d)));
    root.querySelector('#add-day').onclick = () => {
      if (days.children.length < 7) days.append(planDay(kind, {
        day: days.children.length + 1
      }));
    };
  }
  if (kind === 'calendar') {
    const update = () => {
      const all = root.querySelector('[name="all_day"]').checked;
      for (const [id, hidden] of [
          ['timed-fields', all],
          ['date-fields', !all]
        ]) {
        const el = root.querySelector('#' + id);
        el.hidden = hidden;
        el.querySelectorAll('input').forEach(i => {
          i.disabled = hidden;
          i.required = !hidden;
        });
      }
    };
    root.querySelector('[name="all_day"]').onchange = update;
    update();
    root.querySelector('#calendar-options').innerHTML = '<p class="field-help">Tus eventos son privados y solo están disponibles en tu agenda personal.</p>';
    if (r.recurrence?.length) {
      root.querySelector('[name="repeat"]').disabled = true;
      root.querySelector('[name="until"]').disabled = true;
    }
  }
}
export function readResource(root, kind, original = {}) {
  let body = {};
  const get = n => val(root, n);
  const number = n => num(root, n);
  if (!['progress', 'foods', 'nutrition/goals'].includes(kind)) body.title = get('title');
  if (['workouts', 'nutrition'].includes(kind)) body.occurred_at = get('occurred_at') ? toISO(get('occurred_at')) : null;
  if (kind === 'workouts') Object.assign(body, {
    duration_minutes: get('duration_minutes') ? number('duration_minutes') : null,
    effort: get('effort') ? number('effort') : null,
    exercises: readExercises(root),
    routine_id: get('routine_id') || null
  });
  if (kind === 'nutrition') {
    body.items = readIngredients(root);
    body.estimated = body.items.some(i => i.estimated);
  }
  if (['foods', 'nutrition/goals'].includes(kind)) {
    for (const n of ['calories', 'protein', 'carbs', 'fat']) body[n] = number(n);
    if (kind === 'foods') {
      body.name = get('name');
      body.estimated = root.querySelector('[name="estimated"]').checked;
    } else body.date = get('date');
  }
  if (kind === 'progress') body = {
    date: get('date'),
    weight_kg: number('weight_kg'),
    waist_cm: get('waist_cm') ? number('waist_cm') : null,
    body_fat_percent: get('body_fat_percent') ? number('body_fat_percent') : null
  };
  if (kind === 'tasks') Object.assign(body, {
    priority: get('priority'),
    status: get('status'),
    due_date: get('due_date') || null
  });
  if (kind === 'shopping') Object.assign(body, {
    supermarket: get('supermarket'),
    quantity: number('quantity'),
    unit: get('unit'),
    category: get('category')
  });
  if (kind === 'reminders') Object.assign(body, {remind_at: toISO(get('remind_at')), repeat: get('repeat'), enabled: root.querySelector('[name="enabled"]').checked});
  if (['routine', 'diet'].includes(kind)) {
    body.week_start = get('week_start');
    body.active = root.querySelector('[name="active"]').checked;
    body.days = [...root.querySelectorAll('.plan-day')].map(d => kind === 'routine' ? {
      day: num(d, 'day'),
      exercises: readExercises(d)
    } : {
      day: num(d, 'day'),
      meals: [...d.querySelectorAll('.plan-meal')].map(m => ({
        title: val(m, 'meal_title'),
        items: readIngredients(m)
      }))
    });
  }
  if (kind === 'limitations') body.active = root.querySelector('[name="active"]').checked;
  if (kind === 'food-preferences') body.kind = get('kind');
  if (kind === 'calendar') {
    const all = root.querySelector('[name="all_day"]').checked;
    Object.assign(body, {
      start_at: all ? null : toISO(get('start_at')),
      end_at: all ? null : toISO(get('end_at')),
      start_date: all ? get('start_date') : null,
      end_date: all ? get('end_date') : null,
      timezone: original.timezone || session().timezone,
      location: get('location'),
      recurrence: []
    });
    if (original.recurrence?.length) body.recurrence = original.recurrence;
    else if (get('repeat') !== 'none') {
      let rule = 'RRULE:FREQ=' + get('repeat').toUpperCase();
      if (get('until')) rule += ';UNTIL=' + get('until').replaceAll('-', '') + (all ? '' : 'T235959Z');
      body.recurrence = [rule];
    }
  }
  if (!['progress', 'foods', 'nutrition/goals', 'reminders'].includes(kind)) body.notes = get('notes');
  return body;
}
