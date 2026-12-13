import {api} from './api.js';
import {esc, dateToday} from './forms.js';
import {heading} from './ui.js';
import {dayItems, dayPanel, backlog} from './organization-view.js';

export function createOrganizationPage({state,nav,render,toast,openEditor,confirmDelete}) {
  let day=null, data=null, events=null;
  function unbind() {events?.abort();events=null;}
  function reset() {unbind();day=null;data=null;}
  async function page() {
    const generation=state.generation;
    const selected=day || dateToday();
    const result=await api('/planning/overview?day='+encodeURIComponent(selected));
    if(generation!==state.generation)return '';
    data=result;state.records=[];
    return `<div id="organization-overview">${heading('Organización','Tareas, recordatorios y eventos: todo lo que tienes por delante.',
      '<div class="heading-actions"><button class="btn btn-primary" data-org-add="tasks" aria-label="Añadir tarea">＋ Tarea</button><button class="btn btn-light" data-org-add="reminders" aria-label="Añadir recordatorio">＋ Recordatorio</button><button class="btn btn-light" data-org-add="calendar" aria-label="Añadir evento">＋ Evento</button></div>')}${nav.workspaceTabs('organizer')}<div class="organizer-toolbar"><label>Desde el día<input type="date" class="form-control" id="organizer-date" value="${esc(selected)}" required></label><button class="btn btn-light" id="organizer-today">Ir a hoy</button><button class="btn btn-light" id="organizer-refresh">Actualizar</button><p>Una tarea es algo por hacer; un recordatorio te avisa; un evento reserva tiempo.</p></div>${result.truncated?'<p class="error" role="status">Hay más registros de los que caben aquí. Usa «Gestionar por tipo» para consultar todos.</p>':''}<div class="organizer-days">${result.days.map((row,index)=>dayPanel(row,index,selected,dateToday())).join('')}</div><div class="organizer-backlogs">${backlog(selected===dateToday()?'Tareas vencidas':'Tareas anteriores a esta fecha',result.overdue)}${backlog('Tareas sin fecha',result.undated)}</div><p class="field-help">Los avisos web requieren la aplicación abierta. Editar o eliminar un evento recurrente afecta a toda su serie.</p></div>`;
  }
  function find(kind,id) {
    return [...(data?.days || []).flatMap(dayItems),...(data?.overdue.items || []).map(record=>({kind:'tasks',record})),
      ...(data?.undated.items || []).map(record=>({kind:'tasks',record}))].find(row=>row.kind===kind && row.record.id===id)?.record;
  }
  async function mutate(button,kind,id,options) {
    const generation=state.generation;
    const record=find(kind,id);
    if(!record)return;
    button.disabled=true;
    try {
      await api('/'+kind+'/'+id,{...options,headers:{'If-Match':String(record.version)}});
      if(generation===state.generation){
        toast('Cambio guardado');await render();
        if(state.generation===generation+1)document.querySelector('#organizer-date')?.focus();
      }
    } catch(error) {
      if(generation===state.generation)toast(error.status===409?'El registro ha cambiado. Actualiza la vista antes de repetir.':error.message);
    } finally {if(button.isConnected)button.disabled=false;}
  }
  function bind() {
    unbind();
    const root=document.querySelector('#organization-overview');if(!root)return;
    events=new AbortController();const signal=events.signal;
    root.querySelector('#organizer-date').addEventListener('change',event=>{
      if(event.target.value){day=event.target.value;render();}
    },{signal});
    root.querySelector('#organizer-refresh').addEventListener('click',render,{signal});
    root.querySelector('#organizer-today').addEventListener('click',()=>{day=null;render();},{signal});
    root.addEventListener('click',async event=>{
      const button=event.target.closest('button');if(!button)return;
      if(button.dataset.orgAdd){openEditor(button.dataset.orgAdd);return;}
      if(button.dataset.orgComplete){await mutate(button,'tasks',button.dataset.orgComplete,{method:'PATCH',body:{status:'done'}});return;}
      const generation=state.generation;
      if(button.dataset.orgEdit) {
        button.disabled=true;
        try {
          const record=await api('/'+button.dataset.kind+'/'+button.dataset.orgEdit);
          if(generation===state.generation)await openEditor(button.dataset.kind,record);
        } catch(error) {if(generation===state.generation)toast(error.message);}
        finally {if(button.isConnected)button.disabled=false;}
      }
      if(button.dataset.orgDelete && await confirmDelete() && generation===state.generation)
        await mutate(button,button.dataset.kind,button.dataset.orgDelete,{method:'DELETE'});
    },{signal});
  }
  return {render:page,bind,unbind,reset};
}
