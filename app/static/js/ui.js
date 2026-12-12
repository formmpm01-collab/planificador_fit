import {
  session
} from './api.js';
import {
  esc
} from './forms.js';
import {
  icon
} from './icons.js';
const $ = s => document.querySelector(s);
const number = v => new Intl.NumberFormat('es-ES', {
  maximumFractionDigits: 1
}).format(v || 0);
const dateLabel = v => v ? new Intl.DateTimeFormat('es-ES', {
  day: 'numeric',
  month: 'short',
  ...(v.includes('T') ? {
    timeZone: session()?.timezone
  } : {})
}).format(new Date(v.includes('T') ? v : v + 'T12:00:00')) : 'Sin fecha';
const hour = v => v ? new Intl.DateTimeFormat('es-ES', {
  hour: '2-digit',
  minute: '2-digit',
  timeZone: session().timezone
}).format(new Date(v)) : 'Todo el día';
const empty = (text, link = '', label = '') =>
  `<div class="empty"><span class="empty-symbol">✧</span>${esc(text)}${link?`<br><a href="${link}">${esc(label)} →</a>`:''}</div>`;
const heading = (title, subtitle, actions = '') =>
  `<div class="page-heading"><div><span class="eyebrow">TU BIENESTAR, DÍA A DÍA</span><h1>${esc(title)}</h1><p>${esc(subtitle)}</p></div><div class="heading-actions">${actions}</div></div>`;
const panel = (title, content, link = '', label = 'Ver todo') =>
  `<section class="panel"><div class="panel-head"><h3>${esc(title)}</h3>${link?`<a href="${link}">${label} ↗</a>`:''}</div>${content}</section>`;

function metric(label, value, unit, foot, glyph, color = '') {
  return `<section class="metric"><div class="metric-head">${label}<span class="metric-icon ${color}">${icon(glyph === '↗' ? 'move' : glyph === '♧' ? 'food' : glyph === '☑' || glyph === '🛒' ? 'list' : 'target')}</span></div><div class="metric-value"><strong>${value}</strong><span>${unit}</span></div><div class="metric-foot">${foot}</div></section>`;
}

function eventRows(items) {
  return items.slice(0, 5).map((e, i) =>
    `<div class="mini-row"><span class="time-marker">${hour(e.start_at)}</span><div class="event-line ${i%2?'purple':''}"><strong>${esc(e.title)}</strong><small>${esc(e.location || (e.end_at?`${hour(e.start_at)} – ${hour(e.end_at)}`:'Todo el día'))}</small></div></div>`
    ).join('');
}
export {
  $,
  number,
  dateLabel,
  hour,
  empty,
  heading,
  panel,
  metric,
  eventRows
};
