"""Comprueba la conexión configurada y que existen las 17 tablas importadas."""

from sqlalchemy import inspect, text
from sqlalchemy.exc import SQLAlchemyError

from app.database.connection import engine

EXPECTED_TABLE_COUNT = 17


def main() -> int:
    try:
        with engine.connect() as connection:
            database = connection.execute(text("SELECT DATABASE()")).scalar_one()
            tables = sorted(inspect(connection).get_table_names())
    except SQLAlchemyError as exc:
        print(f"Error al conectar con MySQL: {exc.__class__.__name__}: {exc}")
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
