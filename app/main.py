import json
import logging
import time
from collections import defaultdict, deque
from pathlib import Path
from uuid import uuid4
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from app.api import auth, resources, collaboration, imports, google, ai, admin
from app.core.config import get_settings
from app.database.session import engine
from app.domain.errors import DomainError
from app.integrations.google import GoogleError

ROOT = Path(__file__).parent
app = FastAPI(
    docs_url=None,
    redoc_url=None,
    title="FitLife API",
    version="1.0.0",
    description="Salud, entrenamiento y agenda. Backend Python.",
)
log = logging.getLogger("fitlife")
logging.basicConfig(level=logging.INFO, format="%(message)s")
# Per-worker coarse abuse protection, supplemented by transactional per-user AI quotas.
_attempts = defaultdict(deque)


@app.middleware("http")
async def request_policy(request: Request, call_next):
    request_id = str(uuid4())
    start = time.monotonic()
    if request.method in ("POST", "PUT", "PATCH", "DELETE") and request.url.path.startswith("/api"):
        origin = request.headers.get("origin")
        if not get_settings().origin_is_allowed(origin):
            return JSONResponse({"error": {"code": "csrf", "message": "Origen no permitido"}}, 403)
        length = request.headers.get("content-length", "")
        if length.isdigit() and int(length) > 3 * 1024 * 1024:
            return JSONResponse({"error": {"code": "too_large", "message": "La petición supera 3 MB"}}, 413)
    if request.url.path in ("/api/auth/login", "/api/auth/token", "/api/auth/register"):
        key = request.client.host if request.client else "unknown"
        recent = _attempts[key]
        cutoff = time.monotonic() - 60
        while recent and recent[0] < cutoff:
            recent.popleft()
        if len(recent) >= 20:
            return JSONResponse(
                {"error": {"code": "rate_limit", "message": "Espera un minuto antes de reintentar"}}, 429
            )
        recent.append(time.monotonic())
    response = await call_next(request)
    response.headers.update(
        {
            "X-Request-ID": request_id,
            "X-Content-Type-Options": "nosniff",
            "Referrer-Policy": "same-origin",
            "X-Frame-Options": "DENY",
            "Content-Security-Policy": "default-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self'; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'",
        }
    )
    if request.url.path.startswith("/api") or request.url.path == "/" or request.url.path.startswith("/static/js/"):
        response.headers["Cache-Control"] = "no-store"
    if get_settings().cookie_secure:
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    # Do not log query strings, OAuth codes, payloads, health data or tokens.
    log.info(
        json.dumps(
            {
                "request_id": request_id,
                "method": request.method,
                "route": getattr(request.scope.get("route"), "path", "/static"),
                "status": response.status_code,
                "duration_ms": round((time.monotonic() - start) * 1000),
            }
        )
    )
    return response


@app.exception_handler(DomainError)
async def domain_error(request, exc):
    return JSONResponse(
        {"error": {"code": exc.code, "message": exc.message, "details": exc.details}}, exc.status
    )


@app.exception_handler(RequestValidationError)
async def validation_error(request, exc):
    details = [{"field": ".".join(map(str, e["loc"])), "message": e["msg"]} for e in exc.errors()]
    return JSONResponse(
        {"error": {"code": "validation", "message": "Revisa los campos indicados", "details": details}}, 422
    )


@app.exception_handler(IntegrityError)
async def integrity_error(request, exc):
    return JSONResponse(
        {"error": {"code": "conflict", "message": "El registro está duplicado o tiene referencias activas"}},
        409,
    )


@app.exception_handler(GoogleError)
async def google_error(request, exc):
    return JSONResponse(
        {
            "error": {
                "code": "google_error",
                "message": f"Google Calendar no está disponible (HTTP {exc.status})",
            }
        },
        502,
    )


@app.get("/health/live", include_in_schema=False)
def live():
    return {"status": "ok"}


@app.get("/health/ready", include_in_schema=False)
def ready():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT version_num FROM alembic_version")).scalar_one()
    except Exception:
        return JSONResponse({"status": "not_ready"}, 503)
    return {"status": "ready"}


for router in (auth.router, collaboration.router, imports.router, imports.diet_router, google.router, ai.router, admin.router, resources.router):
    app.include_router(router)
app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")


@app.get("/", include_in_schema=False)
def index():
    return FileResponse(ROOT / "templates" / "index.html")


@app.get("/docs", include_in_schema=False)
def docs():
    return FileResponse(ROOT / "templates" / "docs.html")


@app.exception_handler(HTTPException)
async def http_error(request, exc):
    return JSONResponse(
        {"error": {"code": "http_error", "message": str(exc.detail)}}, exc.status_code, headers=exc.headers
    )
