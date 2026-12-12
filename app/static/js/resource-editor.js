import {
  api
} from './api.js';
import {
  resourceForm,
  readResource
} from './forms.js';
import {
  $
} from './ui.js';
import {
  titles
} from './navigation.js';
import {
  createLabel
} from './resource-cards.js';
export function createEditor({
  render,
  toast
}) {
  let editorGeneration = 0;
  async function openEditor(kind, record = {}) {
    const request = ++editorGeneration;
    const dialog = $('#editor');
    const fields = document.createElement('div');
    fields.id = 'editor-fields';
    $('#editor-fields').replaceWith(fields);
    $('#editor-title').textContent = record.id ? 'Editar · ' + titles[kind] : createLabel(kind);
    $('#editor-form [type="submit"]').textContent = record.id ? 'Guardar cambios' : createLabel(kind);
    $('#editor-error').textContent = '';
    $('#editor-form').querySelector('[type="submit"]').disabled = false;
    $('#editor-fields').innerHTML = '<div class="loading-state">Cargando formulario…</div>';
    $('#editor-form').onsubmit = e => e.preventDefault();
    dialog.showModal();
    try {
      await resourceForm(fields, kind, record);
      if (request !== editorGeneration || !dialog.open) return;
      $('#editor-form').onsubmit = async e => {
        e.preventDefault();
        const btn = e.submitter;
        btn.disabled = true;
        $('#editor-error').textContent = '';
        try {
          const body = readResource(fields, kind, record);
          await api('/' + kind + (record.id ? '/' + record.id : ''), {
            method: record.id ? 'PUT' : 'POST',
            headers: record.id ? {
              'If-Match': String(record.version)
            } : {},
            body
          });
          if (request !== editorGeneration) return;
          dialog.close();
          toast('Registro guardado');
          await render();
        } catch (error) {
          if (request === editorGeneration) $('#editor-error').textContent = error.message;
        } finally {
          if (request === editorGeneration) btn.disabled = false;
        }
      };
    } catch (error) {
      if (request === editorGeneration) $('#editor-error').textContent = error.message;
    }
  }
  $('#editor-close').onclick = $('#editor-cancel').onclick = () => $('#editor').close();

  function confirmDelete() {
    return new Promise(resolve => {
      $('#confirm-dialog').showModal();
      $('#confirm-yes').onclick = () => {
        $('#confirm-dialog').close();
        resolve(true);
      };
      $('#confirm-no').onclick = () => {
        $('#confirm-dialog').close();
        resolve(false);
      };
      $('#confirm-dialog').oncancel = () => resolve(false);
    });
  }

  function reset() {
    ++editorGeneration;
    const fields = document.createElement('div');
    fields.id = 'editor-fields';
    $('#editor-fields').replaceWith(fields);
    $('#editor-error').textContent = '';
    $('#editor').close();
    $('#confirm-dialog').close();
  }
  $('#editor').addEventListener('close', () => {
    $('#editor-form').querySelector('[type="submit"]').textContent = 'Guardar cambios';
    $('#editor-form').querySelector('[type="submit"]').disabled = false;
  });
  return {
    openEditor,
    confirmDelete,
    reset
  };
}
