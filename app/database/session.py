from datetime import datetime
from app.database.types import UTCDateTime
from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from app.core.config import get_settings


class Base(DeclarativeBase):
    type_annotation_map = {datetime: UTCDateTime()}


url = get_settings().database_url
if get_settings().app_env == 'desktop':
    from app.database.vault import vault_engine
    engine = vault_engine(url, get_settings().encryption_key)
else:
    engine = create_engine(
        url, pool_pre_ping=True,
        connect_args={"check_same_thread": False, "timeout": 30} if url.startswith("sqlite") else {},
    )
if url.startswith("sqlite"):

    @event.listens_for(engine, "connect")
    def sqlite_setup(connection, _):
        connection.execute("PRAGMA foreign_keys=ON")
        if get_settings().app_env != "desktop":
            connection.execute("PRAGMA journal_mode=WAL")


SessionLocal = sessionmaker(engine, expire_on_commit=False)


def get_db():
    with SessionLocal() as db:
        yield db
