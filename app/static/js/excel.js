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
    link.download = `${kind === 'diet' ? 'dieta' : 'rutina'}-fitlife.xlsx`;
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
  if (!result.valid) return `<p class="error-text">Corrige estas filas en el Excel y vuelve a subirlo. No se ha guardado ningún dato.</p><ul class="detail-list">${result.errors.map(error => `<li>Fila ${error.row}: ${esc(error.message)}</li>`).join('')}</ul>`;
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
    <p>Reemplaza los ejemplos de la hoja ${isDiet ? 'Dieta' : 'Rutina'} por tu plan. Conserva las columnas; la hoja Instrucciones explica cada una.</p>
    <button type="button" class="btn btn-light btn-sm" id="download-template">Descargar plantilla</button>
    <p class="field-help">${isDiet ? 'Una fila por alimento. Indica la cantidad en gramos y las calorías y macros por 100 g.' : 'Una fila por ejercicio. Indica series, repeticiones, carga en kg y descanso en segundos.'} Día 1 = lunes; día 7 = domingo.</p></div>
    <h3 class="excel-step-title">2. Sube tu Excel</h3>
    <div class="field-grid">${field(isDiet ? 'Nombre del plan' : 'Nombre de la rutina', 'import-title', isDiet ? 'Mi plan semanal' : 'Mi rutina')}${field('Lunes de la semana', 'import-week', monday.toISOString().slice(0, 10), 'date')}</div>
    <label class="form-label" for="excel-file">Archivo Excel (.xlsx)</label><input class="form-control" type="file" accept=".xlsx,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet" id="excel-file" required aria-describedby="excel-file-help">
    <p id="excel-file-help" class="field-help">Hasta 2 MB y 500 filas. Sin fórmulas ni macros.</p>
    <h3 class="excel-step-title">3. Revisa y guarda</h3><button type="button" class="btn btn-light" id="preview-excel" disabled>Revisar archivo</button>
    <div id="excel-preview" class="excel-preview" role="status" aria-live="polite"></div>`;
  const input = $('#excel-file');
  const review = $('#preview-excel');
  const preview = $('#excel-preview');
  const error = $('#editor-error');
  let validatedFile = null;
  let generation = 0;
  dialog.addEventListener('close', () => { generation++; }, {once: true});
  submit.textContent = 'Guardar importación';
  submit.disabled = true;
  dialog.showModal();
  $('#download-template').onclick = event => downloadTemplate(kind, event.currentTarget).catch(requestError => {
    error.textContent = requestError.message;
  });
  input.onchange = () => {
    generation++;
    validatedFile = null;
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
      if (!file || !file.name.toLowerCase().endsWith('.xlsx')) throw new Error('Selecciona la plantilla guardada como archivo .xlsx.');
      if (file.size > 2 * 1024 * 1024) throw new Error('El archivo supera 2 MB. Reduce su tamaño y vuelve a subirlo.');
      const body = new FormData();
      body.append('file', file);
      const result = await api(`/imports/${kind}/preview`, {method: 'POST', body});
      if (generation !== current || !dialog.open) return;
      validatedFile = result.valid ? file : null;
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
    submit.disabled = true;
    input.disabled = true;
    review.disabled = true;
    try {
      await api(`/imports/${kind}/confirm`, {method: 'POST', body});
      dialog.close();
      notify(isDiet ? 'Dieta importada como borrador' : 'Rutina importada como borrador');
      onImported(kind);
    } catch (requestError) {
      error.textContent = requestError.message;
    } finally {
      submit.disabled = false;
      input.disabled = false;
      review.disabled = false;
    }
  };
}
