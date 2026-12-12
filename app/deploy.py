"""Single-instance cloud entrypoint: migrate before accepting HTTP traffic."""
import json
import os
from pathlib import Path
import sys

from alembic import command
from alembic.config import Config

from app.core.config import get_settings


def migrate():
    root = Path(__file__).resolve().parents[1]
    config = Config(str(root / 'alembic.ini'))
    config.set_main_option('script_location', str(root / 'alembic'))
    command.upgrade(config, 'head')


def main():
    try:
        settings = get_settings()
        if settings.app_env != 'production':
            raise ValueError('Production environment required')
        port = int(os.environ.get('PORT', '8000'))
        if not 1 <= port <= 65535:
            raise ValueError('Invalid port')
        migrate()
    except Exception as error:
        # Do not log exception bodies, connection strings, SQL or secrets.
        print(json.dumps({'event': 'cloud_startup', 'outcome': 'failed',
                          'exception_type': type(error).__name__}), file=sys.stderr)
        raise SystemExit(1) from None
    bind_host = '0.0.0.0'  # nosec B104 - production-only container listener; desktop remains loopback
    os.execv(sys.executable, [sys.executable, '-m', 'uvicorn', 'app.main:app',  # nosec B606 - fixed executable and arguments; validated port
                             '--host', bind_host, '--port', str(port),
                             '--workers', '1', '--no-access-log'])


if __name__ == '__main__':
    main()
