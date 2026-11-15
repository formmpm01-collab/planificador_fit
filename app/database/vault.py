"""Single-process local SQLite vault: decrypted pages only live in memory.

The queue pool has one connection, so transactions never overlap on the memory DB.
Every acknowledged commit atomically replaces an AES-GCM authenticated snapshot.
Server PostgreSQL is deliberately unaffected. Limit: 128 MiB of decrypted pages.
"""
import base64
from contextlib import closing
import os
from pathlib import Path
import sqlite3
import tempfile
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.pool import QueuePool

MAGIC = b'FITLIFE-VAULT-1\x00'
MAX_BYTES = 128 * 1024 * 1024


def rollback_image(image):
    # SQLite's documented workaround for deserialize() on snapshots originating in WAL.
    # https://www.sqlite.org/c3ref/deserialize.html
    if len(image) < 100 or not image.startswith(b'SQLite format 3\x00'):
        raise ValueError('La instantánea SQLite no es válida')
    return image[:18] + b'\x01\x01' + image[20:]


def _encrypt(data, key):
    nonce = os.urandom(12)
    return MAGIC + nonce + AESGCM(base64.urlsafe_b64decode(key)).encrypt(nonce, data, MAGIC)


def _decrypt(data, key):
    try:
        if not data.startswith(MAGIC) or len(data) > MAX_BYTES + 128:
            raise ValueError()
        nonce = data[len(MAGIC):len(MAGIC) + 12]
        return AESGCM(base64.urlsafe_b64decode(key)).decrypt(nonce, data[len(MAGIC) + 12:], MAGIC)
    except (InvalidTag, ValueError):
        raise ValueError('No se pudo abrir la base cifrada; conserva el archivo y verifica el almacén de claves') from None


def atomic_write(path, data):
    path = Path(path)
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix='.vault-', dir=path.parent)
    try:
        with os.fdopen(fd, 'wb') as output:
            output.write(data)
            output.flush()
            os.fsync(output.fileno())
        os.replace(temporary, path)
        path.chmod(0o600)
        if os.name != 'nt':
            folder = os.open(path.parent, os.O_RDONLY)
            try:
                os.fsync(folder)
            finally:
                os.close(folder)
    finally:
        Path(temporary).unlink(missing_ok=True)


class VaultLock:
    def __init__(self, path):
        self.file = open(str(path) + '.lock', 'a+b')
        Path(self.file.name).chmod(0o600)
        try:
            if os.name == 'nt':
                import msvcrt
                self.file.seek(0)
                self.file.write(b'0')
                self.file.flush()
                self.file.seek(0)
                msvcrt.locking(self.file.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(self.file.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            self.file.close()
            raise RuntimeError('La base privada ya está abierta en otro proceso') from None

    def close(self):
        if not self.file.closed:
            self.file.close()


class VaultConnection(sqlite3.Connection):
    @classmethod
    def open(cls, path, key):
        path = Path(path)
        if path.is_symlink():
            raise ValueError('La base privada no puede ser un enlace simbólico')
        lock = VaultLock(path)
        try:
            db = sqlite3.connect(':memory:', factory=cls, check_same_thread=False)
        except BaseException:
            lock.close()
            raise
        db._vault_lock = lock
        db._path, db._key = path, key
        try:
            db._load()
            db.execute('PRAGMA foreign_keys=ON')
            db.execute('PRAGMA temp_store=MEMORY')
            db.execute('PRAGMA secure_delete=ON')
            db.execute('PRAGMA journal_mode=MEMORY')
            return db
        except BaseException:
            db.close()
            raise

    def close(self):
        try:
            super().close()
        finally:
            if hasattr(self, '_vault_lock'):
                self._vault_lock.close()

    def _load(self):
        if self._path.exists():
            if self._path.stat().st_size > MAX_BYTES + 128:
                raise ValueError('La base supera el límite de 128 MiB del almacén local')
            blob = self._path.read_bytes()
            if blob.startswith(MAGIC):
                self.deserialize(rollback_image(_decrypt(blob, self._key)))
            elif blob.startswith(b'SQLite format 3\x00'):
                with closing(sqlite3.connect(self._path.as_uri() + '?mode=ro', uri=True)) as old:
                    old.backup(self)
                # A SQLite WAL image must become an ordinary in-memory rollback image.
                self.execute('PRAGMA journal_mode=MEMORY')
            else:
                raise ValueError('No se pudo abrir la base local; formato desconocido')
            if self.execute('PRAGMA quick_check').fetchone()[0] != 'ok':
                raise ValueError('No se pudo abrir la base local; integridad incorrecta')
        else:
            self.execute('PRAGMA user_version=0')
        self._durable = rollback_image(self.serialize())
        # Encrypt the migrated database before accepting any API operation.
        self._persist(self._durable)
        self._protect_legacy_backups()
        for suffix in ('-wal', '-shm', '-journal'):
            Path(str(self._path) + suffix).unlink(missing_ok=True)

    def _protect_legacy_backups(self):
        folder = self._path.parent / 'migration-backups'
        if not folder.exists():
            return
        for path in folder.glob('*.db'):
            if path.is_symlink() or path.stat().st_size > MAX_BYTES:
                raise ValueError('Revisa las copias de migración antes de abrir la base privada')
            blob = path.read_bytes()
            if blob.startswith(b'SQLite format 3\x00'):
                with closing(sqlite3.connect(path.as_uri() + '?mode=ro', uri=True)) as source:
                    with closing(sqlite3.connect(':memory:')) as snapshot:
                        source.backup(snapshot)
                        image = rollback_image(snapshot.serialize())
                if len(image) > MAX_BYTES:
                    raise ValueError('La copia histórica supera el límite del almacén local')
                atomic_write(path, _encrypt(image, self._key))
            for suffix in ('-wal', '-shm', '-journal'):
                Path(str(path) + suffix).unlink(missing_ok=True)

    def _persist(self, image):
        if len(image) > MAX_BYTES:
            raise ValueError('La base supera el límite de 128 MiB del almacén local')
        atomic_write(self._path, _encrypt(image, self._key))

    def commit(self):
        super().commit()
        image = rollback_image(self.serialize())
        try:
            self._persist(image)
        except BaseException:
            self.deserialize(self._durable)
            self.execute('PRAGMA foreign_keys=ON')
            raise
        self._durable = image


def vault_engine(url, key):
    path = Path(make_url(url).database).resolve()
    return create_engine(url, creator=lambda: VaultConnection.open(path, key),
                         poolclass=QueuePool, pool_size=1, max_overflow=0, pool_timeout=30,
                         pool_pre_ping=True)
