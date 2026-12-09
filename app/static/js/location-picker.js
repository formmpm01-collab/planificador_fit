import {api} from './api.js';
import {esc} from './forms.js';
import {icon} from './icons.js';

export function locationPicker(id) {
  return `<div class="location-picker" id="${id}"><button type="button" class="btn location-gps">${icon('pin')} Usar mi ubicación</button><span class="location-or">o elige tu municipio</span><label class="form-label" for="${id}-query">Municipio</label><input id="${id}-query" type="search" class="form-control" placeholder="Ej. Alcalá de Henares" autocomplete="off" role="combobox" aria-autocomplete="list" aria-expanded="false" aria-controls="${id}-results"><ul id="${id}-results" class="municipality-results" role="listbox" aria-label="Municipios encontrados" hidden></ul><p class="location-status" role="status" aria-live="polite"></p><p class="location-privacy">Solo guardamos el municipio. Al usar ubicación, se pide permiso y se envía una posición aproximada al IGN para identificarlo.</p></div>`;
}

export function bindLocationPicker(id,onChange) {
  const root=document.getElementById(id), input=root.querySelector('input'), list=root.querySelector('ul'), status=root.querySelector('[role=status]');
  let timer, generation=0;
  const hide=()=>{list.hidden=true;input.setAttribute('aria-expanded','false');};
  const choose=row=>{input.value=`${row.name} · ${row.province}`;hide();onChange(row.id);status.textContent='Municipio seleccionado. Puedes cambiarlo cuando quieras.';};
  input.oninput=()=>{
    clearTimeout(timer);const version=++generation;onChange(null);hide();
    const query=input.value.trim();if(query.length<2)return;
    timer=setTimeout(async()=>{
      try {
        const data=await api('/weather/municipalities?q='+encodeURIComponent(query));
        if(!root.isConnected||version!==generation)return;
        list.innerHTML=data.items.map(row=>`<li role="presentation"><button type="button" role="option" data-municipality="${esc(row.id)}"><strong>${esc(row.name)}</strong><small>${esc(row.province)}</small></button></li>`).join('');
        list.hidden=!data.items.length;input.setAttribute('aria-expanded',String(!list.hidden));
        status.textContent=data.items.length?'Selecciona tu municipio.':'No se encontraron municipios. Prueba otro nombre.';
        list.querySelectorAll('button').forEach(button=>button.onclick=()=>choose(data.items.find(row=>row.id===button.dataset.municipality)));
      } catch(error){if(root.isConnected&&version===generation)status.textContent=error.message;}
    },250);
  };
  input.onkeydown=event=>{if(event.key==='ArrowDown'&&!list.hidden){event.preventDefault();list.querySelector('button')?.focus();}if(event.key==='Escape')hide();};
  list.onkeydown=event=>{
    const buttons=[...list.querySelectorAll('button')], index=buttons.indexOf(document.activeElement);
    if(['ArrowDown','ArrowUp'].includes(event.key)){event.preventDefault();buttons[(index+(event.key==='ArrowDown'?1:-1)+buttons.length)%buttons.length]?.focus();}
    if(event.key==='Escape'){hide();input.focus();}
  };
  root.querySelector('.location-gps').onclick=async event=>{
    if(!navigator.geolocation){status.textContent='Tu dispositivo no ofrece ubicación aquí. Busca el municipio por nombre.';return;}
    const button=event.currentTarget,version=++generation;clearTimeout(timer);button.disabled=true;status.textContent='Esperando permiso de ubicación…';
    try {
      const position=await new Promise((resolve,reject)=>navigator.geolocation.getCurrentPosition(resolve,reject,{enableHighAccuracy:false,timeout:10000,maximumAge:300000}));
      const row=await api('/weather/locate',{method:'POST',body:{latitude:Math.round(position.coords.latitude*100)/100,longitude:Math.round(position.coords.longitude*100)/100}});
      if(root.isConnected&&version===generation){choose(row);status.textContent='Municipio sugerido por tu ubicación. Revísalo antes de guardar.';}
    } catch {if(root.isConnected&&version===generation)status.textContent='No pudimos usar tu ubicación. Puedes buscar tu municipio por nombre.';}
    finally {button.disabled=false;}
  };
  return {reset(){++generation;clearTimeout(timer);input.value='';hide();status.textContent='';onChange(null);}};
}
