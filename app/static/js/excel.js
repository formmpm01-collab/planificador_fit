import {api} from './api.js';
import {esc, field, dateToday} from './forms.js';

const $ = selector => document.querySelector(selector);
const dayNames = ['', 'Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado', 'Domingo'];

export function excelImportCard(kind) {
  const plan = ['nutrition', 'diet'].includes(kind) ? 'diet' : ['workouts', 'routine'].includes(kind) ? 'routine' : null;
  if (!plan) return '';
  return `<section class="panel excel-card" aria-label="Importar ${plan === 'diet' ? 'dieta' : 'rutina'} desde Excel">
    <div><span class="eyebrow">TUS PLANES, SIN COPIAR A MANO</span><h2>Tu ${plan === 'diet' ? 'dieta' : 'rutina'}, desde Excel</h2>
    <p class="muted">Descarga la plantilla, rellénala con tu plan y súbela. Podrás revisarlo antes de guardar.</p>
    <ol class="excel-steps"><li>Descarga</li><li>Rellena</li><li>Sube y revisa</li></ol></div>
    <div class="excel-actions"><button class="btn btn-light" data-excel-template="${plan}">Descargar plantilla</button>
    <button class="btn btn-primary" data-excel-import="${plan}">Subir Excel</button></div></section>`;
}

