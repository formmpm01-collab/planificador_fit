import logging
import asyncio
from contextlib import asynccontextmanager, suppress
from pathlib import Path
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from app.api import auth, resources, imports, personal, guided, account, weather, assistant
from app.database.session import engine
from app.domain.errors import DomainError
from app.core.observability import TransferTelemetry, configure_logging, protect_server_logs
from app.core.config import get_settings
from app.core.http_policy import request_policy, _attempts  # noqa: F401 - test/reset compatibility


@asynccontextmanager
async def maintenance(application):
    async def retry_erasure():
        from app.services.erasure import drain_pending
        while True:
            try:
                await asyncio.to_thread(drain_pending)
            except Exception as error:
                # Fixed metadata only: keep the process alive and retry, without secrets.
                logging.getLogger('fitlife').error('{"event":"maintenance_failed","type":"' + type(error).__name__ + '"}')
            await asyncio.sleep(60)
    task = asyncio.create_task(retry_erasure()) if get_settings().app_env == 'desktop' else None
    try:
        yield
    finally:
        if task:
            task.cancel()
            with suppress(asyncio.CancelledError):
                await task

ROOT = Path(__file__).parent
app = FastAPI(
    lifespan=maintenance,
    docs_url=None,
    redoc_url=None,
    title="FitLife API",
    version="1.2.0",
    description="Salud, entrenamiento y agenda. Backend Python.",
)
log = logging.getLogger("fitlife")
logging.basicConfig(level=logging.INFO, format="%(message)s")
protect_server_logs()
app.middleware("http")(request_policy)
app.add_middleware(TransferTelemetry)
if get_settings().log_directory:
    configure_logging(get_settings().log_directory)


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



for router in (assistant.router, weather.router, account.router, guided.router, auth.router, imports.router, imports.diet_router, imports.workout_router, personal.router, resources.router):
    app.include_router(router)
app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")


@app.get("/manifest.webmanifest", include_in_schema=False)
def manifest():
    return FileResponse(
        ROOT / "static" / "manifest.webmanifest",
        media_type="application/manifest+json",
        headers={"Cache-Control": "no-store"},
    )


@app.get("/service-worker.js", include_in_schema=False)
def service_worker():
    return FileResponse(
        ROOT / "static" / "service-worker.js",
        media_type="application/javascript",
        headers={"Cache-Control": "no-store", "Service-Worker-Allowed": "/"},
    )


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
