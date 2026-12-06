import {api, session} from './api.js';
import {esc} from './forms.js';

export function externalServices() {
  return `<details class="panel" id="weather-panel"><summary>Tiempo para tu actividad al aire libre</summary>
    <p>Consulta voluntaria a Open-Meteo. Se envían las coordenadas de la ciudad elegida, sin tus registros ni ubicación GPS.</p>
    <form id="weather-form"><label for="weather-city">Ciudad</label><div class="field-grid">
    <select id="weather-city" class="form-select"><option value="madrid">Madrid</option><option value="barcelona">Barcelona</option><option value="valencia">Valencia</option><option value="sevilla">Sevilla</option><option value="bilbao">Bilbao</option><option value="las-palmas">Las Palmas de Gran Canaria</option></select>
    <button class="btn btn-light" type="submit">Consultar previsión</button></div></form>
    <div id="weather-result" role="status" aria-live="polite"></div>
    <p class="field-help">Datos de <a href="https://open-meteo.com/" target="_blank" rel="noopener noreferrer">Open-Meteo</a>, <a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noopener noreferrer">CC BY 4.0</a>. Sin garantía de exactitud. La consulta requiere Internet.</p></details>
    <details class="panel" id="assistant-panel"><summary>Asistente opcional · 5 preguntas por cuenta</summary>
    <p>Preguntas generales mediante Groq. Solo se envía el texto que escribas, sin adjuntar planes, comidas ni datos de tu perfil. No incluyas información personal o de salud. La respuesta puede ser incorrecta.</p>
    <p id="assistant-status" role="status">Abre este panel para consultar la disponibilidad.</p>
    <details><summary>Configurar o retirar mi clave de Groq</summary><p>Utiliza un proyecto del plan gratuito. FitLife no activa facturación ni cambia de plan. La clave se cifra en el backend, no se guarda en el navegador ni en copias portables.</p>
    <form id="assistant-key-form"><label for="assistant-key">Clave API de Groq</label><input id="assistant-key" type="password" class="form-control" autocomplete="off" minlength="20" maxlength="256">
    <label for="assistant-password">Contraseña actual de FitLife</label><input id="assistant-password" type="password" class="form-control" autocomplete="current-password" required>
    <label class="mt-3"><input type="checkbox" id="assistant-free"> Confirmo que mi proyecto está en el plan gratuito y no he activado pagos.</label>
    <div class="heading-actions mt-3"><button class="btn btn-light" type="submit">Guardar clave</button><button class="text-button" type="button" id="assistant-remove-key">Retirar mi clave</button></div></form></details>
    <form id="assistant-question-form"><label for="assistant-question">Tu pregunta general</label><textarea id="assistant-question" class="form-control" minlength="3" maxlength="1000" rows="3" required></textarea>
    <label class="mt-3"><input id="assistant-consent" type="checkbox" required> Acepto enviar esta pregunta a Groq según sus <a href="https://console.groq.com/docs/your-data" target="_blank" rel="noopener noreferrer">condiciones de tratamiento de datos</a>.</label>
    <button class="btn btn-primary mt-3" type="submit">Enviar pregunta</button></form>
    <div id="assistant-result" role="status" aria-live="polite"></div><div id="assistant-answers"></div>
    <p class="field-help">Cinco respuestas por cuenta en esta instalación, sin renovación diaria. La cuota gratuita del proveedor se comparte entre sus usuarios y puede agotarse. No hay acciones automáticas ni diagnóstico médico.</p></details>`;
}

function value(number, unit) {
  return number == null ? 'No disponible' : `${esc(number)} ${unit}`;
}

function forecastView(data) {
  return `<h3>${esc(data.city)}</h3><p>${value(data.temperature_c, '°C')} · Viento ${value(data.wind_kmh, 'km/h')}</p>
    <ul class="detail-list">${data.days.map(day => `<li><strong>${esc(day.date)}</strong>: ${value(day.temperature_min_c, '°C')} / ${value(day.temperature_max_c, '°C')} · Probabilidad de lluvia ${value(day.rain_probability_percent, '%')}</li>`).join('')}</ul>
    <p class="field-help">Observación: ${esc(new Date(data.observed_at).toLocaleString('es-ES', {timeZone:data.timezone}))}. Consulta: ${esc(new Date(data.retrieved_at).toLocaleString('es-ES'))}${data.cached ? ' · Previsión reutilizada durante un máximo de 10 minutos.' : ''}</p>`;
}

