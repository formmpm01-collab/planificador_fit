import {workoutHistoryCard} from './training-history.js';
import {
  esc
} from './forms.js';
import {
  dayActions
} from './guided.js';
import {
  titles
} from './navigation.js';
import {
  number,
  dateLabel,
  hour
} from './ui.js';

function recordCard(kind, r) {
  if (kind === 'shopping')
  return `<article class="record-card shopping-item-row"><div><h3>${esc(r.title)}</h3><span>${number(r.quantity)} ${esc(r.unit)} · ${esc(r.category)}</span></div><button class="btn btn-primary btn-sm" data-purchase="${r.id}" aria-label="Marcar ${esc(r.title)} como comprado">✓ Comprado</button><details class="item-options"><summary>Opciones</summary><button class="text-button" data-edit="${r.id}">Editar</button><button class="text-button" data-favorite="${r.id}" aria-label="Guardar ${esc(r.title)} como favorito">☆ Favorito</button><button class="text-button" data-delete="${r.id}" aria-label="Eliminar ${esc(r.title)}">Eliminar</button></details></article>`;
  let details = '';
  if (kind === 'workouts') details =
    `<p class="muted">${r.duration_minutes == null ? 'Sin duración' : r.duration_minutes + ' min'} · Esfuerzo ${r.effort ?? '—'}/10 · ${number(r.volume_kg)} kg de volumen</p><ul class="detail-list">${r.exercises.map(e=>`<li><strong>${esc(e.name)}</strong> <button class="text-button" data-exercise-history="${esc(e.name)}">Ver evolución</button>${e.muscle ? ' · ' + esc(e.muscle) : ''}${e.target ? '<br>Objetivo: ' + esc(e.target) : ''}<br>${e.set_details?.length ? e.set_details.map((s,i)=>`<span class="set-badge">S${i+1}: ${s.weight_kg == null ? '—' : number(s.weight_kg)} kg × ${s.reps ?? '—'}${s.duration_seconds != null ? ' · ' + s.duration_seconds + ' s' : ''}${s.reps == null && s.duration_seconds == null ? ' · pendiente' : ''}</span>`).join(' ') : e.sets + ' × ' + e.reps + ' · ' + number(e.weight_kg) + ' kg'}</li>`).join('')}</ul>`;
  if (kind === 'workouts') return workoutHistoryCard(r, details);
  if (kind === 'nutrition') details =
    `<p>${number(r.totals.calories)} kcal <span class="tag">${r.estimated?'Estimación editable':'Registro manual'}</span></p><p class="muted">P ${number(r.totals.protein)} g · C ${number(r.totals.carbs)} g · G ${number(r.totals.fat)} g</p><ul class="detail-list">${r.items.map(i=>`<li>${esc(i.name)} · ${number(i.grams)} g</li>`).join('')}</ul>`;
  if (['foods', 'nutrition/goals'].includes(kind)) details =
    `<p>${number(r.calories)} kcal ${kind==='foods'?'/ 100 g':'al día'}</p><p class="muted">Proteínas ${number(r.protein)} g · Carbohidratos ${number(r.carbs)} g · Grasas ${number(r.fat)} g</p>`;
  if (kind === 'tasks') details =
    `<p><span class="tag ${r.priority==='high'?'orange':''}">Prioridad ${{high:'alta',medium:'media',low:'baja'}[r.priority]}</span> <span class="tag purple">${{pending:'Pendiente',in_progress:'En curso',done:'Completada'}[r.status]}</span></p>`;
  if (kind === 'shopping') details =
    `<p>${number(r.quantity)} ${esc(r.unit)} <span class="tag">${esc(r.category)}</span> · ${esc(r.supermarket || 'Sin supermercado')}</p>`;
  if (kind === 'reminders') details =
    `<p>${dateLabel(r.remind_at)} · ${hour(r.remind_at)} <span class="tag">${{none:'Una vez',daily:'Cada día',weekly:'Cada semana'}[r.repeat]}</span> <span class="tag">${r.enabled ? 'Activo' : 'Pausado'}</span></p><p class="field-help">Aviso local mientras FitLife está abierto.</p>`;
  if (kind === 'progress') details =
    `<p>${number(r.weight_kg)} kg${r.waist_cm?' · Cintura '+number(r.waist_cm)+' cm':''}${r.body_fat_percent?' · Grasa '+number(r.body_fat_percent)+'%':''}</p>`;
  if (['routine', 'diet'].includes(kind)) details =
    `<p><span class="tag ${r.active?'':'orange'}">${r.active?'Activo':'Borrador'}</span> <span class="muted">v${r.version}</span></p>` +
    r.days.map(d =>
      `<details class="mt-2"><summary>${['','Lunes','Martes','Miércoles','Jueves','Viernes','Sábado','Domingo'][d.day]} · ${kind==='routine'?d.exercises.length+' ejercicios':d.meals.length+' comidas'}</summary><ul class="detail-list">${(kind==='routine'?d.exercises.map(e=>`${e.name} · ${e.sets} × ${e.reps}`):d.meals.map(m=>`${m.title}: ${m.items.map(i=>i.name+' ('+i.grams+' g)').join(', ')}`)).map(t=>`<li>${esc(t)}</li>`).join('')}</ul>${kind==='diet'?`<small>${number(r.daily_totals.find(t=>t.day===d.day)?.calories)} kcal en este día</small>`:''}</details><div class="record-actions">${dayActions(kind,r,d)}</div>`
      ).join('');
  if (kind === 'limitations') details = `<span class="tag">${r.active?'Activa':'Archivada'}</span>`;
  if (kind === 'food-preferences') details =
    `<span class="tag">${{allergy:'Alergia',intolerance:'Intolerancia',preference:'Preferencia',avoid:'Evitar'}[r.kind]}</span>`;
  return `<article class="record-card"><div class="record-top"><span class="eyebrow">${esc(titles[kind])}</span><small>${dateLabel(kind === 'workouts' ? r.occurred_at : r.occurred_at || r.date || r.due_date || r.week_start || r.created_at)}</small></div><h3>${esc(r.title || r.name || (kind==='progress'?'Registro corporal':'Objetivo nutricional'))}</h3>${['workouts','nutrition'].includes(kind)?`<details class="record-details"><summary>Ver ${kind==='workouts'?'ejercicios y series':'alimentos y nutrientes'}</summary>${details}</details>`:details}${r.notes?`<p class="muted mt-3">${esc(r.notes)}</p>`:''}<div class="record-actions">${kind==='tasks'&&r.status!=='done'?`<button class="btn btn-light btn-sm" data-complete="${r.id}">✓ Completar</button>`:''}${kind==='shopping'?`<button class="btn btn-primary btn-sm" data-purchase="${r.id}">✓ Comprado</button>`:''}<button class="btn btn-light btn-sm" data-edit="${r.id}">Editar</button>${kind==='nutrition'?`<button class="btn btn-light btn-sm" data-repeat-meal="${r.id}">Repetir comida</button>`:''}${['workouts','nutrition','shopping'].includes(kind) ? `<button class="text-button" data-favorite="${r.id}" aria-label="Guardar ${esc(r.title)} como favorito">☆ Favorito</button>` : ''}<button class="text-button" data-delete="${r.id}" aria-label="Eliminar ${esc(r.title || r.name || 'registro')}">Eliminar</button></div></article>`;
}

function createLabel(kind) {
  return {
    workouts: 'Registrar entrenamiento',
    routine: 'Crear rutina',
    nutrition: 'Registrar comida',
    diet: 'Crear plan semanal',
    tasks: 'Crear tarea',
    shopping: 'Añadir artículo',
    reminders: 'Crear recordatorio',
    progress: 'Registrar medidas',
    foods: 'Añadir alimento',
    'nutrition/goals': 'Definir objetivos',
    'food-preferences': 'Añadir preferencia',
    limitations: 'Añadir limitación'
  } [kind] || 'Añadir registro';
}
export {
  recordCard,
  createLabel
};
