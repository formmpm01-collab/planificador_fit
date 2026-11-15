"""Erase managed history per account; preserve other accounts and retry I/O failures."""
from contextlib import closing
import json
import logging
from pathlib import Path
import sqlite3
from sqlalchemy import column, delete, or_, select, table as sql_table
from sqlalchemy.dialects.sqlite import dialect
from sqlalchemy.engine import make_url
from app.core.config import get_settings
from app.database.models import ErasureJob
from app.database.vault import MAGIC, MAX_BYTES, _decrypt, _encrypt, atomic_write, rollback_image


def _quote(name):
    return '"' + name.replace('"', '""') + '"'


def _subject_columns(db, table):
    columns = {r[1] for r in db.execute('PRAGMA table_info(' + _quote(table) + ')')}
    result = columns & {'owner_id', 'user_id', 'actor_id', 'subject_id'}
    result.update(r[3] for r in db.execute('PRAGMA foreign_key_list(' + _quote(table) + ')') if r[2] == 'users')
    if table == 'users' and 'id' in columns:
        result.add('id')
    return sorted(result)


def _clean_image(image, subject):
    with closing(sqlite3.connect(':memory:')) as db:
        db.deserialize(rollback_image(image))
        db.execute('PRAGMA foreign_keys=OFF')
        db.execute('PRAGMA temp_store=MEMORY')
        db.execute('PRAGMA secure_delete=ON')
        tables = [r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")]
        for table in tables:
            columns = _subject_columns(db, table)
            if columns:
                entity = sql_table(table, *[column(c) for c in columns])
                statement = delete(entity).where(or_(*(entity.c[c] == subject for c in columns)))
                compiled = statement.compile(dialect=dialect())
                db.execute(str(compiled), tuple(compiled.params[name] for name in compiled.positiontup))
        if db.execute('PRAGMA foreign_key_check').fetchone():
            raise ValueError('La copia histórica necesita revisión de sus relaciones antes de limpiarla')
        db.commit()
        db.execute('VACUUM')
        if db.execute('PRAGMA quick_check').fetchone()[0] != 'ok':
            raise ValueError('La copia histórica no supera integridad')
        return rollback_image(db.serialize())


def purge_histories(folder, key, subject):
    folder = Path(folder)
    if not folder.exists():
        return
    if folder.is_symlink():
        raise ValueError('La carpeta de históricos no puede ser un enlace')
    for path in sorted(folder.glob('*.db')):
        if path.is_symlink() or path.stat().st_size > MAX_BYTES + 128:
            raise ValueError('Archivo histórico fuera de límites')
        blob = path.read_bytes()
        image = _decrypt(blob, key) if blob.startswith(MAGIC) else blob
        clean = _clean_image(image, subject)
        atomic_write(path, _encrypt(clean, key))


def queue(db, subject):
    if get_settings().app_env == 'desktop':
        db.add(ErasureJob(subject_id=subject))


def complete_pending(db, folder, key):
    jobs = db.scalars(select(ErasureJob).limit(20)).all()
    if not jobs:
        return
    for job in jobs:
        try:
            purge_histories(folder, key, job.subject_id)
        except (OSError, ValueError, sqlite3.Error) as error:
            logging.getLogger('fitlife').error(json.dumps({'event':'erasure_cleanup_pending',
                                                          'exception_type':type(error).__name__}))
            continue
        db.delete(job)
    db.commit()


def drain_pending():
    settings = get_settings()
    if settings.app_env != 'desktop':
        return
    from app.database.session import SessionLocal
    folder = Path(make_url(settings.database_url).database).parent / 'migration-backups'
    with SessionLocal() as db:
        complete_pending(db, folder, settings.encryption_key)
