import {
  esc
} from './forms.js';
const $ = selector => document.querySelector(selector);
document.documentElement.dataset.bsTheme = localStorage.getItem('fitlife-theme') || 'light';
$('#unlock-offline').onsubmit = async e => {
  e.preventDefault();
  e.submitter.disabled = true;
  try {
    const stored = JSON.parse(localStorage.getItem('fitlife-offline') || 'null');
    if (!stored) throw new Error('Guarda primero un resumen cifrado desde Ajustes → Datos, copias y modo sin conexión.');
    const decode = s => Uint8Array.from(atob(s), c => c.charCodeAt(0));
    const material = await crypto.subtle.importKey('raw', new TextEncoder().encode($('#offline-key').value), 'PBKDF2', false, ['deriveKey']);
    const key = await crypto.subtle.deriveKey({
      name: 'PBKDF2',
      salt: decode(stored.salt),
      iterations: 600000,
      hash: 'SHA-256'
    }, material, {
      name: 'AES-GCM',
      length: 256
    }, false, ['decrypt']);
    let data;
    try {
      data = JSON.parse(new TextDecoder().decode(await crypto.subtle.decrypt({
        name: 'AES-GCM',
        iv: decode(stored.iv)
      }, key, decode(stored.data))));
    } catch {
      throw new Error('Contraseña incorrecta o resumen dañado.');
    }
    const sections = [
      ['Comidas', data.summary.nutrition.meals],
      ['Entrenamientos', data.summary.workouts],
      ['Tareas pendientes', data.summary.tasks],
      ['Compra pendiente', data.summary.shopping.pending],
      ['Agenda', data.summary.events]
    ];
    $('#offline-content').innerHTML = `<p class="tag">Instantánea del ${esc(new Date(data.saved).toLocaleString('es-ES'))} · Solo lectura</p><div class="goal-grid"><article class="goal-card tone-blue"><h2>${data.progress.weekly_sessions} sesiones</h2><p>Registradas esta semana</p></article><article class="goal-card tone-violet"><h2>${data.progress.habits_completed} hábitos</h2><p>Completados esta semana</p></article></div>` + sections.map(([name, items]) => `<section class="panel"><h2>${name}</h2>${items.length ? `<ul>${items.map(item => `<li>${esc(item.title)}</li>`).join('')}</ul>` : '<p>Sin registros guardados.</p>'}</section>`).join('');
    $('#unlock-offline').hidden = true;
    $('#offline-key').value = '';
    $('#offline-content').hidden = false;
    $('#lock-offline').hidden = false;
  } catch (error) {
    $('#offline-error').textContent = error.message;
  } finally {
    e.submitter.disabled = false;
  }
};
$('#lock-offline').onclick = () => {
  $('#offline-content').innerHTML = '';
  $('#offline-content').hidden = true;
  $('#unlock-offline').hidden = false;
  $('#lock-offline').hidden = true;
  $('#offline-error').textContent = '';
};
window.addEventListener('pagehide', () => $('#lock-offline').click());
