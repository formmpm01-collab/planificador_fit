import sqlite3
from pathlib import Path
from contextlib import closing
from concurrent.futures import ThreadPoolExecutor
import pytest
from cryptography.fernet import Fernet


pytestmark = [pytest.mark.security]

def test_vault_encrypts_migrates_and_reopens_without_plaintext(tmp_path):
    from app.database.vault import VaultConnection, MAGIC
    path = tmp_path / 'private.db'
    with closing(sqlite3.connect(path)) as legacy, legacy:
        legacy.execute('create table sample (value text)')
        legacy.execute("insert into sample values ('PRIVATE_HEALTH_SENTINEL')")
    key = Fernet.generate_key().decode()
    db = VaultConnection.open(path, key)
    assert db.execute('select value from sample').fetchone()[0] == 'PRIVATE_HEALTH_SENTINEL'
    db.execute("insert into sample values ('another')")
    db.commit()
    db.close()
    assert path.read_bytes().startswith(MAGIC)
    assert b'PRIVATE_HEALTH_SENTINEL' not in path.read_bytes()
    db = VaultConnection.open(path, key)
    assert db.execute('select count(*) from sample').fetchone()[0] == 2
    db.close()
    with pytest.raises(ValueError, match='abrir'):
        VaultConnection.open(path, Fernet.generate_key().decode())
    assert path.read_bytes().startswith(MAGIC)


def test_vault_rollback_and_failed_disk_write_do_not_acknowledge_changes(tmp_path, monkeypatch):
    from app.database.vault import VaultConnection
    path = tmp_path / 'private.db'
    key = Fernet.generate_key().decode()
    db = VaultConnection.open(path, key)
    db.execute('create table sample (value text)')
    db.commit()
    db.execute("insert into sample values ('pending')")
    db.rollback()
    assert db.execute('select count(*) from sample').fetchone()[0] == 0
    def disk_full(*args):
        raise OSError('Synthetic disk full')
    monkeypatch.setattr(db, '_persist', disk_full)
    db.execute("insert into sample values ('not acknowledged')")
    with pytest.raises(OSError):
        db.commit()
    assert db.execute('select count(*) from sample').fetchone()[0] == 0
    db.close()


def test_vault_engine_serializes_transactions(tmp_path):
    from app.database.vault import vault_engine
    from sqlalchemy import text
    path = tmp_path / 'private.db'
    engine = vault_engine('sqlite:///' + str(path), Fernet.generate_key().decode())
    with engine.begin() as db:
        db.execute(text('create table sample (value integer)'))
    def write(i):
        with engine.begin() as db:
            db.execute(text('insert into sample values (:v)'), {'v':i})
    with ThreadPoolExecutor(max_workers=4) as executor:
        list(executor.map(write, range(20)))
    with engine.connect() as db:
        assert db.scalar(text('select count(*) from sample')) == 20
    engine.dispose()


def test_second_process_cannot_overwrite_an_open_vault(tmp_path):
    from app.database.vault import VaultConnection
    path, key = tmp_path/'private.db', Fernet.generate_key().decode()
    first = VaultConnection.open(path, key)
    try:
        with pytest.raises(RuntimeError, match='abierta'):
            VaultConnection.open(path, key)
    finally:
        first.close()
    reopened = VaultConnection.open(path, key)
    reopened.close()


def test_migrate_wal_database_and_legacy_backup_without_losing_rows(tmp_path):
    from app.database.vault import VaultConnection, MAGIC
    path = tmp_path/'private.db'
    old = sqlite3.connect(path)
    old.execute('pragma journal_mode=WAL')
    old.execute('create table sample(value text)')
    old.execute("insert into sample values('committed WAL entry')")
    old.commit()
    backups = tmp_path/'migration-backups'
    backups.mkdir()
    backups.joinpath('legacy.db').write_bytes(path.read_bytes())
    old.close()
    key = Fernet.generate_key().decode()
    db = VaultConnection.open(path, key)
    assert db.execute('select value from sample').fetchone()[0] == 'committed WAL entry'
    assert backups.joinpath('legacy.db').read_bytes().startswith(MAGIC)
    db.close()


def test_wal_migration_snapshot_reopens_after_a_commit(tmp_path):
    from app.database.vault import VaultConnection
    path, key = tmp_path/'wal.db', Fernet.generate_key().decode()
    with closing(sqlite3.connect(path)) as db, db:
        db.execute('pragma journal_mode=wal')
        db.execute('create table sample(value text)')
        db.execute("insert into sample values('existing')")
    db = VaultConnection.open(path, key)
    db.execute("insert into sample values('new')")
    db.commit()
    db.close()
    reopened = VaultConnection.open(path, key)
    assert reopened.execute('select count(*) from sample').fetchone()[0] == 2
    reopened.close()


def test_old_migration_backup_keeps_committed_wal_rows_and_removes_plain_sidecars(tmp_path):
    import subprocess
    import sys
    from app.database.vault import VaultConnection, MAGIC
    folder = tmp_path/'migration-backups'
    folder.mkdir()
    history = folder/'old.db'
    program = """import sqlite3,os,sys
c=sqlite3.connect(sys.argv[1]);c.execute('pragma journal_mode=wal')
c.execute('create table sample(value text)');c.execute("insert into sample values('PRIVATE_WAL_HISTORY')")
c.commit();os._exit(0)
"""
    subprocess.run([sys.executable, '-c', program, str(history)], check=True)
    assert Path(str(history)+'-wal').exists()
    key = Fernet.generate_key().decode()
    primary = VaultConnection.open(tmp_path/'current.db', key)
    primary.close()
    assert history.read_bytes().startswith(MAGIC)
    assert not Path(str(history)+'-wal').exists() and not Path(str(history)+'-shm').exists()
    with closing(VaultConnection.open(history,key)) as snapshot:
        assert snapshot.execute('select value from sample').fetchone()[0] == 'PRIVATE_WAL_HISTORY'
