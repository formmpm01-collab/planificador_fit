import {icon} from './icons.js';
import {session} from './api.js';

// Only in memory: no cart contents or account identifiers in browser storage.
const dismissed = new Set();
export function resetShoppingNotice() { dismissed.clear(); }
export function shoppingNotice(pendingCount) {
  const owner=session()?.id;
  if (!owner || !Number.isInteger(pendingCount) || pendingCount <= 0 || dismissed.has(owner)) return '';
  return `<aside id="shopping-notice" class="shopping-notice" role="status" aria-live="polite"><span class="shopping-notice-icon" aria-hidden="true">${icon('cart')}</span><div><strong>Te queda compra pendiente</strong><p><span class="shopping-notice-count">${pendingCount}</span> ${pendingCount===1?'artículo':'artículos'} por comprar.</p><a href="#shopping">Ver mi compra <span aria-hidden="true">→</span></a></div><button type="button" class="icon-button" id="dismiss-shopping-notice" aria-label="Cerrar aviso de compra">×</button></aside>`;
}
export function bindShoppingNotice() {
  const notice=document.querySelector('#shopping-notice');
  if (!notice)return;
  notice.querySelector('#dismiss-shopping-notice').onclick=()=>{
    const owner=session()?.id;if(owner)dismissed.add(owner);
    notice.remove();
    document.querySelector('.quick-actions a')?.focus({preventScroll:true});
  };
}
