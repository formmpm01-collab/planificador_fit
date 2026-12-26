import json
import sqlite3
import os
from contextlib import closing

import pytest
from cryptography.fernet import Fernet

from app.core.config import Settings
from app.desktop import desktop_data_dir, prepare_data


@pytest.fixture(autouse=True)
def isolated_keychain(monkeypatch):
    from tests.components.test_secret_store import MemoryStore
    store = MemoryStore()
    monkeypatch.setattr("app.core.secret_store.default_store", lambda directory: store)


def test_desktop_uses_private_persistent_data(tmp_path):
    data = prepare_data(tmp_path / "FitLife")
    assert data.database == tmp_path / "FitLife" / "fitlife.db"
    assert len(data.secret_key) >= 32
    assert data.encryption_key
    assert prepare_data(tmp_path / "FitLife") == data
    # POSIX mode bits do not describe Windows ACLs. Windows inherits the profile ACL.
    if os.name != "nt":
        assert (data.directory.stat().st_mode & 0o777) == 0o700
        assert ((data.directory / "settings.json").stat().st_mode & 0o777) == 0o600
    assert "secret_key" not in json.loads((data.directory / "settings.json").read_text())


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


def test_native_window_allows_user_initiated_file_downloads(tmp_path):
    from unittest.mock import Mock
    from app.desktop import open_window
    webview = Mock(settings={'ALLOW_DOWNLOADS': False})
    open_window(webview, 45216, tmp_path)
    assert webview.settings['ALLOW_DOWNLOADS'] is True
    assert webview.create_window.call_args.args[1] == 'http://127.0.0.1:45216/'
    webview.start.assert_called_once_with(private_mode=False, storage_path=str(tmp_path / 'webview'))
