
from collections.abc import Generator
from functools import lru_cache
from typing import Any

from sqlalchemy import Engine, create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker
from sqlalchemy.pool import StaticPool

from goldai.config import get_settings


class Base(DeclarativeBase):
    pass

def build_engine() -> Engine:
    settings = get_settings()
    url = make_url(settings.database_url)
    is_test_sqlite = settings.app_env == "test" and url.drivername.startswith("sqlite")

    if url.drivername != "postgresql+psycopg" and not is_test_sqlite:
        raise RuntimeError(
            "GoldAI requires PostgreSQL via postgresql+psycopg outside tests; "
            f"received database driver '{url.drivername}'."
        )
    
    options: dict[str, Any] = {"pool_pre_ping": True}
    if not is_test_sqlite:
        options.update(pool_size=5, max_overflow=10, pool_recycle=1800)
    elif url.database in {None, ":memory:"}:
        options["connect_args"] = {"check_same_thread": False}
        options["poolclass"] = StaticPool

    return create_engine(url, **options)

@lru_cache
def get_engine() -> Engine:
    return build_engine()

@lru_cache
def get_session_factory() -> sessionmaker[Session]:
    return sessionmaker(bind=get_engine(), autoflush=False, autocommit=False)

def get_db() -> Generator[Session, None, None]:
    db = get_session_factory()()
    try:
        yield db
    finally:
        db.close()

