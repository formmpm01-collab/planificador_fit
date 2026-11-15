import json
import pytest
from cryptography.fernet import Fernet


pytestmark = [pytest.mark.security]

class MemoryStore:
    def __init__(self):
        self.values = {}
    def get(self, key):
        return self.values.get(key)
    def set(self, key, value):
        self.values[key] = value


def test_existing_keys_migrate_without_remaining_in_settings(tmp_path):
    from app.desktop import prepare_data
    store = MemoryStore()
    values = {'secret_key':'s'*48, 'encryption_key':Fernet.generate_key().decode()}
    (tmp_path/'settings.json').write_text(json.dumps(values))
    data = prepare_data(tmp_path, credential_store=store)
    assert data.secret_key == values['secret_key']
    assert 'secret_key' not in json.loads((tmp_path/'settings.json').read_text())
    assert prepare_data(tmp_path, credential_store=store) == data
    # Missing keychain entry must never silently generate a key for an existing vault.
    store.values.clear()
    with pytest.raises(RuntimeError, match='claves'):
        prepare_data(tmp_path, credential_store=store)


def test_unavailable_store_preserves_legacy_keys_and_database(tmp_path):
    from app.desktop import prepare_data
    class UnavailableStore(MemoryStore):
        def set(self, key, value):
            raise RuntimeError('OS locked')
    values = {'secret_key':'s'*48, 'encryption_key':Fernet.generate_key().decode()}
    path = tmp_path/'settings.json'
    path.write_text(json.dumps(values))
    with pytest.raises(RuntimeError):
        prepare_data(tmp_path, credential_store=UnavailableStore())
    assert json.loads(path.read_text()) == values
