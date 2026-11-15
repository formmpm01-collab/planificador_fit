"""Android-only host adapter; all business rules come from the existing Python app."""
import os
import sys
import threading
import time
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

_lock = threading.Lock()
_server = None
_thread = None
_url = None


def _start(files_dir, bundle, credential_store=None):
    global _server, _thread, _url
    with _lock:
        if _thread and _thread.is_alive():
            return _url
        root = Path(files_dir).resolve() / 'runtime'
        root.mkdir(parents=True, exist_ok=True)
        with ZipFile(bundle) as archive:
            for item in archive.infolist():
                target = (root / item.filename).resolve()
                if not target.is_relative_to(root):
                    raise ValueError('Invalid application bundle')
                if item.is_dir():
                    target.mkdir(parents=True, exist_ok=True)
                else:
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(archive.read(item))
        sys.path.insert(0, str(root))
        from app.desktop import prepare_data, reserve_loopback_port
        data = prepare_data(Path(files_dir) / 'personal', credential_store=credential_store)
        listener = reserve_loopback_port()
        _url = f'http://127.0.0.1:{listener.getsockname()[1]}'
        # Configuration is process-local to this APK, never the desktop environment.
        os.environ.update(APP_ENV='desktop', DATABASE_URL=f'sqlite:///{data.database}',
                          SECRET_KEY=data.secret_key, ENCRYPTION_KEY=data.encryption_key,
                          PUBLIC_URL=_url, COOKIE_SECURE='false', LOG_DIRECTORY=str(data.directory / 'logs'))
        from app.core.config import get_settings
        get_settings.cache_clear()
        get_settings()
        from alembic import command
        from alembic.config import Config
        config = Config()
        config.set_main_option('script_location', str(root / 'alembic'))
        try:
            command.upgrade(config, 'head')
            from app.main import app
            import uvicorn
            _server = uvicorn.Server(uvicorn.Config(app, loop='asyncio', http='h11',
                                                     access_log=False, log_level='warning'))
            _thread = threading.Thread(target=_server.run, kwargs={'sockets':[listener]}, daemon=True)
            _thread.start()
            for _ in range(150):
                if not _thread.is_alive():
                    raise RuntimeError('Local Python server stopped')
                try:
                    with urlopen(_url + '/health/ready', timeout=.2) as response:  # nosec B310
                        if response.status == 200:
                            return _url
                except OSError:
                    time.sleep(.1)
            raise RuntimeError('Local Python server did not become ready')
        except Exception:
            if _server:
                _server.should_exit = True
            listener.close()
            raise


def start(files_dir, bundle, credential_store=None):
    try:
        return _start(files_dir, bundle, credential_store)
    except Exception as error:
        # Safe diagnostics: never include exception bodies, settings or local variables.
        import traceback
        frames = traceback.extract_tb(error.__traceback__)
        location = f"{Path(frames[-1].filename).name}:{frames[-1].lineno}" if frames else 'startup'
        missing = getattr(error, 'name', '') if isinstance(error, ImportError) else ''
        if isinstance(error, ImportError):
            import re
            diagnostics = re.findall(r'(?:library|symbol) ["\']([A-Za-z0-9_.+]+)["\']', str(error))
            missing += ' libraries/symbols=' + ','.join(diagnostics)
        raise RuntimeError(f"{type(error).__name__} {missing} at {location}") from None
