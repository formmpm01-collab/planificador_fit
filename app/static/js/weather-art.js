// Local vector stickers; no external image, font or tracking request.
export function weatherArt(code='',key='weather') {
  const n=Number.parseInt(code,10),night=code.endsWith('n');
  const rain=[23,24,25,26,43,44,45,46,61,62,63,64,71,72,73,74].includes(n);
  const snow=[33,34,35,36,51,52,53,54].includes(n);
  const clear=n===11,partial=[12,13,14].includes(n),id=key.replace(/[^a-z0-9-]/gi,'');
  const sun=`<circle cx="58" cy="47" r="24" fill="url(#${id}-sun)"/><g stroke="#ffd77b" stroke-width="4" stroke-linecap="round"><path d="M58 10v-6m0 86v-6M21 47h-7m88 0h-7M32 21l-5-5m57 57 5 5M32 73l-5 5m57-57 5-5"/></g>`;
  const moon='<path d="M76 16a31 31 0 1 0 24 50c-24 5-43-23-24-50Z" fill="#eadfff"/><g fill="#f5ebff"><path d="m30 19 2 6 6 2-6 2-2 6-2-6-6-2 6-2Z"/><circle cx="101" cy="24" r="2"/></g>';
  const cloud=`<path d="M34 92C11 92 8 61 29 55c0-32 48-38 59-10 29-8 43 40 14 47Z" fill="url(#${id}-cloud)"/>`;
  const drops='<g stroke="#87dfff" stroke-width="5" stroke-linecap="round"><path d="m39 105-5 10m31-10-5 10m31-10-5 10"/></g>';
  const flakes='<g fill="#e9f8ff"><circle cx="36" cy="108" r="3"/><circle cx="64" cy="114" r="3"/><circle cx="92" cy="108" r="3"/></g>';
  return `<svg class="weather-sticker" width="64" height="64" viewBox="0 0 132 132" aria-hidden="true"><defs><linearGradient id="${id}-sun" x2="1" y2="1"><stop stop-color="#ffe9a8"/><stop offset="1" stop-color="#ffaf57"/></linearGradient><linearGradient id="${id}-cloud" x2="0" y2="1"><stop stop-color="#ffffff"/><stop offset="1" stop-color="#b9cef0"/></linearGradient></defs>${clear?(night?moon:sun):partial?(night?moon:sun)+cloud:cloud}${rain?drops:''}${snow?flakes:''}</svg>`;
}
