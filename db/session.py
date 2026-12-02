import os

from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import NullPool

from config import settings

_engine: Engine | None = None
_SessionLocal: sessionmaker[Session] | None = None


def _sqlite_url(url: str) -> bool:
    return url.startswith("sqlite")


def get_engine() -> Engine:
    global _engine
    if _engine is None:
        url = settings.database_url
        kwargs: dict = {"future": True}
        if _sqlite_url(url):
            kwargs["connect_args"] = {"check_same_thread": False}
        # Neon pooler + Vercel: no persistent SQLAlchemy pool.
        if os.environ.get("VERCEL") or _sqlite_url(url) or "neon.tech" in url:
            kwargs["poolclass"] = NullPool
        _engine = create_engine(url, **kwargs)

        if _sqlite_url(url):

            @event.listens_for(_engine, "connect")
            def _enable_foreign_keys(dbapi_connection, _connection_record):  # type: ignore[no-untyped-def]
                cursor = dbapi_connection.cursor()
                cursor.execute("PRAGMA foreign_keys=ON")
                cursor.close()

    return _engine


def get_session_factory() -> sessionmaker[Session]:
    global _SessionLocal
    if _SessionLocal is None:
        _SessionLocal = sessionmaker(bind=get_engine(), autoflush=False, autocommit=False, future=True)
    return _SessionLocal


def session_scope() -> Session:
    return get_session_factory()()


def reset_engine() -> None:
    global _engine, _SessionLocal
    if _engine is not None:
        _engine.dispose()
    _engine = None
    _SessionLocal = None
