import {api,session} from './api.js';
import {esc,dateToday} from './forms.js';
const days=['','Lunes','Martes','Miércoles','Jueves','Viernes','Sábado','Domingo'];
export function trainingPicker(state) {
  const plans=state.routines;
  if(state.error)return '<section class="panel summary-training" id="summary-training"><h2>Tu entrenamiento</h2><p>No se pudieron cargar tus rutinas.</p><button class="btn btn-light" id="summary-retry">Reintentar</button></section>';
  if(!plans.length)return '<section class="panel summary-training" id="summary-training"><h2>Tu entrenamiento</h2><p>Crea o importa tu rutina para entrenar ejercicio a ejercicio.</p><a class="btn btn-primary" href="#routine">Crear o importar mi rutina</a></section>';
  return `<section class="panel summary-training" id="summary-training"><div class="panel-head"><h2>Tu entrenamiento</h2><a href="#routine">Mis rutinas</a></div><div class="summary-training-fields"><div><label for="summary-routine">Rutina para entrenar</label><select class="form-select" id="summary-routine">${plans.map(r=>`<option value="${esc(r.id)}">${esc(r.title)}${r.active?' · Activa':''}</option>`).join('')}</select></div><div><label for="summary-day">Día de la rutina</label><select class="form-select" id="summary-day"></select></div></div><div class="training-week" role="img" aria-label="${esc((state.progress?.week||[]).map((d,i)=>['Lunes','Martes','Miércoles','Jueves','Viernes','Sábado','Domingo'][i]+': '+d.sessions+' sesiones').join(', '))}">${(state.progress?.week||[]).map(d=>`<span class="${d.sessions?'has-session':''}" title="${esc(d.date)} · ${d.sessions} sesiones"></span>`).join('')}</div><p id="summary-training-hint" class="field-help"></p><section class="summary-exercises" aria-labelledby="summary-exercise-count"><p id="summary-exercise-count">Ejercicios previstos</p><ol id="summary-exercise-preview"></ol></section><div class="summary-training-actions"><button class="btn btn-primary" type="button" id="summary-start-training">Iniciar entrenamiento</button>${state.drafts.length?`<a href="#session?id=${esc(state.drafts[0].id)}">Continuar sesión en curso</a>`:''}</div><p id="summary-training-error" role="status" class="error-text"></p>${plans.length===200?'<small>Se muestran 200 rutinas. Consulta todas en Mis rutinas.</small>':''}</section>`;
}
export function bindTrainingPicker(state) {
  const root=document.querySelector('#summary-training'),select=root?.querySelector('#summary-routine');if(!select)return;
  const owner=session()?.id,daySelect=root.querySelector('#summary-day'),button=root.querySelector('#summary-start-training');
  const localDay=new Date(dateToday()+'T12:00:00Z').getUTCDay()||7;
  let operation=null,loading=false;
  const selected=()=>state.routines.find(r=>r.id===select.value);
  const preview=()=>{
    operation=null;
    const plan=selected(),day=plan?.days.find(d=>d.day===Number(daySelect.value));
    root.querySelector('#summary-exercise-count').textContent=`${day?.exercises.length||0} ejercicios previstos`;
    root.querySelector('#summary-exercise-preview').innerHTML=(day?.exercises||[]).map(e=>`<li><span class="exercise-plan-marker" aria-hidden="true">○</span><strong>${esc(e.name)}</strong><span>${e.sets} series · ${esc(e.target||`${e.reps} rep · ${e.weight_kg} kg`)} · ${e.rest_seconds} s descanso</span></li>`).join('');
    const draft=state.drafts.find(d=>d.data.routine_id===plan?.id && d.day===day?.day);
    button.textContent=draft?'Continuar entrenamiento':'Iniciar entrenamiento';button.disabled=!day;
    root.querySelector('#summary-training-hint').textContent=day?.day===localDay?'Sesión de hoy según tu rutina.':'Puedes entrenar otro día de tu rutina; no se registra nada hasta finalizar.';
  };
  select.onchange=()=>{
    const plan=selected();daySelect.innerHTML=(plan?.days||[]).map(d=>`<option value="${d.day}">${days[d.day]} · ${d.exercises.length} ejercicios</option>`).join('');
    if(plan?.days.some(d=>d.day===localDay))daySelect.value=String(localDay);
    preview();
  };
  daySelect.onchange=preview;select.onchange();
  button.onclick=async()=>{
    if(loading)return;
    const plan=selected(),day=Number(daySelect.value),draft=state.drafts.find(d=>d.data.routine_id===plan?.id && d.day===day);
    if(draft){location.hash='session?id='+draft.id;return;}
    if(!plan)return;
    operation ||= crypto.randomUUID();loading=true;button.disabled=true;select.disabled=true;daySelect.disabled=true;
    root.setAttribute('aria-busy','true');root.querySelector('#summary-training-error').textContent='';
    try{
      const result=await api('/training-sessions/'+operation,{method:'POST',body:{routine_id:plan.id,day}});
      if(root.isConnected && session()?.id===owner)location.hash='session?id='+result.id;
    }catch(error){if(root.isConnected && session()?.id===owner)root.querySelector('#summary-training-error').textContent=error.message;}
    finally{loading=false;button.disabled=false;select.disabled=false;daySelect.disabled=false;root.removeAttribute('aria-busy');}
  };
}
