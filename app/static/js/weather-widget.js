import {api,session} from './api.js';
import {esc} from './forms.js';
import {icon} from './icons.js';
import {locationPicker,bindLocationPicker} from './location-picker.js';
import {weatherArt} from './weather-art.js';

export function weatherWidget({compact=false}={}) {
  const widget = `<section id="weather-panel" class="weather-widget" aria-label="El tiempo en tu municipio"><div id="weather-result" role="status" aria-live="polite"><div class="weather-placeholder"><span class="weather-kicker">EL TIEMPO CONTIGO</span><h2>Un vistazo al cielo</h2><p>Cargando tu municipio…</p>${weatherArt('12','welcome')}</div></div><div class="weather-location-actions"><button type="button" id="weather-change" aria-controls="weather-location-editor" aria-expanded="false">${icon('pin')} Elegir municipio</button><button type="button" id="weather-refresh" hidden>${icon('refresh')} Actualizar</button><a href="https://www.aemet.es/es/nota_legal" target="_blank" rel="noopener noreferrer">Fuente: AEMET</a></div><details id="weather-location-editor"><summary>Cambiar ubicación</summary><div class="weather-location-content">${locationPicker('summary-location')}<div class="weather-location-save"><button class="btn btn-primary" type="button" id="weather-save">Guardar municipio</button><button class="text-button" type="button" id="weather-remove">Quitar ubicación</button></div><p id="weather-location-error" role="status"></p></div></details></section>`;
  return compact?`<details id="weather-menu"><summary id="weather-brief" aria-label="Abrir previsión meteorológica">☁ <span id="weather-brief-label">El tiempo</span></summary>${widget}</details>`:widget;
}

const degrees=n=>n==null?'—':`${Math.round(n)}°`;
function forecastView(data) {
  const issuedDay=data.issued_at.split('T')[0],issuedTime=(data.issued_at.split('T')[1]||'').slice(0,5);
  const issuedLabel=new Intl.DateTimeFormat('es-ES',{day:'numeric',month:'short',timeZone:'UTC'}).format(new Date(issuedDay+'T12:00:00Z'))+' · '+issuedTime;
  const date=d=>new Date(d+'T12:00:00Z'), current=data.days[0];
  const label=data.forecast_at?'Previsión · '+new Date(data.forecast_at).toLocaleTimeString('es-ES',{hour:'2-digit',minute:'2-digit',timeZone:data.timezone}):'Máxima prevista para hoy';
  return `<div class="weather-sky ${data.sky_code.endsWith('n')?'weather-night':''}"><div class="weather-hero"><div class="weather-main-art">${weatherArt(data.sky_code,'hero')}</div><div class="weather-place"><span class="weather-kicker">TU MUNICIPIO</span><h2>${esc(data.city)}</h2><p>${esc(data.sky_description||'Previsión meteorológica')}</p><span class="weather-highlow">Máx. ${degrees(current.temperature_max_c)} <span>·</span> Mín. ${degrees(current.temperature_min_c)}</span></div><div class="weather-reading"><strong class="weather-temperature">${degrees(data.temperature_c)}</strong><span class="weather-forecast-label">${esc(label)}</span></div></div><details class="weather-forecast-details"><summary>Ver previsión · 5 días</summary><div class="weather-outlook"><div class="weather-outlook-heading"><span>${icon('plan')} PRÓXIMOS DÍAS</span><small>${data.wind_kmh==null?'Predicción municipal':`Viento ${esc(data.wind_kmh)} km/h`}</small></div><div class="weather-daily-strip">${data.days.slice(0,5).map((day,i)=>`<article class="weather-daily"><h3>${i===0?'Hoy':i===1?'Mañana':esc(new Intl.DateTimeFormat('es-ES',{weekday:'short',timeZone:'UTC'}).format(date(day.date)))}</h3>${weatherArt(day.sky_code,'day-'+i)}<div><strong>${degrees(day.temperature_max_c)}</strong><span>${degrees(day.temperature_min_c)}</span></div><small>${icon('drop')} ${day.rain_probability_percent==null?'—':esc(day.rain_probability_percent)+' %'}</small></article>`).join('')}</div></div></details></div><p class="weather-source-date">Predicción AEMET · Actualizada <time datetime="${esc(data.issued_at)}">${esc(issuedLabel)}</time>${data.cached?' · En caché':''}</p>`;
}

export function bindWeather() {
  const panel=document.querySelector('#weather-panel');if(!panel)return;
  const owner=session()?.id,result=panel.querySelector('#weather-result'),editor=panel.querySelector('#weather-location-editor'),error=panel.querySelector('#weather-location-error');
  let selected=null,version=0,place=null,loading=false;
  const valid=()=>panel.isConnected&&session()?.id===owner;
  bindLocationPicker('summary-location',id=>{selected=id;});
  const load=async()=>{
    if(loading)return;loading=true;result.setAttribute('aria-busy','true');
    try {
      const state=await api('/weather/location');if(!valid())return;version=state.version;place=state.municipality;
      panel.querySelector('#weather-refresh').hidden=!place;
      panel.querySelector('#weather-change').innerHTML=icon('pin')+(place?'Cambiar municipio':'Elegir municipio');
      const brief=document.querySelector('#weather-brief-label');if(brief)brief.textContent=place?.name||'Elegir municipio';
      if(!place){result.innerHTML=`<div class="weather-placeholder"><span class="weather-kicker">EL TIEMPO CONTIGO</span><h2>Tu día empieza aquí</h2><p>Elige tu municipio para ver su previsión cada vez que abras Hoy.</p>${weatherArt('12','empty')}</div>`;return;}
      const data=await api('/weather');if(valid()){result.innerHTML=forecastView(data);const brief=document.querySelector('#weather-brief-label');if(brief)brief.textContent=data.city+' · '+degrees(data.temperature_c);}
    } catch(e){if(valid())result.innerHTML=`<div class="weather-placeholder weather-error"><span class="weather-kicker">EL TIEMPO${place?' EN '+esc(place.name):''}</span><h2>El cielo puede esperar</h2><p>${esc(e.message)}</p>${weatherArt('16','unavailable')}</div>`;}
    finally {loading=false;result.removeAttribute('aria-busy');}
  };
  panel.querySelector('#weather-change').onclick=()=>{editor.open=!editor.open;panel.querySelector('#weather-change').setAttribute('aria-expanded',String(editor.open));if(editor.open)panel.querySelector('#summary-location-query').focus();};
  panel.querySelector('#weather-refresh').onclick=load;
  const save=async code=>{
    error.textContent='';
    try {
      const state=await api('/weather/location',{method:'PUT',headers:{'If-Match':String(version)},body:{municipality:code}});
      if(!valid())return;version=state.version;editor.open=false;panel.querySelector('#weather-change').setAttribute('aria-expanded','false');await load();
    } catch(e){if(valid())error.textContent=e.message;}
  };
  panel.querySelector('#weather-save').onclick=()=>{if(!selected){error.textContent='Selecciona un municipio de la lista.';return;}save(selected);};
  panel.querySelector('#weather-remove').onclick=()=>save(null);
  const menu=document.querySelector('#weather-menu');
  if(menu)menu.addEventListener('keydown',event=>{if(event.key==='Escape'){menu.open=false;menu.querySelector('summary').focus();}});
  load();
}
