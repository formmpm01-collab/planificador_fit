import {esc} from './forms.js';
import {icon} from './icons.js';
const fmt=n=>new Intl.NumberFormat('es-ES',{maximumFractionDigits:1}).format(n);
function activityStat(label,value,target,unit,glyph,tone) {
 const percent=target>0?Math.min(100,Math.max(0,value/target*100)):0;
 return `<article class="goal-card week-stat week-${tone}"><div class="week-label"><span class="week-symbol">${icon(glyph)}</span><span>${label}</span></div><p class="goal-value"><strong>${fmt(value)}</strong><small>${target?`de ${fmt(target)}${unit?' '+unit:''}`:'Sin meta definida'}</small></p><div class="week-stat-foot"><div class="week-track" role="progressbar" aria-label="${label}" aria-valuenow="${Math.round(percent)}" aria-valuemin="0" aria-valuemax="100" aria-valuetext="${target?fmt(value)+' de '+fmt(target):fmt(value)+', sin meta definida'}"><span style="width:${percent}%"></span></div></div></article>`;
}
export function summaryStatus(p) {
 const w=p.weight;
 return `<section class="progress-overview week-overview" aria-label="Progreso semanal"><header class="week-heading"><h2>Tu semana, de un vistazo</h2><div class="week-tools"><button type="button" class="text-button" id="weekly-open" aria-label="Ver evolución semanal">Ver evolución ${icon('arrow')}</button><a href="#settings" aria-label="Editar metas">${icon('settings')}</a></div></header><div class="goal-grid">${activityStat('Entrenamientos',p.weekly_sessions,p.settings.weekly_workouts,'sesiones','move','training')}${activityStat('Hábitos de la semana',p.habits_completed,p.habits_planned,'','target','habits')}<article class="goal-card goal-card-weight week-stat week-weight"><div class="week-label"><span class="week-symbol">${icon('user')}</span><span>Peso actual</span></div><p class="goal-value"><strong>${w.latest===null?'—':fmt(w.latest)}</strong><small>kg</small></p><div class="week-stat-foot"><span class="week-weight-target">${w.target===null?'Sin meta de peso':`Meta ${esc(fmt(w.target))} kg`}</span><a href="#progress">Registrar medidas ${icon('arrow')}</a></div></article></div></section>`;
}
