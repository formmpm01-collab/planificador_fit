// Local, gesture-unlocked audio. No files, API calls or notification permission.
let dialog, deadline = 0, interval, alarmInterval, audio, gain, finished = false;
let muted = false, previousFocus, oscillators = new Set();
const $ = selector => dialog?.querySelector(selector);

function silence() {
  clearInterval(alarmInterval);
  alarmInterval = null;
  oscillators.forEach(osc => { try { osc.stop(); } catch { /* Already ended. */ } });
  oscillators.clear();
}

function ring() {
  if (muted || !audio || audio.state !== 'running') return;
  for (let i = 0; i < 3; i++) {
    const oscillator = audio.createOscillator();
    const envelope = audio.createGain();
    const start = audio.currentTime + i * .3;
    oscillator.frequency.value = i === 1 ? 1046 : 784;
    envelope.gain.setValueAtTime(0, start);
    envelope.gain.linearRampToValueAtTime(.18, start + .02);
    envelope.gain.exponentialRampToValueAtTime(.001, start + .2);
    oscillator.connect(envelope); envelope.connect(gain);
    oscillators.add(oscillator);
    oscillator.onended = () => { oscillators.delete(oscillator); oscillator.disconnect(); envelope.disconnect(); };
    oscillator.start(start); oscillator.stop(start + .22);
  }
}

function update() {
  if (!dialog?.open) return;
  const seconds = Math.max(0, Math.ceil((deadline - Date.now()) / 1000));
  $('#rest-countdown').textContent = `${String(Math.floor(seconds / 60)).padStart(2, '0')}:${String(seconds % 60).padStart(2, '0')}`;
  if (!seconds && !finished) {
    finished = true;
    dialog.classList.add('rest-finished');
    $('#rest-title').textContent = '¡Descanso terminado!';
    $('#rest-announcement').textContent = 'Es momento de continuar con tu ejercicio.';
    $('#rest-continue').textContent = 'Detener alarma y continuar';
    $('#rest-extra').hidden = true;
    ring();
    let repeats = 0;
    alarmInterval = setInterval(() => { if (++repeats >= 10) silence(); else ring(); }, 2500);
  }
}

export function closeRest() {
  clearInterval(interval); silence();
  document.removeEventListener('visibilitychange', update);
  if (dialog) {dialog.close(); dialog.remove(); dialog = null;}
  document.body.classList.remove('rest-open');
  if (audio) {void audio.close().catch(() => {}); audio = null;}
  if (previousFocus?.isConnected) previousFocus.focus({preventScroll:true});
  previousFocus = null;
}

export function startRest(seconds, exerciseName) {
  closeRest();
  previousFocus = document.activeElement;
  finished = false; muted = false; deadline = Date.now() + seconds * 1000;
  dialog = document.createElement('dialog');
  dialog.id = 'rest-overlay'; dialog.className = 'rest-overlay';
  dialog.setAttribute('aria-labelledby', 'rest-title');
  dialog.innerHTML = `<div class="rest-content"><span class="eyebrow">RECUPERA EL AIRE</span><h2 id="rest-title">Tu momento de descanso</h2><p id="rest-exercise"></p><output id="rest-countdown" aria-label="Tiempo restante" aria-live="off">00:00</output><p id="rest-announcement" role="status">Respira. Te avisaremos al terminar.</p><p id="rest-audio-state" class="field-help">Sonido activado · Mantén la aplicación abierta y el volumen audible.</p><div class="rest-actions"><button type="button" class="btn btn-light" id="rest-extra">+15 segundos</button><button type="button" class="btn btn-light" id="rest-mute" aria-pressed="false">Silenciar alarma</button><button type="button" class="btn btn-primary" id="rest-continue">Saltar descanso</button></div></div>`;
  document.body.append(dialog); document.body.classList.add('rest-open');
  $('#rest-exercise').textContent = exerciseName;
  $('#rest-continue').onclick = closeRest;
  $('#rest-extra').onclick = () => {deadline += 15000; update();};
  $('#rest-mute').onclick = () => {
    muted = !muted;
    $('#rest-mute').setAttribute('aria-pressed', String(muted));
    $('#rest-mute').textContent = muted ? 'Activar alarma' : 'Silenciar alarma';
    $('#rest-audio-state').textContent = muted ? 'Alarma silenciada. El aviso visual sigue activo.' : 'Sonido activado · Mantén el volumen audible.';
    if (muted) silence(); else if (finished) ring();
  };
  dialog.addEventListener('cancel', event => {event.preventDefault(); closeRest();});
  dialog.showModal();
  // Create/resume directly in the button gesture, before any asynchronous save.
  try {
    const Audio = window.AudioContext || window.webkitAudioContext;
    audio = new Audio(); gain = audio.createGain(); gain.connect(audio.destination);
    const current = audio;
    void current.resume().then(() => {
      if (audio === current && current.state !== 'running' && dialog) $('#rest-audio-state').textContent = 'Sonido bloqueado por el dispositivo. El aviso visual sigue activo.';
    }).catch(() => {if (dialog) $('#rest-audio-state').textContent = 'No se pudo activar el sonido. El aviso visual sigue activo.';});
  } catch {
    $('#rest-audio-state').textContent = 'Este navegador no permite activar el sonido. El aviso visual sigue activo.';
  }
  document.addEventListener('visibilitychange', update);
  update(); interval = setInterval(update, 200);
}
