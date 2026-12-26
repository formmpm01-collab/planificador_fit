"""Local-only desktop launcher. The database and keys live outside the install bundle."""

import argparse
import json
import os
import socket
import sqlite3
import sys
import threading
import time
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path
from urllib.request import urlopen

from cryptography.fernet import Fernet


@dataclass(frozen=True)
class DesktopData:
    directory: Path
    database: Path
    secret_key: str
    encryption_key: str


def desktop_data_dir() -> Path:
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "FitLife"
    if sys.platform == "win32":
        return Path(os.environ.get("APPDATA", str(Path.home() / "AppData" / "Roaming"))) / "FitLife"
    return Path(os.environ.get("XDG_DATA_HOME", str(Path.home() / ".local" / "share"))) / "FitLife"


def prepare_data(directory: Path, import_db: Path | None = None, secrets: tuple[str, str] | None = None,
                 credential_store=None) -> DesktopData:
    directory = directory.expanduser().resolve()
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    directory.chmod(0o700)
    database = directory / "fitlife.db"
    if import_db is not None and database.exists():
        raise ValueError("La carpeta de escritorio ya contiene una base de datos; no se sobrescribirá")

    settings_path = directory / "settings.json"
    from app.core.secret_store import protected_settings
    from app.database.vault import atomic_write
    identity = None
    if settings_path.exists():
        previous = json.loads(settings_path.read_text())
        identity = previous.get('identity')
        legacy = previous if 'secret_key' in previous else None
    else:
        from secrets import token_urlsafe
        legacy = {'secret_key': secrets[0] if secrets else token_urlsafe(48),
                  'encryption_key': secrets[1] if secrets else Fernet.generate_key().decode()}
    values, identity = protected_settings(directory, legacy, credential_store, identity)
    if secrets is not None and (values['secret_key'], values['encryption_key']) != secrets:
        raise ValueError('La configuración existente utiliza otras claves')
    Fernet(values['encryption_key'].encode())
    atomic_write(settings_path, json.dumps({'storage': 'os-protected', 'identity': identity}).encode())

    if import_db is not None:
        source = import_db.expanduser().resolve(strict=True)
        if not source.is_file():
            raise ValueError("La base de datos de origen no existe")
        try:
            with closing(sqlite3.connect(source.as_uri() + "?mode=ro", uri=True)) as src:
                with closing(sqlite3.connect(database)) as dst:
                    src.backup(dst)
            database.chmod(0o600)
        except Exception:
            database.unlink(missing_ok=True)
            raise
    return DesktopData(directory, database, values["secret_key"], values["encryption_key"])


def reserve_loopback_port() -> socket.socket:
    listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    listener.bind(("127.0.0.1", 0))
    listener.listen(128)
    return listener


def open_window(webview, port: int, directory: Path):
    # The system save panel handles files explicitly downloaded from FitLife's local window.
    webview.settings["ALLOW_DOWNLOADS"] = True
    window = webview.create_window("FitLife", f"http://127.0.0.1:{port}/", width=1280, height=800, min_size=(800, 600))
    webview.start(private_mode=False, storage_path=str(directory / "webview"))
    return window


def start(import_db: Path | None = None, data_dir: Path | None = None):
    from alembic import command
    from alembic.config import Config
    import uvicorn

    directory = data_dir or desktop_data_dir()
    legacy_secrets = None
    if import_db is not None:
        from app.core.config import Settings

        existing = Settings()
        legacy_secrets = (existing.secret_key, existing.encryption_key)
    data = prepare_data(directory, import_db, legacy_secrets)
    listener = reserve_loopback_port()
    port = listener.getsockname()[1]
    os.environ.update(
        APP_ENV="desktop",
        DATABASE_URL=f"sqlite:///{data.database}",
        SECRET_KEY=data.secret_key,
        ENCRYPTION_KEY=data.encryption_key,
        PUBLIC_URL=f"http://127.0.0.1:{port}",
        COOKIE_SECURE="false",
        LOG_DIRECTORY=str(data.directory / "logs"),
    )
    from app.core.config import get_settings

    get_settings.cache_clear()
    get_settings()  # Validate the desktop configuration before starting the database.
    root = Path(__file__).resolve().parents[1]
    alembic = Config()
    alembic.set_main_option("script_location", str(root / "alembic"))
    command.upgrade(alembic, "head")
    from app.main import app

    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, access_log=False))
    worker = threading.Thread(target=server.run, kwargs={"sockets": [listener]}, name="fitlife-api")
    worker.start()
    try:
        for _ in range(100):
            if not worker.is_alive():
                raise RuntimeError("El servidor local no pudo iniciarse")
            try:
                # The URL uses the loopback port reserved by this process, never user input.
                with urlopen(f"http://127.0.0.1:{port}/health/ready", timeout=0.2) as response:  # nosec B310
                    if response.status == 200:
                        break
            except OSError:
                time.sleep(0.1)
        else:
            raise RuntimeError("El servidor local no respondió")
        try:
            import webview
        except ImportError:
            raise RuntimeError("Instala pywebview para abrir la ventana de escritorio") from None
        return open_window(webview, port, data.directory)
    finally:
        server.should_exit = True
        worker.join(timeout=10)
        listener.close()


def main():
    parser = argparse.ArgumentParser(description="Abrir FitLife como aplicación de escritorio local")
    parser.add_argument("--import-db", type=Path, help="Copiar una base SQLite existente la primera vez")
    parser.add_argument("--data-dir", type=Path, help="Carpeta local alternativa para pruebas")
    args = parser.parse_args()
    start(args.import_db, args.data_dir)


if __name__ == "__main__":
    main()
