"""Comprobación de solo lectura de la conexión y el esquema MySQL existente."""
from sqlalchemy import ForeignKeyConstraint, UniqueConstraint, inspect, text

from app.database.connection import engine
from app.models import entities  # noqa: F401 - registra todas las tablas ORM
from app.database.connection import Base


def main() -> None:
    if engine is None:
        raise SystemExit("Configura DATABASE_URL o DB_* en API/.env antes de verificar MySQL.")
    inspector = inspect(engine)
    with engine.connect() as connection:
        version, database = connection.execute(text("SELECT VERSION(), DATABASE()")).one()
        tables = set(inspector.get_table_names())
        expected = set(Base.metadata.tables)
        missing_tables = expected - tables
        if missing_tables:
            raise SystemExit(f"Faltan tablas del esquema HOLOKAI: {', '.join(sorted(missing_tables))}")
        schema_errors = []
        for table in sorted(expected):
            actual = {column["name"] for column in inspector.get_columns(table)}
            expected_columns = {column.name for column in Base.metadata.tables[table].columns}
            if actual != expected_columns:
                schema_errors.append(f"{table}: diferencias de columnas (faltan {sorted(expected_columns-actual)}, sobran {sorted(actual-expected_columns)})")

            model_table = Base.metadata.tables[table]
            expected_pk = tuple(column.name for column in model_table.primary_key.columns)
            actual_pk = tuple(inspector.get_pk_constraint(table).get("constrained_columns") or ())
            if set(actual_pk) != set(expected_pk):
                schema_errors.append(f"{table}: PK actual {actual_pk}, esperada {expected_pk}")

            expected_fks = {
                (tuple(element.parent.name for element in constraint.elements),
                 constraint.elements[0].column.table.name,
                 tuple(element.column.name for element in constraint.elements))
                for constraint in model_table.constraints if isinstance(constraint, ForeignKeyConstraint)
            }
            actual_fks = {
                (tuple(fk["constrained_columns"] or ()), fk["referred_table"], tuple(fk["referred_columns"] or ()))
                for fk in inspector.get_foreign_keys(table)
            }
            if actual_fks != expected_fks:
                schema_errors.append(f"{table}: las claves foráneas difieren del modelo ORM")

            expected_unique = {
                tuple(column.name for column in constraint.columns)
                for constraint in model_table.constraints if isinstance(constraint, UniqueConstraint)
            }
            actual_unique = {
                tuple(constraint["column_names"] or ())
                for constraint in inspector.get_unique_constraints(table)
            }
            if actual_unique != expected_unique:
                schema_errors.append(f"{table}: las restricciones UNIQUE difieren del modelo ORM")
        if schema_errors:
            raise SystemExit("Esquema MySQL incompatible:\n- " + "\n- ".join(schema_errors))
        print(f"MySQL conectado: servidor {version}; base {database}.")
        print(f"Esquema verificado: {len(expected)} tablas y sus columnas requeridas.")


if __name__ == "__main__":
    main()
