import {bindWeather} from './weather-widget.js';
import {api, session} from './api.js';
import {esc} from './forms.js';

import {icon} from './icons.js';

export function externalServices({bot=false}={}) {
  return `<section class="external-services-grid ${bot?'bot-assistant':''}" aria-label="Tiempo y asistente">${bot?'<button type="button" id="assistant-launcher" aria-label="Abrir asistente" aria-controls="assistant-panel" aria-expanded="false">✦ <span>Abrir asistente</span></button>':''}${assistantPanel(bot)}</section>`;
}

function panelHeading(glyph, title, subtitle, badge) {
  return `<summary class="service-heading"><span class="service-symbol">${icon(glyph)}</span><span class="service-heading-copy"><strong>${title}</strong><small>${subtitle}</small></span><span class="service-badge">${badge}</span><span class="service-chevron">${icon('chevron')}</span></summary>`;
}

function assistantPanel(bot) {
  return `<details class="external-service assistant-service panel" id="assistant-panel" >
    ${panelHeading('spark','Asistente FitLife','Un espacio para tus preguntas','IA')}
    <div class="service-body">${bot?'<button type="button" class="text-button" id="assistant-close" aria-label="Cerrar asistente">×</button>':''}<div class="assistant-availability"><p id="assistant-status" role="status">Abre este panel para consultar la disponibilidad.</p></div>
    <details class="assistant-connection" id="assistant-config"><summary>${icon('settings')}<span>Conectar o gestionar Groq</span>${icon('chevron')}</summary>
    <div class="connection-body"><h3>Conecta tu asistente</h3><p>Usa una clave de tu proyecto gratuito de <a href="https://console.groq.com/keys" target="_blank" rel="noopener noreferrer">Groq</a>. La guardamos cifrada en tu instalación.</p>
    <form id="assistant-key-form"><div class="connection-fields"><div><label class="form-label" for="assistant-key">Clave API de Groq</label><input id="assistant-key" type="password" class="form-control" autocomplete="off" placeholder="gsk_…" minlength="20" maxlength="256"></div>
    <div><label class="form-label" for="assistant-password">Contraseña actual de FitLife</label><input id="assistant-password" type="password" class="form-control" autocomplete="current-password" required></div></div>
    <label class="service-check"><input type="checkbox" id="assistant-free"><span>Mi proyecto está en el plan gratuito y no he activado pagos.</span></label>
    <div class="connection-actions"><button class="btn btn-primary" type="submit">Guardar clave</button><button class="text-button" type="button" id="assistant-remove-key">Retirar mi clave</button></div></form></div></details>
    <div id="assistant-answers"><div class="service-empty assistant-empty"><span>${icon('spark')}</span><strong>Una idea para avanzar</strong><p>Pregunta sobre organización o bienestar general.</p></div></div>
    <div class="assistant-suggestions" aria-label="Ideas para preguntar"><button type="button" data-question="¿Cómo puedo organizar mejor mi semana?">Organizar mi semana</button><button type="button" data-question="¿Cómo puedo crear un hábito que se mantenga?">Crear un hábito</button></div>
    <form id="assistant-question-form"><div class="assistant-composer"><label for="assistant-question">Tu pregunta general</label><textarea id="assistant-question" class="form-control" minlength="3" maxlength="1000" rows="2" placeholder="¿Qué te gustaría aclarar hoy?" required></textarea><div class="composer-actions"><small id="assistant-count">0 / 1000</small><button class="btn btn-primary" type="submit" disabled><span>Enviar pregunta</span>${icon('arrow')}</button></div></div>
    <label class="service-check assistant-consent"><input id="assistant-consent" type="checkbox" required><span>Acepto enviar esta pregunta a Groq. <a href="https://console.groq.com/docs/your-data" target="_blank" rel="noopener noreferrer">Privacidad</a></span></label></form>
    <div id="assistant-result" class="service-feedback" role="status" aria-live="polite"></div>
    <footer class="service-footer"><span>${icon('shield')} Solo se envía lo que escribas</span><details class="service-privacy"><summary>Privacidad y límites</summary><p>No incluyas información personal o de salud. No adjuntamos tu perfil, comidas ni planes. Las respuestas pueden contener errores y no son un diagnóstico ni realizan acciones.</p><p>Tres respuestas totales por cuenta en esta instalación, sin renovación diaria. La cuota gratuita del proveedor se comparte y puede agotarse. FitLife no activa facturación ni cambia de plan. La clave y las respuestas se cifran y no se incluyen en copias portables.</p></details></footer></div></details>`;
}

export function bindExternalServices() {
  bindWeather();
  if (document.querySelector('#assistant-panel')) bindAssistant(session()?.id);
}

function bindAssistant(owner) {
  const panel = document.querySelector('#assistant-panel');
  const status = panel.querySelector('#assistant-status'), result = panel.querySelector('#assistant-result');
  const form = panel.querySelector('#assistant-question-form'), keyForm = panel.querySelector('#assistant-key-form');
  const question = panel.querySelector('#assistant-question');
  let operation = null, loading = false;
  const count = () => {panel.querySelector('#assistant-count').textContent = `${question.value.length} / 1000`;};
  question.oninput = count;
  panel.querySelectorAll('[data-question]').forEach(button => {button.onclick = () => {
    if (loading) return;
    question.value = button.dataset.question; count(); question.focus();
  };});
  const valid = () => panel.isConnected && session()?.id === owner;
  const load = async () => {
    const data = await api('/assistant/status');
    if (!valid()) return;
    status.innerHTML = `<span class="assistant-quota">${esc(data.remaining)} de ${esc(data.limit)}<small> preguntas disponibles</small></span><span class="assistant-state">${data.configured ? data.connection === 'shared' ? 'Incluido · sin clave personal' : 'Listo para ayudarte' : 'Configura una clave para empezar'}</span>`;
    panel.querySelector('#assistant-config').hidden = data.connection === 'shared';
    form.querySelector('button').disabled = !data.configured || data.remaining === 0;
    if (data.answers.length) panel.querySelector('#assistant-answers').innerHTML = [...data.answers].reverse().map((entry, i) => `<details class="assistant-answer" ${i === 0 ? 'open' : ''}><summary>${icon('spark')} Respuesta ${data.answers.length - i}</summary><p>${esc(entry.answer || 'Consulta en curso o reservada. Conserva el formulario para repetir el mismo envío sin duplicar una respuesta completada.')}</p></details>`).join('');
  };
  const update=()=>{const launcher=document.querySelector('#assistant-launcher');if(launcher)launcher.setAttribute('aria-expanded',String(panel.open));if(panel.open)load().catch(error=>{if(valid())status.textContent=error.message;});};
  panel.ontoggle=update;
  const launcher=document.querySelector('#assistant-launcher');if(launcher)launcher.onclick=()=>{panel.open=!panel.open;if(panel.open)question.focus();};
  const close=panel.querySelector('#assistant-close');if(close)close.onclick=()=>{panel.open=false;launcher?.focus();};
  panel.addEventListener('keydown',event=>{if(event.key==='Escape'){panel.open=false;launcher?.focus();}});
  if(panel.open)update();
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
      if (valid()) {result.textContent = 'Respuesta recibida.'; operation = null; question.value = ''; count(); await load();}
    } catch(error) {if (valid()) {result.textContent = error.message; await load().catch(() => {});}}
    finally {loading = false; question.readOnly = false; if (valid()) await load().catch(() => {});}
  };
}
