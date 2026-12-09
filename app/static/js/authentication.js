import {locationPicker,bindLocationPicker} from './location-picker.js';
import {api, establish, forget} from './api.js';
import {bindOfflineRecovery} from './account.js';
const $ = s => document.querySelector(s);
export function createAuth({enter, beforeAuth}) {
let selectedMunicipality = null;
$('#register-fields').insertAdjacentHTML('beforeend',`<section class="registration-location"><h3>¿Dónde quieres ver el tiempo?</h3>${locationPicker('register-location')}<small>Es opcional. Puedes elegirlo más adelante.</small></section>`);
const location = bindLocationPicker('register-location', id => {selectedMunicipality=id;});
let registerMode = false, recoveryMode = false, offlineEnabled = false;
function showAuth() {
  beforeAuth();
  $('#auth-form').reset();
  location.reset();
  $('#password-reset-form').reset();
  $('#code-recovery-form').reset();
  forget();
  if (recoveryMode) showSignIn();
  if (registerMode) toggleAuth();
  $('#shell').hidden = true;
  $('#auth-screen').hidden = false;
}

function showPasswordReset(resetToken = '') {
  recoveryMode = true;
  registerMode = false;
  $('#auth-form').hidden = true;
  $('#password-reset-form').hidden = false;
  $('#auth-toggle').closest('.auth-switch').hidden = true;
  $('#auth-recovery').parentElement.hidden = true;
  $('#auth-code-recovery').parentElement.hidden = true;
  $('#code-recovery-form').hidden = true;
  $('#auth-title').textContent = resetToken ? 'Crea una nueva contraseña' : 'Recupera el acceso';
  $('#auth-description').textContent = resetToken ?
    'Elige una contraseña nueva y segura para continuar.' :
    'Te enviaremos un enlace de recuperación si existe una cuenta asociada.';
  $('#reset-token-wrap').hidden = !resetToken;
  $('#reset-email-wrap').hidden = Boolean(resetToken);
  $('#reset-email').required = !resetToken;
  $('#reset-token').value = resetToken;
  $('#reset-token').required = Boolean(resetToken);
  $('#reset-password').required = Boolean(resetToken);
  $('#reset-submit').textContent = resetToken ? 'Guardar nueva contraseña' : 'Enviar instrucciones';
  $('#reset-note').textContent = '';
  $('#reset-error').textContent = '';
}

function showSignIn() {
  recoveryMode = false;
  $('#password-reset-form').reset();
  $('#code-recovery-form').reset();
  $('#auth-password').value = '';
  $('#password-reset-form').hidden = true;
  $('#code-recovery-form').hidden = true;
  $('#auth-form').hidden = false;
  $('#auth-toggle').closest('.auth-switch').hidden = false;
  $('#auth-recovery').parentElement.hidden = false;
  $('#auth-code-recovery').parentElement.hidden = !offlineEnabled;
  registerMode = true;
  toggleAuth();
}

function toggleAuth() {
  if (recoveryMode) showSignIn();
  registerMode = !registerMode;
  $('#register-fields').hidden = !registerMode;
  $('#auth-name').required = registerMode;
  $('#auth-title').textContent = registerMode ? 'Un nuevo comienzo' : 'Qué bien verte de nuevo';
  $('#auth-description').textContent = registerMode ? 'Crea tu cuenta y empieza a cuidar de ti.' : 'Entra en tu espacio de bienestar.';
  $('#auth-submit').textContent = registerMode ? 'Crear mi cuenta ↗' : 'Entrar en FitLife ↗';
  $('#auth-switch-text').textContent = registerMode ? '¿Ya tienes una cuenta?' : '¿Es tu primera vez?';
  $('#auth-toggle').textContent = registerMode ? 'Iniciar sesión' : 'Crear una cuenta';
  $('#auth-password').autocomplete = registerMode ? 'new-password' : 'current-password';
  $('#auth-error').textContent = '';
}
$('#auth-toggle').onclick = toggleAuth;
$('#auth-recovery').onclick = async () => {
  try {
    const options = await loadRecoveryOptions();
    if (options.email_recovery) showPasswordReset();
    else if (options.offline_code) showCodeRecovery();
    else { showSignIn(); $('#auth-error').textContent = 'La recuperación no está configurada en este servidor.'; }
  } catch { showCodeRecovery(); }
};
$('#auth-form').onsubmit = async e => {
  e.preventDefault();
  $('#auth-submit').disabled = true;
  $('#auth-error').textContent = '';
  try {
    let body = {
      email: $('#auth-email').value,
      password: $('#auth-password').value
    };
    if (registerMode) Object.assign(body, {
      name: $('#auth-name').value,
      municipality:selectedMunicipality,
    });
    establish(await api('/auth/' + (registerMode ? 'register' : 'login'), {
      method: 'POST',
      body
    }));
    $('#auth-password').value = '';
    enter();
  } catch (error) {
    $('#auth-error').textContent = error.message;
  } finally {
    $('#auth-submit').disabled = false;
  }
};
$('#password-reset-form').onsubmit = async event => {
  event.preventDefault();
  const submit = $('#reset-submit');
  submit.disabled = true;
  $('#reset-error').textContent = '';
  try {
    const resetToken = $('#reset-token').value;
    if (resetToken) {
      await api('/auth/password-reset/confirm', {
        method: 'POST',
        body: {
          token: resetToken,
          password: $('#reset-password').value
        }
      });
      history.replaceState(null, '', '/');
      showSignIn();
      $('#auth-title').textContent = 'Contraseña actualizada';
      $('#auth-description').textContent = 'Ya puedes iniciar sesión con tu nueva contraseña.';
      $('#auth-email').focus();
      return;
    }
    const result = await api('/auth/password-reset/request', {
      method: 'POST',
      body: {
        email: $('#reset-email').value
      }
    });
    $('#reset-note').textContent = result.message;
    if (result.reset_token) {
      showPasswordReset(result.reset_token);
      $('#reset-note').textContent = 'Entorno local: continúa creando tu nueva contraseña.';
    }
  } catch (error) {
    $('#reset-error').textContent = error.message;
  } finally {
    submit.disabled = false;
  }
};
const showCodeRecovery = bindOfflineRecovery(showSignIn, () => {recoveryMode = true; registerMode = false;});
async function loadRecoveryOptions() {
  const options = await api('/auth/recovery-options');
  offlineEnabled = Boolean(options.offline_code);
  $('#auth-code-recovery').parentElement.hidden = recoveryMode || !offlineEnabled;
  return options;
}
$('#auth-code-recovery').parentElement.hidden = true;
loadRecoveryOptions().catch(() => {});
return {showAuth, showPasswordReset};
}
