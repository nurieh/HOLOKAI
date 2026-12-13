"""Helpers for serializing one-time MySQL operations without schema changes."""

from contextlib import contextmanager
from typing import Iterator

from sqlalchemy import text

from app.database.connection import engine


@contextmanager
def mysql_named_lock(name: str, timeout_seconds: int = 30) -> Iterator[None]:
    """Hold a MySQL advisory lock for the lifetime of the context."""
    with engine.connect() as connection:
        acquired = connection.execute(
            text("SELECT GET_LOCK(:lock_name, :timeout)"),
            {"lock_name": name, "timeout": timeout_seconds},
        ).scalar_one_or_none()
        connection.commit()
        if acquired != 1:
            raise RuntimeError(f"No se pudo adquirir el bloqueo MySQL '{name}'.")
        try:
            yield
        finally:
            connection.execute(
                text("SELECT RELEASE_LOCK(:lock_name)"),
                {"lock_name": name},
            )
            connection.commit()
