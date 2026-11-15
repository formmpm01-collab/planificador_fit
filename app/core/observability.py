"""Private, bounded local telemetry. No payloads or exception messages."""
import asyncio
import json
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
import time


class PrivateRotatingHandler(RotatingFileHandler):
    def _open(self):
        stream = super()._open()
        Path(self.baseFilename).chmod(0o600)
        return stream


def configure_logging(directory, max_bytes=2 * 1024 * 1024, backups=3):
    folder = Path(directory)
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    folder.chmod(0o700)
    logger = logging.getLogger('fitlife')
    target = folder / 'requests.log'
    if not any(isinstance(h, PrivateRotatingHandler) and h.baseFilename == str(target.resolve())
               for h in logger.handlers):
        handler = PrivateRotatingHandler(target, maxBytes=max_bytes, backupCount=backups, encoding='utf-8')
        handler.setFormatter(logging.Formatter('%(message)s'))
        logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    return logger


class TransferTelemetry:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope['type'] != 'http':
            return await self.app(scope, receive, send)
        started = time.monotonic()
        state = {'outcome': 'incomplete', 'status': None, 'request_id': None}

        async def observe(message):
            if message['type'] == 'http.response.start':
                state['status'] = message['status']
                state['request_id'] = dict(message.get('headers', [])).get(b'x-request-id', b'').decode('ascii', errors='ignore')
            await send(message)
            if message['type'] == 'http.response.body' and not message.get('more_body', False):
                state['outcome'] = 'completed'
        try:
            await self.app(scope, receive, observe)
        except asyncio.CancelledError:
            state['outcome'] = 'cancelled'
            raise
        except Exception as error:
            state.update(outcome='failed', exception_type=type(error).__name__)
            raise
        finally:
            level = logging.INFO if state['outcome'] == 'completed' else logging.ERROR
            logging.getLogger('fitlife.transport').log(level, json.dumps({
                'event': 'http_transfer', **state, 'duration_ms': round((time.monotonic() - started) * 1000, 3)}))


class ServerPrivacyFilter(logging.Filter):
    """FitLife already records safe HTTP metadata; do not duplicate raw server input."""
    def filter(self, record):
        if record.name == 'uvicorn.access':
            return False
        if record.levelno >= logging.ERROR:
            kind = type(record.exc_info[1]).__name__ if record.exc_info else 'ServerError'
            record.msg = json.dumps({'event':'asgi_server_error', 'exception_type':kind})
            record.args = ()
            record.exc_info = None
            record.exc_text = None
        return True


def protect_server_logs():
    for name in ('uvicorn.access', 'uvicorn.error'):
        logger = logging.getLogger(name)
        if not any(isinstance(f, ServerPrivacyFilter) for f in logger.filters):
            logger.addFilter(ServerPrivacyFilter())
