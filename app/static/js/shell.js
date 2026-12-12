import {pollReminders} from './wellness.js';
import {$} from './ui.js';
import {session} from './api.js';
import {modules} from './navigation.js';
import {icon} from './icons.js';
export function createShell({
  route,
  signOut
}) {
  let toastTimer;
  const availableModules = () => modules;

  function toast(message) {
    $('#toast').textContent = message;
    $('#toast').hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => $('#toast').hidden = true, 5000);
  }

  function enter() {
    const u = session();
    $('#auth-screen').hidden = true;
    $('#shell').hidden = false;
    $('#profile-name').textContent = u.name;
    $('#profile-role').textContent = 'Mi espacio personal';
    pollReminders(toast);
    $('#navigation').innerHTML = availableModules().map(([id, title, icon]) =>
      `<a href="#${id}" data-nav="${id}"><span class="nav-icon" aria-hidden="true">${icon}</span>${title}</a>`
      ).join('');
    $('#mobile-navigation').innerHTML = availableModules().map(([id, title, icon]) =>
      `<a href="#${id}" data-mobile-nav="${id}">${icon}<span>${title}</span></a>`).join('');
    $('#theme-toggle').innerHTML = icon('moon') + '<span>Cambiar apariencia</span>';
    $('#logout').innerHTML = icon('logout') + '<span>Cerrar sesión</span>';
    const initials = u.name.split(/\s+/).slice(0, 2).map(n => n[0]).join('').toUpperCase();
    $('#avatar').textContent = initials;
    $('#top-avatar').textContent = initials;
    $('#today-label').textContent = new Intl.DateTimeFormat('es-ES', {
      weekday: 'short',
      day: 'numeric',
      month: 'long',
      timeZone: u.timezone
    }).format(new Date());
    route();
  }
  let theme = localStorage.getItem('fitlife-theme') || (matchMedia('(prefers-color-scheme: dark)').matches ?
    'dark' : 'light');

  function applyTheme() {
    document.documentElement.dataset.bsTheme = theme;
    document.querySelector('meta[name="theme-color"]').content = theme === 'dark' ? '#0d1426' : '#6152e7';
    if ($('#settings-theme-toggle')) {
      $('#settings-theme-toggle').setAttribute('aria-pressed', String(theme === 'dark'));
      $('#settings-theme-state').textContent = theme === 'dark' ? 'Activado' : 'Desactivado';
    }
  }
  applyTheme();

  function toggleTheme() {
    theme = theme === 'dark' ? 'light' : 'dark';
    applyTheme();
    localStorage.setItem('fitlife-theme', theme);
  }
  $('#theme-toggle').onclick = toggleTheme;
  return {
    toast,
    enter,
    toggleTheme,
    getTheme: () => theme,
    destroy: () => clearTimeout(toastTimer)
  };
}
