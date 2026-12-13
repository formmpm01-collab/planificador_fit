import {esc} from './forms.js';
import {number} from './ui.js';

export const calendarTime = date => Date.parse(date + 'T12:00:00Z');
export const chartDate = date => new Intl.DateTimeFormat('es-ES', {day:'numeric', month:'short', timeZone:'UTC'}).format(new Date(calendarTime(date)));
export const fullChartDate = date => new Intl.DateTimeFormat('es-ES', {dateStyle:'medium', timeZone:'UTC'}).format(new Date(calendarTime(date)));
const compact = value => new Intl.NumberFormat('es-ES', {notation:Math.abs(value)>=100000?'compact':'standard', maximumFractionDigits:2}).format(value);

function scale(values, fromZero, integers) {
  const low = fromZero ? 0 : Math.min(...values);
  const high = Math.max(...values, fromZero ? 1 : low);
  const padding = fromZero ? 0 : Math.max(.5, (high-low)*.12);
  const span = Math.max(1, high-low+2*padding);
  const raw = span/4, power = 10 ** Math.floor(Math.log10(raw));
  const step = Math.max(integers ? 1 : 0, [1,2,2.5,5,10].find(value=>value*power>=raw)*power);
  const min = fromZero ? 0 : Math.max(0, Math.floor((low-padding)/step)*step);
  const max = Math.max(min+step, Math.ceil((high+padding)/step)*step);
  return {min,max,ticks:Array.from({length:Math.round((max-min)/step)+1},(_,index)=>min+index*step)};
}

export function chartSVG(model, width, selected) {
  const height = 260, left = 60, right = width-18, top = 36, bottom = 194;
  const line = model.kind === 'weight';
  const points = model.points;
  const values = points.map(point=>point.value);
  if (line && model.goal != null) values.push(model.goal);
  const limits = scale(values, !line, model.kind === 'sessions');
  const y = value => bottom - (value-limits.min)/(limits.max-limits.min)*(bottom-top);
  const first = line ? calendarTime(points[0].date) : 0;
  const last = line ? calendarTime(points.at(-1).date) : points.length;
  const x = (point,index) => line ? (last===first ? (left+right)/2 : left+(calendarTime(point.date)-first)/(last-first)*(right-left)) : left+(index+.5)*(right-left)/points.length;
  let body = limits.ticks.map(value=>`<line class="chart-gridline" x1="${left}" x2="${right}" y1="${y(value)}" y2="${y(value)}"/><text x="${left-9}" y="${y(value)+4}" text-anchor="end">${esc(compact(value))}</text>`).join('');
  body += `<path class="chart-axis" d="M${left},${top}V${bottom}H${right}"/><text x="${left}" y="18">${esc(model.unit)}</text><text x="${(left+right)/2}" y="250" text-anchor="middle">${line?'Fecha del registro':'Periodo (7 días)'}</text>`;
  if (line) {
    if (model.goal != null) body += `<line class="chart-goal" x1="${left}" x2="${right}" y1="${y(model.goal)}" y2="${y(model.goal)}"/>`;
    if (points.length>1) body += `<polyline class="chart-trend" points="${points.map((point,index)=>`${x(point,index)},${y(point.value)}`).join(' ')}"/>`;
    body += points.map((point,index)=>`<circle class="chart-point ${index===selected?'is-selected':''}" data-point-index="${index}" cx="${x(point,index)}" cy="${y(point.value)}" r="${index===selected?6:4}"><title>${esc(fullChartDate(point.date))}: ${esc(number(point.value))} kg</title></circle>`).join('');
    const ticks = first===last ? [first] : [first,(first+last)/2,last];
    body += ticks.map((instant,index)=>`<text x="${ticks.length===1?(left+right)/2:left+index*(right-left)/(ticks.length-1)}" y="218" text-anchor="${ticks.length===1?'middle':index===0?'start':index===2?'end':'middle'}">${esc(chartDate(new Date(instant).toISOString().slice(0,10)))}</text>`).join('');
  } else {
    const barWidth = (right-left)/points.length*.55;
    body += points.map((point,index)=>`<rect class="chart-bar" x="${x(point,index)-barWidth/2}" y="${y(point.value)}" width="${barWidth}" height="${Math.max(0,bottom-y(point.value))}" rx="4"><title>${esc(point.label)}: ${esc(number(point.value))} ${esc(model.unit)}</title></rect><text class="chart-bar-value" x="${x(point,index)}" y="${y(point.value)-7}" text-anchor="middle">${esc(number(point.value))}</text><text x="${x(point,index)}" y="213" text-anchor="middle">${esc(chartDate(point.date))}<tspan x="${x(point,index)}" dy="14">${esc(chartDate(point.end))}</tspan></text>`).join('');
  }
  return `<svg viewBox="0 0 ${width} ${height}" role="img" aria-label="${esc(model.title)}. Eje vertical: ${esc(model.unit)}; eje horizontal: ${line?'fecha del registro':'periodos de siete días'}.">${body}</svg>`;
}
