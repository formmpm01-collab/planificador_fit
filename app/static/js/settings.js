import {api, session, forget} from './api.js';
import {field} from './forms.js';
import {personalSettings} from './wellness.js';
import {icon} from './icons.js';
import {accountSecurityPanels, bindAccountSecurity} from './account.js';
const $ = s => document.querySelector(s);
export function createSettings({panel, heading, getTheme, toggleTheme, enter, showAuth, signOut, toast}) {
let settingsSection = 'goals';
async function settingsPage() {
  const u = session();
  const parts = await personalSettings();
  const categories = [
    ['goals', 'Metas y hábitos', 'Tu ritmo y tus objetivos', 'target'],
    ['account', 'Mi cuenta', 'Perfil y contraseña', 'user'],
    ['data', 'Mis datos', 'Copias y modo sin conexión', 'data'],
    ['application', 'Aplicación', 'Instalación y avisos', 'phone']
  ];
  const account = accountSecurityPanels(panel) + panel('Tu perfil', `<p class="section-description">Mantén tus datos al día para personalizar tu experiencia.</p><form id="profile-form"><div class="field-grid">${field('Nombre','profile-name',u.name)}${field('Zona horaria','profile-timezone',u.timezone)}</div><p class="field-help">Usamos tu zona horaria para la agenda y los resúmenes diarios.</p><button class="btn btn-primary mt-3">Guardar perfil</button></form>`) + panel('Contraseña', `<p class="section-description">Protege tu espacio personal. Al cambiarla se cerrarán tus sesiones activas.</p><form id="password-change-form">${field('Contraseña actual','current-password','','password',{help:'Confirma tu contraseña actual para continuar.'})}<div class="field-grid">${field('Nueva contraseña','new-password','','password',{help:'Al menos 12 caracteres.'})}${field('Repite la nueva contraseña','confirm-password','','password')}</div><p id="password-change-error" class="error-text" role="alert"></p><button class="btn btn-primary mt-3">Cambiar contraseña</button></form>`);
  const content = {
    goals: parts.goals,
    account: account + panel('Sesión', '<p class="section-description">Cierra tu sesión en este dispositivo. Tus registros se conservarán.</p><button type="button" id="settings-logout" class="btn btn-light">Cerrar sesión</button>'),
    data: parts.data,
    application: panel('Apariencia', `<button type="button" id="settings-theme-toggle" class="btn btn-light appearance-toggle" aria-pressed="${getTheme() === 'dark'}">${icon('moon')}<span>Modo oscuro</span><span id="settings-theme-state">${getTheme() === 'dark' ? 'Activado' : 'Desactivado'}</span></button>`) + parts.application
  };
  return heading('Ajustes', 'Tu espacio, tus reglas. Personaliza cómo quieres cuidarte.') + `<div class="settings-layout"><div class="settings-rail"><div class="settings-categories" role="tablist" aria-label="Secciones de Ajustes">${categories.map(([id, label, description, glyph]) => `<button role="tab" id="setting-tab-${id}" data-setting-tab="${id}" aria-controls="setting-${id}" aria-selected="${id === settingsSection}" tabindex="${id === settingsSection ? 0 : -1}" class="setting-category ${id === settingsSection ? 'active' : ''}"><span class="setting-icon">${icon(glyph)}</span><span><strong>${label}</strong><small>${description}</small></span></button>`).join('')}</div><div class="privacy-card">${icon('shield')}<strong>Tu espacio es privado</strong><p>Tus metas, tus registros y tus datos. Siempre bajo tu control.</p></div></div><div class="settings-content">${categories.map(([id]) => `<section id="setting-${id}" role="tabpanel" aria-labelledby="setting-tab-${id}" ${id === settingsSection ? '' : 'hidden'}>${content[id]}</section>`).join('')}</div></div>`;
}

function bindSettings() {
  bindAccountSecurity({showAuth, toast});
  $('#settings-theme-toggle').onclick = toggleTheme;
  $('#settings-logout').onclick = signOut;
  const selectSection = id => {
    settingsSection = id;
    document.querySelectorAll('[data-setting-tab]').forEach(button => {
      const selected = button.dataset.settingTab === id;
      button.classList.toggle('active', selected);
      button.setAttribute('aria-selected', String(selected));
      button.tabIndex = selected ? 0 : -1;
    });
    document.querySelectorAll('.settings-content > section').forEach(section => section.hidden = section.id !== 'setting-' + id);
  };
  document.querySelectorAll('[data-setting-tab]').forEach(button => {
    button.onclick = () => selectSection(button.dataset.settingTab);
    button.onkeydown = e => {
      if (!['ArrowDown', 'ArrowUp', 'ArrowLeft', 'ArrowRight', 'Home', 'End'].includes(e.key)) return;
      e.preventDefault();
      const buttons = [...document.querySelectorAll('[data-setting-tab]')];
      const index = buttons.indexOf(button);
      const target = e.key === 'Home' ? 0 : e.key === 'End' ? buttons.length - 1 : (index + (['ArrowDown', 'ArrowRight'].includes(e.key) ? 1 : -1) + buttons.length) % buttons.length;
      selectSection(buttons[target].dataset.settingTab);
      buttons[target].focus();
    };
  });
  $('#profile-form').onsubmit = async e => {
    e.preventDefault();
    try {
      const user = await api('/profile', {
        method: 'PUT',
        body: {
          name: $('[name="profile-name"]').value,
          timezone: $('[name="profile-timezone"]').value
        }
      });
      Object.assign(session(), user);
      toast('Perfil actualizado');
      enter();
    } catch (error) {
      toast(error.message);
    }
  };
  $('#password-change-form').onsubmit = async e => {
    e.preventDefault();
    const currentPassword = $('[name="current-password"]').value;
    const newPassword = $('[name="new-password"]').value;
    const confirmation = $('[name="confirm-password"]').value;
    const error = $('#password-change-error');
    error.textContent = '';
    if (newPassword !== confirmation) {
      error.textContent = 'Las nuevas contraseñas no coinciden';
      return;
    }
    try {
      await api('/auth/password/change', {
        method: 'POST',
        body: {
          current_password: currentPassword,
          new_password: newPassword
        }
      });
      forget();
      toast('Contraseña actualizada. Inicia sesión de nuevo.');
      showAuth();
    } catch (requestError) {
      error.textContent = requestError.message;
    }
  };
}
return {settingsPage, bindSettings, selectSection: id => {settingsSection = id;}};
}
