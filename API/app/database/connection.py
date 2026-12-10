"""Configuración y ciclo de vida de sesiones SQLAlchemy."""

import os
from contextvars import ContextVar, Token
from typing import Iterator

from dotenv import load_dotenv
from fastapi import HTTPException, status
from sqlalchemy import URL, create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker
from sqlalchemy.pool import StaticPool


load_dotenv()


class Base(DeclarativeBase):
    pass


engine = None
SessionLocal: sessionmaker[Session] | None = None
_current_session: ContextVar[Session | None] = ContextVar("holokai_db_session", default=None)


def configure_database(url: str | URL | None = None) -> None:
    """Inicializa el motor desde DATABASE_URL o las variables DB_* existentes."""
    global engine, SessionLocal

    if engine is not None:
        engine.dispose()

    database_url = url or os.getenv("DATABASE_URL")
    if not database_url:
        required = ("DB_USER", "DB_PASSWORD", "DB_HOST", "DB_PORT", "DB_NAME")
        values = {name: os.getenv(name) for name in required}
        if all(values.values()):
            database_url = URL.create(
                "mysql+pymysql",
                username=values["DB_USER"],
                password=values["DB_PASSWORD"],
                host=values["DB_HOST"],
                port=int(values["DB_PORT"]),
                database=values["DB_NAME"],
                query={"charset": "utf8mb4"},
            )

    if not database_url:
        engine = None
        SessionLocal = None
        return

    kwargs = {"pool_pre_ping": True}
    if str(database_url).startswith("sqlite"):
        kwargs["connect_args"] = {"check_same_thread": False}
        if str(database_url) in ("sqlite://", "sqlite:///:memory:"):
            kwargs["poolclass"] = StaticPool
    engine = create_engine(database_url, **kwargs)
    SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False, expire_on_commit=False)


def database_configured() -> bool:
    return SessionLocal is not None


def get_session_factory() -> sessionmaker[Session] | None:
    return SessionLocal


def current_session() -> Session:
    session = _current_session.get()
    if session is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="La sesión de base de datos no está disponible",
        )
    return session


def bind_session(session: Session) -> Token:
    return _current_session.set(session)


def reset_session(token: Token) -> None:
    _current_session.reset(token)


def get_db() -> Iterator[Session]:
    factory = get_session_factory()
    if factory is None:
        raise HTTPException(status_code=503, detail="Configura DATABASE_URL o las variables DB_*")
    db = factory()
    try:
        yield db
    finally:
        db.close()


configure_database()
