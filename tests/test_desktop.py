import json
import sqlite3
from contextlib import closing

import pytest
from cryptography.fernet import Fernet

from app.core.config import Settings
from app.desktop import desktop_data_dir, prepare_data


def test_desktop_uses_private_persistent_data(tmp_path):
    data = prepare_data(tmp_path / "FitLife")
    assert data.database == tmp_path / "FitLife" / "fitlife.db"
    assert len(data.secret_key) >= 32
    assert data.encryption_key
    assert prepare_data(tmp_path / "FitLife") == data
    assert (data.directory.stat().st_mode & 0o777) == 0o700
    assert ((data.directory / "settings.json").stat().st_mode & 0o777) == 0o600
    assert json.loads((data.directory / "settings.json").read_text())["secret_key"] == data.secret_key


def test_desktop_import_copies_sqlite_without_changing_source(tmp_path):
    source = tmp_path / "source.db"
    with closing(sqlite3.connect(source)) as db, db:
        db.execute("CREATE TABLE example (name TEXT)")
        db.execute("INSERT INTO example VALUES ('original')")
    data = prepare_data(tmp_path / "FitLife", import_db=source, secrets=("s" * 48, Fernet.generate_key().decode()))
    with closing(sqlite3.connect(data.database)) as db, db:
        assert db.execute("SELECT name FROM example").fetchone()[0] == "original"
        db.execute("UPDATE example SET name='desktop'")
    with closing(sqlite3.connect(source)) as db, db:
        assert db.execute("SELECT name FROM example").fetchone()[0] == "original"
    assert data.secret_key == "s" * 48
    with pytest.raises(ValueError, match="ya contiene"):
        prepare_data(tmp_path / "FitLife", import_db=source)


def test_desktop_settings_require_loopback_sqlite_and_real_secrets(tmp_path):
    base = dict(
        app_env="desktop", database_url=f"sqlite:///{tmp_path / 'fitlife.db'}",
        public_url="http://127.0.0.1:8765", secret_key="s" * 48,
        encryption_key=Fernet.generate_key().decode(),
    )
    assert Settings(**base).origin_is_allowed("http://127.0.0.1:8765")
    for change in (
        {"public_url": "http://0.0.0.0:8765"},
        {"database_url": "postgresql://server/database"},
        {"secret_key": "local-development-only-change-before-deployment"},
        {"encryption_key": ""},
    ):
        with pytest.raises(ValueError):
            Settings(**{**base, **change})


def test_default_data_directory_is_outside_installation():
    assert desktop_data_dir().is_absolute()
    assert desktop_data_dir().name == "FitLife"