export function bindExternalServices() {
  const weather = document.querySelector('#weather-form');
  const owner = session()?.id;
  if (!weather) return;
  weather.onsubmit = async event => {
    event.preventDefault();
    const result = document.querySelector('#weather-result'), button = event.submitter;
    button.disabled = true; result.textContent = 'Consultando el tiempo…';
    try {
      const data = await api('/weather?city=' + encodeURIComponent(document.querySelector('#weather-city').value));
      if (result.isConnected && session()?.id === owner) result.innerHTML = forecastView(data);
    } catch (error) {
      if (result.isConnected && session()?.id === owner) result.textContent = error.message;
    } finally {button.disabled = false;}
  };
  bindAssistant(owner);
}

function bindAssistant(owner) {
  const panel = document.querySelector('#assistant-panel');
  const status = panel.querySelector('#assistant-status'), result = panel.querySelector('#assistant-result');
  const form = panel.querySelector('#assistant-question-form'), keyForm = panel.querySelector('#assistant-key-form');
  const question = panel.querySelector('#assistant-question');
  let operation = null, loading = false;
  const valid = () => panel.isConnected && session()?.id === owner;
  const load = async () => {
    const data = await api('/assistant/status');
    if (!valid()) return;
    status.textContent = `${data.remaining} de ${data.limit} preguntas disponibles. ${data.configured ? 'Groq configurado.' : 'Configura una clave del plan gratuito para empezar.'}`;
    form.querySelector('button').disabled = !data.configured || data.remaining === 0;
    panel.querySelector('#assistant-answers').innerHTML = data.answers.map((entry, i) => `<section class="mt-3"><h3>Consulta ${i + 1}</h3><p style="white-space:pre-wrap">${esc(entry.answer || 'Consulta reservada o en curso. Reintenta el mismo envío si aún tienes el formulario abierto; no se enviará dos veces una consulta ya completada.')}</p></section>`).join('');
  };
  panel.ontoggle = () => {if (panel.open) load().catch(error => {if (valid()) status.textContent = error.message;});};
  keyForm.onsubmit = async event => {
    event.preventDefault();
    const key = panel.querySelector('#assistant-key'), password = panel.querySelector('#assistant-password');
    if (!panel.querySelector('#assistant-free').checked || key.value.length < 20) {
      result.textContent = 'Introduce una clave y confirma el uso del plan gratuito.'; return;
    }
    event.submitter.disabled = true;
    try {
      await api('/assistant/key', {method:'PUT',body:{api_key:key.value,current_password:password.value,free_plan_confirmed:true}});
      key.value = ''; password.value = '';
      if (valid()) {result.textContent = 'Clave guardada cifrada.'; await load();}
    } catch(error) {if (valid()) result.textContent = error.message;}
    finally {event.submitter.disabled = false; password.value = '';}
  };
  panel.querySelector('#assistant-remove-key').onclick = async () => {
    const password = panel.querySelector('#assistant-password');
    try {
      await api('/assistant/key', {method:'DELETE',body:{current_password:password.value}});
      if (valid()) {result.textContent = 'Clave personal retirada. Una clave del servidor, si existe, sigue disponible.'; await load();}
    } catch(error) {if (valid()) result.textContent = error.message;}
    finally {password.value = ''; panel.querySelector('#assistant-key').value = '';}
  };
  form.onsubmit = async event => {
    event.preventDefault();
    if (loading) return;
    const text = question.value.trim();
    if (!operation || operation.question !== text) operation = {question:text,id:crypto.randomUUID()};
    loading = true; event.submitter.disabled = true; question.readOnly = true;
    result.textContent = 'Esperando respuesta…';
    try {
      await api('/assistant/questions', {method:'POST',headers:{'Idempotency-Key':operation.id},body:{question:text,consent:panel.querySelector('#assistant-consent').checked}});
      if (valid()) {result.textContent = 'Respuesta recibida.'; operation = null; question.value = ''; await load();}
    } catch(error) {if (valid()) {result.textContent = error.message; await load().catch(() => {});}}
    finally {loading = false; question.readOnly = false; if (valid()) await load().catch(() => {});}
  };
}
