import {$} from './ui.js';
import {
  api
} from './api.js';
export function createResourceActions({
  state,
  nav,
  render,
  toast,
  openEditor,
  confirmDelete
}) {
  const {
    activeKind
  } = nav;
  async function completeTask(id) {
    try {
      const r = state.records.find(r => r.id === id) || await api('/tasks/' + id);
      await api('/tasks/' + id, {
        method: 'PUT',
        headers: {
          'If-Match': String(r.version)
        },
        body: {
          title: r.title,
          notes: r.notes,
          priority: r.priority,
          status: 'done',
          due_date: r.due_date
        }
      });
      toast('Una cosa menos. ¡Bien hecho!');
      render();
    } catch (error) {
      toast(error.message);
    }
  }
  async function purchaseShopping(id) {
    try {
      const item = state.records.find(record => record.id === id) || await api('/shopping/' + id);
      await api('/shopping/' + id + '/purchase', {
        method: 'POST',
        headers: {
          'If-Match': String(item.version)
        }
      });
      toast('Compra guardada en tu historial');
      render();
    } catch (error) {
      toast(error.message);
    }
  }

  function bind() {
    document.querySelectorAll('[data-tab]').forEach(b => b.onclick = () => {
      location.hash = b.dataset.tab;
    });
    if ($('#new-record')) $('#new-record').onclick = () => openEditor(activeKind());
    document.querySelectorAll('[data-edit]').forEach(b => b.onclick = () => openEditor(activeKind(), state
      .records.find(r => r.id === b.dataset.edit)));
    document.querySelectorAll('[data-delete]').forEach(b => b.onclick = async () => {
      if (await confirmDelete()) {
        try {
          const r = state.records.find(r => r.id === b.dataset.delete);
          await api('/' + activeKind() + '/' + r.id, {
            method: 'DELETE',
            headers: {
              'If-Match': String(r.version)
            }
          });
          toast('Registro eliminado');
          render();
        } catch (error) {
          toast(error.message);
        }
      }
    });
    document.querySelectorAll('[data-task],[data-complete]').forEach(b => b.onclick = () => completeTask(b
      .dataset.task || b.dataset.complete));
    document.querySelectorAll('[data-reminder-edit]').forEach(button => button.onclick = async () => {
      try {
        await openEditor('reminders', await api('/reminders/' + button.dataset.reminderEdit));
      } catch (error) {
        toast(error.message);
      }
    });
    document.querySelectorAll('[data-purchase]').forEach(b => b.onclick = () => purchaseShopping(b.dataset
      .purchase));
  }
  return {
    bind
  };
}
