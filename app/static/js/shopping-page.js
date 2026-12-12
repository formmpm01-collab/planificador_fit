import {api} from './api.js';
import {esc} from './forms.js';
import {$, number, dateLabel, heading, panel, empty} from './ui.js';
import {recordCard} from './resource-cards.js';
export function createShoppingPage({
  state,
  nav,
  render,
  toast,
  openEditor,
  bindPage,
  bindExtras
}) {
  let shoppingHistory = [];
  const {
    filterParams,
    workspaceTabs,
    filterBar
  } = nav;

  function purchaseCard(item) {
    return `<article class="record-card"><div class="record-top"><span class="eyebrow">Comprado</span><small>${dateLabel(item.purchased_at)}</small></div><h3>${esc(item.title)}</h3><p>${number(item.quantity)} ${esc(item.unit)} <span class="tag">${esc(item.category)}</span> · ${esc(item.supermarket || 'Sin supermercado')}</p></article>`;
  }

  function shoppingGroups(items) {
    const groups = new Map();
    for (const item of items) {
      const store = item.supermarket || 'Sin supermercado';
      if (!groups.has(store)) groups.set(store, []);
      groups.get(store).push(item);
    }
    return [...groups].sort(([a], [b]) => a.localeCompare(b, 'es')).map(([store, rows]) =>
      `<h3 class="shopping-store-title">🛒 ${esc(store)}</h3>${rows.map(item => recordCard('shopping',item)).join('')}`
      ).join('');
  }
  async function shoppingPage() {
    const pageGeneration = state.generation;
    const [list, history] = await Promise.all([api('/shopping?' + filterParams() + '&status=pending'), api(
      '/shopping/history?' + filterParams())]);
    if (pageGeneration !== state.generation) return '';
    state.records = list.items;
    shoppingHistory = history.items;
    const pending =
      `<div id="shopping-pending-grid" class="record-grid mt-3">${shoppingGroups(state.records)}</div>${state.records.length ? '' : empty('No tienes nada pendiente. Añade lo que necesites comprar.')}<button class="btn btn-light btn-sm mt-3" id="shopping-more" ${state.records.length < 50 ? 'hidden' : ''}>Cargar más artículos</button>`;
    const past =
      `<div id="shopping-history-grid" class="record-grid mt-3">${shoppingHistory.map(purchaseCard).join('')}</div>${shoppingHistory.length ? '' : empty('Todavía no hay compras registradas.')}<button class="btn btn-light btn-sm mt-3" id="history-more" ${shoppingHistory.length < 50 ? 'hidden' : ''}>Cargar más compras</button>`;
    return heading('Lista de la compra', 'Prepara lo que necesitas y conserva el historial de tus compras.',
        '<button class="btn btn-light" id="download-shopping">Descargar lista</button><details class="shopping-tools secondary-section"><summary>Más opciones</summary><button class="btn btn-light" id="shopping-reminder">Recordarme la compra</button><button class="btn btn-light" id="use-favorite">☆ Favoritos</button><button class="btn btn-light" id="save-shopping-list">Guardar lista favorita</button></details><button class="btn btn-primary" id="new-record">＋ Añadir artículo</button>'
        ) + workspaceTabs('shopping') + filterBar('shopping') +
      '<p class="field-help">El intervalo de fechas filtra el historial de compras.</p>' + panel(
        'Pendiente de comprar', pending) +
      `<details class="panel shopping-history secondary-section"><summary>Historial de compras</summary>${past}</details>`;
  }
  async function loadShopping(history) {
    const generation = state.generation;
    const button = $(history ? '#history-more' : '#shopping-more');
    button.disabled = true;
    try {
      const items = history ? shoppingHistory : state.records;
      const data = await api((history ? '/shopping/history?' : '/shopping?status=pending&') + filterParams(
        items.length));
      if (generation !== state.generation) return;
      items.push(...data.items);
      $(history ? '#shopping-history-grid' : '#shopping-pending-grid').insertAdjacentHTML('beforeend', data
        .items.map(item => history ? purchaseCard(item) : recordCard('shopping', item)).join(''));
      if (!history) $('#shopping-pending-grid').innerHTML = shoppingGroups(state.records);
      button.hidden = data.items.length < 50;
      bindPage();
      bindExtras();
    } catch (error) {
      if (generation === state.generation) toast(error.message);
    } finally {
      button.disabled = false;
    }
  }

  function bind() {
    if ($('#shopping-reminder')) $('#shopping-reminder').onclick = () => openEditor('reminders', {
      title: 'Hacer la compra',
      repeat: 'weekly'
    });
    if ($('#download-shopping')) $('#download-shopping').onclick = async () => {
      const button = $('#download-shopping');
      button.disabled = true;
      try {
        const blob = await api('/shopping/export', {
          blob: true
        });
        const url = URL.createObjectURL(blob),
          link = document.createElement('a');
        link.href = url;
        link.download = 'compra-fitlife.txt';
        link.click();
        setTimeout(() => URL.revokeObjectURL(url), 1000);
      } catch (error) {
        if (generation === state.generation) toast(error.message);
      } finally {
        button.disabled = false;
      }
    };
    if ($('#shopping-more')) $('#shopping-more').onclick = () => loadShopping(false);
    if ($('#history-more')) $('#history-more').onclick = () => loadShopping(true);
  }

  function reset() {
    shoppingHistory = [];
  }
  return {
    render: shoppingPage,
    bind,
    reset
  };
}
