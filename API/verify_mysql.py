"""Comprueba solo el esquema holokai_test y sus 17 tablas, sin escribir."""

from sqlalchemy import inspect
from sqlalchemy.exc import SQLAlchemyError

EXPECTED_TABLE_COUNT = 17


def main() -> int:
    try:
        from mysql_test_config import assert_selected_test_database, load_test_environment

        load_test_environment()
        from app.database.connection import engine

        with engine.connect() as connection:
            assert_selected_test_database(connection)
            database = "holokai_test"
            tables = sorted(inspect(connection).get_table_names())
    except (RuntimeError, OSError) as exc:
        print(f"Verificación detenida: {exc}")
        return 2
    except SQLAlchemyError as exc:
        print(f"Error al conectar con holokai_test: {exc.__class__.__name__}: {exc}")
        return 1

    print(f"Conexión MySQL correcta. Base de datos: {database}")
    print(f"Tablas encontradas ({len(tables)}):")
    for table in tables:
        print(f"- {table}")

    if len(tables) != EXPECTED_TABLE_COUNT:
        print(
            f"ERROR: se esperaban {EXPECTED_TABLE_COUNT} tablas y "
            f"se encontraron {len(tables)}. No se modificó la base de datos."
        )
        return 1

    print("Verificación correcta: están presentes las 17 tablas.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
