"""Fail-closed checks for explicitly selected test database settings."""

from collections.abc import Mapping


TEST_APP_ENV = "test"
TEST_DATABASE_NAME = "holokai_test"
TEST_DATABASE_USER = "holokai_test_api"


def validate_database_settings(settings: Mapping[str, str | None]) -> None:
    """Reject unsafe settings whenever a process declares itself as testing."""
    if (settings.get("APP_ENV") or "").strip().lower() != TEST_APP_ENV:
        return

    if settings.get("DB_NAME") != TEST_DATABASE_NAME:
        raise RuntimeError(
            "SEGURIDAD: APP_ENV=test requiere DB_NAME=holokai_test; "
            "no se ha creado ninguna conexión."
        )
    if settings.get("DB_USER") != TEST_DATABASE_USER:
        raise RuntimeError(
            "SEGURIDAD: APP_ENV=test requiere el usuario dedicado "
            "holokai_test_api; no se ha creado ninguna conexión."
        )
