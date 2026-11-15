import pytest
from contextlib import closing
from cryptography.fernet import Fernet
from app.database.vault import VaultConnection


pytestmark = [pytest.mark.security]

def test_erasure_removes_subject_from_encrypted_history_and_preserves_other_user(tmp_path):
    from app.services.erasure import purge_histories
    folder = tmp_path/'migration-backups'
    folder.mkdir()
    path, key = folder/'old.db', Fernet.generate_key().decode()
    db = VaultConnection.open(path, key)
    db.execute('create table users(id text primary key, name text)')
    db.execute('create table tasks(id text primary key, owner_id text references users(id), title text)')
    db.execute("insert into users values('deleted','PRIVATE_ERASE_NAME'),('kept','Other')")
    db.execute("insert into tasks values('a','deleted','PRIVATE_ERASE_TASK'),('b','kept','Keep me')")
    db.commit()
    db.close()
    purge_histories(folder, key, 'deleted')
    with closing(VaultConnection.open(path,key)) as db:
        assert db.execute('select id from users').fetchall() == [('kept',)]
        assert db.execute('select title from tasks').fetchall() == [('Keep me',)]
        image = db.serialize()
        assert b'PRIVATE_ERASE_NAME' not in image and b'PRIVATE_ERASE_TASK' not in image
    purge_histories(folder, key, 'deleted')  # Retrying is safe.
    assert path.read_bytes().startswith(b'FITLIFE-VAULT-1\x00')


def test_erasure_rejects_unrecognized_history_without_changing_it(tmp_path):
    from app.services.erasure import purge_histories
    path = tmp_path/'broken.db'
    path.write_bytes(b'not-a-database')
    with pytest.raises(ValueError):
        purge_histories(tmp_path, Fernet.generate_key().decode(), 'deleted')
    assert path.read_bytes() == b'not-a-database'
