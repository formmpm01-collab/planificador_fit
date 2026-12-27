"""Lanza la aplicación web en este equipo con una SQLite local para datos ficticios."""
import json
import logging
import os
from pathlib import Path
import secrets
import threading
import time
import webbrowser

from alembic import command
from alembic.config import Config
from cryptography.fernet import Fernet
import uvicorn

from app.desktop import reserve_loopback_port

ROOT = Path(__file__).resolve().parent


class LocalConsole(logging.Filter):
    """Adapta solo la salida de Terminal, sin modificar los registros de otros destinos."""

    def filter(self, record):
        if record.name != 'fitlife' or record.levelno != logging.WARNING or record.exc_info:
            return True
        try:
            event = json.loads(record.getMessage())
        except json.JSONDecodeError:
            return True
        if not (isinstance(event, dict) and event.get('event') == 'http_request'
                and event.get('status') == 401 and 'exception_type' not in event):
            return True

        match event:
            case {'method': 'GET', 'route': '/api/reminders', 'slow': False}:
                # El cliente intenta renovar la sesión y repetir la lectura.
                return False
            case {'method': 'GET', 'route': '/api/reminders', 'slow': True}:
                message = 'La consulta de recordatorios ha tardado más de lo esperado.'
            case {'method': 'POST', 'route': '/api/auth/refresh', 'slow': False}:
                message = 'Inicia sesión en el navegador o crea tu cuenta.'
            case _:
                return True
        return logging.makeLogRecord({**vars(record), 'msg': message, 'args': ()})


def configure(folder: Path, url: str):
    """Mantiene el servidor local separado de .env y de las instalaciones autónomas."""
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    config, database = folder / 'local.json', folder / 'fitlife.db'
    if not config.exists():
        if database.exists():
            raise RuntimeError('Falta local.json. Recupera la configuración original de esta carpeta.')
        with config.open('x', encoding='utf-8') as stream:
            config.chmod(0o600)
            json.dump([secrets.token_urlsafe(48), Fernet.generate_key().decode()], stream)
    secret, key = json.loads(config.read_text(encoding='utf-8'))
    os.environ.update(APP_ENV='development', PUBLIC_URL=url, DATABASE_URL='sqlite:///' + database.as_posix(),
                      SECRET_KEY=secret, ENCRYPTION_KEY=key, COOKIE_SECURE='false', LOG_DIRECTORY='',
                      SMTP_HOST='', GROQ_API_KEY='', GROQ_FREE_PLAN_CONFIRMED='false')
    from app.core.config import get_settings
    get_settings.cache_clear()
    migrations = Config()
    migrations.set_main_option('script_location', str(ROOT / 'alembic').replace('%', '%%'))
    command.upgrade(migrations, 'head')


def run(folder: Path, launch_browser=True, profile_path=ROOT / 'scripts/alex-tfm.fitlife'):
    with reserve_loopback_port() as listener:
        port = listener.getsockname()[1]
        url = f'http://127.0.0.1:{port}'
        configure(folder.resolve(), url)
        from app.main import app
        from scripts.perfil_local import LocalProfile

        app.state.local_profile = LocalProfile(profile_path, folder)
        logger = logging.getLogger('fitlife')
        previous_level, previous_propagation = logger.level, logger.propagate
        logger.setLevel(logging.WARNING)
        console = logging.StreamHandler()
        console.addFilter(LocalConsole())
        logger.addHandler(console)
        logger.propagate = False

        config = uvicorn.Config(app, host='127.0.0.1', port=port, access_log=False, log_level='warning')
        server = uvicorn.Server(config)

        def announce():
            while not server.started:
                if server.should_exit:
                    return
                time.sleep(.05)
            print(f'FitLife: {url}', flush=True)
            print('Si no se abre el navegador, copia la dirección anterior en una pestaña.', flush=True)
            print('Deja esta ventana abierta. Pulsa Ctrl+C para cerrar FitLife.', flush=True)
            if launch_browser:
                try:
                    webbrowser.open_new_tab(url)
                except (webbrowser.Error, OSError):
                    print(f'Abre FitLife manualmente en {url}', flush=True)

        threading.Thread(target=announce, daemon=True).start()
        try:
            server.run(sockets=[listener])
        except KeyboardInterrupt:
            pass
        finally:
            logger.removeHandler(console)
            logger.setLevel(previous_level)
            logger.propagate = previous_propagation


if __name__ == '__main__':
    run(ROOT / '.cache' / 'fitlife-local')
