"""Atomic fixed-window limiter shared by workers on a single host, with bounded storage."""
import hashlib
import hmac
import sqlite3
import tempfile
import time
from contextlib import closing
from pathlib import Path
from app.core.config import get_settings


class RateLimitStore:
    def __init__(self, path=None, capacity=10000):
        self.path, self.capacity = path, capacity

    def _path(self):
        if self.path:
            return Path(self.path)
        settings = get_settings()
        identity = hashlib.sha256((settings.secret_key + settings.database_url).encode()).hexdigest()
        folder = Path(tempfile.gettempdir()) / ('fitlife-limits-' + identity[:32])
        folder.mkdir(mode=0o700, exist_ok=True)
        folder.chmod(0o700)
        return folder / 'requests.db'

    def _connect(self):
        path = self._path()
        connection = sqlite3.connect(path, timeout=5, isolation_level=None)
        path.chmod(0o600)
        connection.execute('CREATE TABLE IF NOT EXISTS attempts (key TEXT PRIMARY KEY, count INTEGER NOT NULL, expires REAL NOT NULL)')
        return connection

    def allow(self, key, now=None):
        instant = time.time() if now is None else now
        key = hmac.new(get_settings().secret_key.encode(), key.encode(), hashlib.sha256).hexdigest()
        try:
            with closing(self._connect()) as db:
                db.execute('BEGIN IMMEDIATE')
                db.execute('DELETE FROM attempts WHERE expires <= ?', (instant,))
                row = db.execute('SELECT count FROM attempts WHERE key=?', (key,)).fetchone()
                if row and row[0] >= 20:
                    db.rollback()
                    return False
                if not row and db.execute('SELECT count(*) FROM attempts').fetchone()[0] >= self.capacity:
                    db.rollback()
                    return False
                db.execute('INSERT INTO attempts VALUES (?,1,?) ON CONFLICT(key) DO UPDATE SET count=count+1',
                           (key, instant + 60))
                db.commit()
                return True
        except (sqlite3.Error, OSError):
            return False  # Never silently disable brute-force protection on storage failure.

    def clear(self):
        with closing(self._connect()) as db:
            db.execute('DELETE FROM attempts')
