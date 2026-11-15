import {api, forget} from './api.js';
import {field} from './forms.js';
import {download} from './wellness.js';
const $ = s => document.querySelector(s);

export function accountSecurityPanels(panel) {
  return panel('Recuperación sin correo', `<p>Genera un código de un solo uso y guárdalo fuera de este dispositivo. Permitirá recuperar el acceso sin correo. Caduca en 365 días. Cada código nuevo invalida el anterior. Si cambias la contraseña, genera un código nuevo después.</p><form id="recovery-code-form">${field('Contraseña para generar el código','recovery-current','','password')}<button class="btn btn-light mt-3">Generar código de recuperación</button><p id="recovery-code-error" role="alert" class="error-text"></p></form><section id="recovery-code-result" hidden><p>Este código solo se muestra ahora. Quien lo tenga podrá restablecer tu contraseña.</p><code id="recovery-code-value" class="d-block text-break"></code><button id="download-recovery-code" class="btn btn-light mt-3" type="button">Descargar código</button></section>`) + panel('Eliminar cuenta', `<p>Se eliminarán tus registros, planes, compras, sesiones y auditoría de esta instalación. Las copias internas se limpian automáticamente; si la limpieza queda pendiente, continuará al abrir la app. Las copias que hayas exportado permanecen bajo tu control. Guarda una copia cifrada si quieres conservarlos.</p><form id="delete-account-form">${field('Contraseña para eliminar la cuenta','delete-password','','password')}${field('Escribe ELIMINAR','delete-confirmation')}<p id="delete-account-error" role="alert" class="error-text"></p><button class="btn btn-danger mt-3">Eliminar mi cuenta y sus datos</button></form>`);
}

export function bindAccountSecurity({showAuth, toast}) {
  $('#recovery-code-form').onsubmit = async event => {
    event.preventDefault();
    const submit = event.submitter;
    submit.disabled = true;
    $('#recovery-code-error').textContent = '';
    try {
      const result = await api('/auth/recovery-code', {method:'POST',body:{current_password:$('[name="recovery-current"]').value}});
      event.target.reset();
      $('#recovery-code-value').textContent = result.recovery_code;
      $('#recovery-code-result').hidden = false;
      $('#download-recovery-code').onclick = () => download(new Blob(['FITLIFE · CÓDIGO DE RECUPERACIÓN\nGuárdalo de forma privada fuera de la aplicación. Un solo uso. Caduca en 365 días desde su generación.\n\n' + result.recovery_code], {type:'text/plain'}), 'FitLife-codigo-recuperacion.txt');
    } catch (error) { $('#recovery-code-error').textContent = error.message; }
    finally { submit.disabled = false; }
  };
  $('#delete-account-form').onsubmit = async event => {
    event.preventDefault();
    const submit = event.submitter;
    submit.disabled = true;
    $('#delete-account-error').textContent = '';
    try {
      await api('/profile', {method:'DELETE',body:{current_password:$('[name="delete-password"]').value,confirmation:$('[name="delete-confirmation"]').value}});
      for (const key of Object.keys(localStorage)) if (key.startsWith('fitlife-')) localStorage.removeItem(key);
      forget();
      showAuth();
      toast('Cuenta y datos eliminados de esta instalación.');
    } catch (error) {
      const target = $('#delete-account-error');
      if (target) { target.textContent = error.message; submit.disabled = false; }
      else toast(error.message);
    }
  };
}

export function bindOfflineRecovery(showSignIn, onOpen = () => {}) {
  const showRecovery = () => {
    onOpen();
    $('#auth-toggle').closest('.auth-switch').hidden = true;
    $('#auth-recovery').parentElement.hidden = true;
    $('#auth-code-recovery').parentElement.hidden = true;
    $('#auth-form').hidden = true;
    $('#password-reset-form').hidden = true;
    $('#code-recovery-form').hidden = false;
    $('#auth-title').textContent = 'Recupera tu cuenta con tu código';
    $('#auth-description').textContent = 'Introduce el código que guardaste al configurar tu cuenta. Solo sirve una vez.';
  };
  $('#auth-code-recovery').onclick = showRecovery;
  $('#code-recovery-back').onclick = showSignIn;
  $('#code-recovery-form').onsubmit = async event => {
    event.preventDefault();event.submitter.disabled = true;
    $('#code-recovery-error').textContent = '';
    try {
      await api('/auth/recovery-code/confirm', {method:'POST',body:{email:$('#code-email').value,recovery_code:$('#code-value').value,new_password:$('#code-password').value}});
      event.target.reset();
      showSignIn();
      $('#auth-title').textContent = 'Contraseña actualizada';
    } catch (error) { $('#code-recovery-error').textContent = error.message; }
    finally { event.submitter.disabled = false; }
  };
  return showRecovery;
}
