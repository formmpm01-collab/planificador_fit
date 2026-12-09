"""Uniform response protection and low-cardinality, payload-free request telemetry."""
import json
import logging
import time
from app.core.rate_limit import RateLimitStore
from uuid import uuid4

from fastapi.responses import JSONResponse

from app.core.config import get_settings

log = logging.getLogger('fitlife')
_attempts = RateLimitStore()
AUTH_PATHS = frozenset(('/api/weather/locate', '/api/assistant/key', '/api/auth/login', '/api/auth/token', '/api/auth/register',
                        '/api/auth/password-reset/request', '/api/auth/password-reset/confirm',
                        '/api/auth/recovery-code/confirm', '/api/auth/recovery-code', '/api/auth/password/change'))
SLOW_REQUEST_MS = 1000


def _rejection(request):
    if request.method in ('POST', 'PUT', 'PATCH', 'DELETE') and request.url.path.startswith('/api'):
        if not get_settings().origin_is_allowed(request.headers.get('origin')):
            return JSONResponse({'error': {'code': 'csrf', 'message': 'Origen no permitido'}}, 403)
        length = request.headers.get('content-length', '')
        if length.isdigit() and int(length) > 3 * 1024 * 1024:
            return JSONResponse({'error': {'code': 'too_large', 'message': 'La petición supera 3 MB'}}, 413)
    if request.url.path in AUTH_PATHS or (request.url.path == '/api/profile' and request.method == 'DELETE'):
        if not _attempts.allow(request.client.host if request.client else 'unknown'):
            return JSONResponse({'error': {'code': 'rate_limit', 'message': 'Espera un minuto antes de reintentar'}},
                                429, headers={'Retry-After': '60'})
    return None


async def _bounded_body(request):
    if request.method not in ('POST', 'PUT', 'PATCH', 'DELETE') or not request.url.path.startswith('/api'):
        return None
    chunks, size = [], 0
    async for chunk in request.stream():
        size += len(chunk)
        if size > 3 * 1024 * 1024:
            return JSONResponse({'error': {'code': 'too_large', 'message': 'La petición supera 3 MB'}}, 413)
        chunks.append(chunk)
    request._body = b''.join(chunks)
    return None


def _protect(response, request, request_id):
    response.headers.update({
        'X-Request-ID': request_id,
        'X-Content-Type-Options': 'nosniff',
        'Referrer-Policy': 'same-origin',
        'X-Frame-Options': 'DENY',
        'Content-Security-Policy': "default-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self'; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'",
    })
    path = request.url.path
    if path.startswith('/api') or path == '/' or path.startswith('/static/js/'):
        response.headers['Cache-Control'] = 'no-store'
    if path.startswith('/static/css/'):
        response.headers['Cache-Control'] = 'no-cache'
    if get_settings().cookie_secure:
        response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'


def _record(request, response, request_id, started, exception_type):
    duration = round((time.monotonic() - started) * 1000, 3)
    status = response.status_code
    route = getattr(request.scope.get('route'), 'path', None)
    # Unknown paths, IDs, query strings and client addresses are never labels.
    route = route or (request.url.path if request.url.path in AUTH_PATHS else '/unmatched')
    level = logging.ERROR if status >= 500 else logging.WARNING if status >= 400 or duration >= SLOW_REQUEST_MS else logging.INFO
    event = {'event': 'http_request', 'request_id': request_id, 'method': request.method,
             'route': route, 'status': status, 'duration_ms': duration,
             'slow': duration >= SLOW_REQUEST_MS}
    if exception_type:
        event['exception_type'] = exception_type
    log.log(level, json.dumps(event))


async def request_policy(request, call_next):
    request_id, started, exception_type = str(uuid4()), time.monotonic(), None
    try:
        response = _rejection(request)
        if response is None:
            response = await _bounded_body(request)
        if response is None:
            response = await call_next(request)
    except Exception as error:
        # Do not send exception bodies, traceback locals, SQL or tokens to the UI/logs.
        exception_type = type(error).__name__
        response = JSONResponse({'error': {'code': 'internal_error',
                                           'message': 'No se pudo completar la operación'}}, 500)
    _protect(response, request, request_id)
    _record(request, response, request_id, started, exception_type)
    return response
