import {api} from './api.js';
import {dateToday} from './forms.js';
import {dayItems, organizationView} from './organization-view.js';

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
    return organizationView(result,selected,dateToday(),nav.workspaceTabs('organizer'));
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
