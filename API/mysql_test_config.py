"""Load and validate the isolated MySQL test environment before DB imports."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import dotenv_values


API_DIR = Path(__file__).resolve().parent
TEST_ENV = API_DIR / ".env.mysql-test"
REQUIRED_KEYS = ("SECRET_KEY", "APP_ENV", "DB_USER", "DB_PASSWORD", "DB_HOST", "DB_PORT", "DB_NAME")


def load_test_environment() -> None:
    """Load only the dedicated test file and reject unsafe configuration."""
    if not TEST_ENV.is_file():
        raise RuntimeError(
            "No existe API/.env.mysql-test. Prepara la base aislada siguiendo "
            "API/tests/mysql/README.md. No se ha conectado a MySQL."
        )

    values = dotenv_values(TEST_ENV)
    missing = [key for key in REQUIRED_KEYS if not values.get(key)]
    if missing:
        raise RuntimeError(
            "Faltan campos en API/.env.mysql-test: " + ", ".join(missing)
        )

    if values.get("APP_ENV") != "test":
        raise RuntimeError(
            "SEGURIDAD: API/.env.mysql-test debe declarar APP_ENV=test. "
            "No se ha creado ninguna conexión."
        )
    if values.get("DB_NAME") != "holokai_test":
        raise RuntimeError(
            "SEGURIDAD: DB_NAME debe ser exactamente holokai_test. "
            "No se ha creado ninguna conexión."
        )
    if values.get("DB_USER") != "holokai_test_api":
        raise RuntimeError(
            "SEGURIDAD: se requiere el usuario dedicado holokai_test_api. "
            "No se ha creado ninguna conexión."
        )

    for key, value in values.items():
        if value is not None:
            os.environ[key] = value


def assert_selected_test_database(connection) -> None:
    """Confirm the server selected holokai_test before a write workflow."""
    from sqlalchemy import text

    selected = connection.execute(text("SELECT DATABASE()")).scalar_one_or_none()
    if selected != "holokai_test":
        raise RuntimeError(
            "SEGURIDAD: el servidor seleccionó una base distinta de "
            "holokai_test; se canceló la operación."
        )