async function downloadTemplate(kind, button) {
  button.disabled = true;
  try {
    const blob = await api(`/imports/${kind}/template`, {blob: true});
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `${kind === 'diet' ? 'dieta' : kind === 'workouts' ? 'series' : 'rutina'}-fitlife.xlsx`;
    document.body.append(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  } finally {
    button.disabled = false;
  }
}

export function bindExcelImports(onImported, notify) {
  document.querySelectorAll('[data-excel-template]').forEach(button => {
    button.onclick = () => downloadTemplate(button.dataset.excelTemplate, button).catch(error => notify(error.message));
  });
  document.querySelectorAll('[data-excel-import]').forEach(button => {
    button.onclick = () => importExcel(button.dataset.excelImport, onImported, notify);
  });
}

function previewHTML(result, isDiet) {
  if (!result.valid) return `<p class="error-text">Corrige estas filas en el Excel y vuelve a subirlo. No se ha guardado ningún dato.</p><ul class="detail-list">${result.errors.map(error => `<li>${error.sheet ? esc(error.sheet) + ', ' : ''}fila ${error.row}: ${esc(error.message)}</li>`).join('')}</ul>`;
  if (result.format === 'workout_log') {
    const undated = result.sessions.filter(session => !session.date).length;
    const dates = undated === 1 ? '1 sesión sin fecha: conservará ese estado hasta que indiques su fecha.' : undated ? `${undated} sesiones sin fecha: conservarán ese estado hasta que indiques sus fechas.` : 'Todas las sesiones incluyen fecha.';
    return `<p class="tag">✓ ${result.days.length} ${result.days.length === 1 ? 'día' : 'días'} de rutina · ${result.sessions.length} ${result.sessions.length === 1 ? 'sesión registrada' : 'sesiones registradas'}</p>
      <p class="field-help">${dates} No se inventan duraciones ni se cuentan sesiones vacías. Las fórmulas de resumen se ignoran.</p>
      <h4>Distribución de la rutina</h4><div class="field-grid">${result.days.map(day => field('Día ' + day.day + ' del Excel', 'import-day-' + day.day, day.day, 'select', {items: dayNames.slice(1).map((name, i) => [i + 1, name])})).join('')}</div>
      <p class="field-help">Elige en qué día de la semana harás cada bloque. Esta distribución no cambia las fechas del histórico.</p>
      <div class="excel-session-list">${result.sessions.map(session => `<details><summary>${esc(session.sheet)} · Sesión ${session.session} · ${session.date ? esc(session.date) : 'Sin fecha'}</summary><ul class="detail-list">${session.exercises.map(exercise => `<li><strong>${esc(exercise.name)}</strong><br>${exercise.set_details.map((entry, i) => `S${i + 1}: ${entry.weight_kg ?? '—'} kg × ${entry.reps ?? '—'} reps`).join(' · ')}</li>`).join('')}</ul></details>`).join('')}</div>
      ${result.warnings.length ? `<details class="mt-3"><summary>${result.warnings.length} series incompletas: revisar</summary><ul class="detail-list">${result.warnings.map(warning => `<li>${esc(warning.sheet)}, fila ${warning.row}: ${esc(warning.message)}</li>`).join('')}</ul></details>` : ''}
      <p class="field-help">Se guardarán una rutina como borrador y las sesiones del histórico con sus series individuales.</p>`;
  }
  return `<p class="tag">✓ ${result.rows} filas válidas · ${result.days.length} días</p><ul class="detail-list">${result.days.map(day => {
    const items = isDiet ? day.meals.map(meal => `${esc(meal.title)}: ${meal.items.map(item => `${esc(item.name)} (${item.grams} g)`).join(', ')}`).join('; ') : day.exercises.map(exercise => `${esc(exercise.name)} · ${exercise.sets} × ${exercise.reps} · ${exercise.weight_kg} kg`).join('; ');
    const calories = isDiet ? day.meals.reduce((total, meal) => total + meal.items.reduce((sum, item) => sum + item.grams * item.calories / 100, 0), 0) : null;
    return `<li><strong>${dayNames[day.day]}${isDiet ? ` · ${new Intl.NumberFormat('es-ES', {maximumFractionDigits: 1}).format(calories)} kcal` : ''}</strong><br>${items}</li>`;
  }).join('')}</ul><p class="field-help">Se guardará como borrador. Después podrás editarlo y activarlo desde su tarjeta.</p>`;
}

function importExcel(kind, onImported, notify) {
  const dialog = $('#editor');
  const form = $('#editor-form');
  const submit = form.querySelector('[type="submit"]');
  const isDiet = kind === 'diet';
  const monday = new Date(dateToday() + 'T12:00:00Z');
  monday.setUTCDate(monday.getUTCDate() - (monday.getUTCDay() + 6) % 7);
  $('#editor-title').textContent = isDiet ? 'Importar tu dieta' : 'Importar tu rutina';
  $('#editor-error').textContent = '';
  $('#editor-fields').innerHTML = `<div class="excel-guide"><h3>1. Descarga y rellena</h3>
    <p>${isDiet ? 'Reemplaza los ejemplos de la hoja Dieta por tu plan. Conserva las columnas; la hoja Instrucciones explica cada una.' : 'Usa la plantilla sencilla para planificar o la plantilla por series para registrar cada sesión. También puedes subir tu propio libro con ese formato.'}</p>
    <div class="heading-actions"><button type="button" class="btn btn-light btn-sm" id="download-template">Descargar plantilla</button>${isDiet ? '' : '<button type="button" class="btn btn-light btn-sm" id="download-series-template">Descargar plantilla por series</button>'}</div>
    <p class="field-help">${isDiet ? 'Una fila por alimento. Cantidad en gramos y valores por 100 g. Día 1 = lunes; día 7 = domingo.' : 'Una fila por ejercicio. En la plantilla sencilla, día 1 = lunes y día 7 = domingo. En libros por series podrás asignar los días de cada bloque.'}</p></div>
    <h3 class="excel-step-title">2. Sube tu Excel</h3>
    <div class="field-grid">${field(isDiet ? 'Nombre del plan' : 'Nombre de la rutina', 'import-title', isDiet ? 'Mi plan semanal' : 'Mi rutina')}${field('Lunes de la semana', 'import-week', monday.toISOString().slice(0, 10), 'date')}</div>
    <label class="form-label" for="excel-file">Archivo Excel (${isDiet ? '.xlsx' : '.xlsx o .xlsm'})</label><input class="form-control" type="file" accept="${isDiet ? '.xlsx' : '.xlsx,.xlsm'}" id="excel-file" required aria-describedby="excel-file-help">
    <p id="excel-file-help" class="field-help">Hasta 2 MB y 500 filas de datos. ${isDiet ? 'Sin fórmulas ni macros.' : 'Admite libros con hojas Día 1, Día 2… y columnas S1 kg / S1 reps. Sin macros VBA; las fórmulas de resumen se ignoran.'}</p>
    <h3 class="excel-step-title">3. Revisa y guarda</h3><button type="button" class="btn btn-light" id="preview-excel" disabled>Revisar archivo</button>
    <div id="excel-preview" class="excel-preview" role="status" aria-live="polite"></div>`;
  const input = $('#excel-file');
  const review = $('#preview-excel');
  const preview = $('#excel-preview');
  const error = $('#editor-error');
  let validatedFile = null;
  let importedPreview = null;
  let idempotencyKey = crypto.randomUUID();
  let generation = 0;
  dialog.addEventListener('close', () => { generation++; }, {once: true});
  submit.textContent = 'Guardar importación';
  submit.disabled = true;
  dialog.showModal();
  $('#download-template').onclick = event => downloadTemplate(kind, event.currentTarget).catch(requestError => {
    error.textContent = requestError.message;
  });
  if (!isDiet) $('#download-series-template').onclick = event => downloadTemplate('workouts', event.currentTarget).catch(requestError => {
    error.textContent = requestError.message;
  });
  input.onchange = () => {
    generation++;
    validatedFile = null;
    importedPreview = null;
    idempotencyKey = crypto.randomUUID();
    submit.disabled = true;
    review.disabled = !input.files.length;
    preview.innerHTML = '';
    error.textContent = '';
  };
  review.onclick = async () => {
    const current = ++generation;
    validatedFile = null;
    submit.disabled = true;
    error.textContent = '';
    preview.textContent = '';
    review.disabled = true;
    review.textContent = 'Revisando…';
    try {
      const file = input.files[0];
      if (!file || !(isDiet ? /\.xlsx$/i : /\.(xlsx|xlsm)$/i).test(file.name)) throw new Error('Selecciona un archivo Excel compatible.');
      if (file.size > 2 * 1024 * 1024) throw new Error('El archivo supera 2 MB. Reduce su tamaño y vuelve a subirlo.');
      const body = new FormData();
      body.append('file', file);
      const result = await api(`/imports/${kind}/preview`, {method: 'POST', body});
      if (generation !== current || !dialog.open) return;
      validatedFile = result.valid ? file : null;
      importedPreview = result;
      preview.innerHTML = previewHTML(result, isDiet);
      submit.disabled = !validatedFile;
    } catch (requestError) {
      if (generation === current) error.textContent = requestError.message;
    } finally {
      review.textContent = 'Revisar archivo';
      review.disabled = !input.files.length;
    }
  };
  form.onsubmit = async event => {
    event.preventDefault();
    if (!validatedFile || validatedFile !== input.files[0] || submit.disabled) return;
    const week = form.elements['import-week'].value;
    if (new Date(week + 'T12:00:00Z').getUTCDay() !== 1) {
      error.textContent = 'Elige el lunes de la semana para que los días de tu plan coincidan.';
      return;
    }
    const body = new FormData();
    body.append('file', validatedFile);
    body.append('title', form.elements['import-title'].value);
    body.append('week_start', week);
    const history = importedPreview?.format === 'workout_log';
    if (history) body.append('day_mapping', JSON.stringify(Object.fromEntries(importedPreview.days.map(day => [day.day, form.elements['import-day-' + day.day].value]))));
    submit.disabled = true;
    input.disabled = true;
    review.disabled = true;
    try {
      const result = await api(`/imports/${history ? 'workouts' : kind}/confirm`, {method: 'POST', body, headers: history ? {'Idempotency-Key': idempotencyKey} : {}});
      dialog.close();
      notify(history ? `${result.sessions_created} sesiones y rutina importadas` : isDiet ? 'Dieta importada como borrador' : 'Rutina importada como borrador');
      onImported(history ? (result.sessions_created ? 'workouts' : 'routine') : kind);
    } catch (requestError) {
      error.textContent = requestError.message;
    } finally {
      submit.disabled = false;
      input.disabled = false;
      review.disabled = false;
    }
  };
}
