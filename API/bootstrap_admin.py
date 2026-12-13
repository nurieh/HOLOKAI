"""Create the first active HOLOKAI administrator interactively.

Run from API with: .\\.venv\\Scripts\\python.exe .\\bootstrap_admin.py
The password is entered through getpass, hashed with the same helper as signup,
and is never written to a file or printed.
"""

import getpass
import re
import sys

from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

LOCK_NAME = "holokai:test-first-admin-bootstrap"
EMAIL_PATTERN = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
MIN_PASSWORD_LENGTH = 12


def create_first_admin(db: Session, email: str, password: str) -> int:
    """Create an ADMIN inside the caller's transaction; caller must hold LOCK_NAME."""
    from app.core.security import get_password_hash
    from app.models.user import User

    if db.query(User.id).filter(User.role == "ADMIN").first() is not None:
        raise ValueError("Bootstrap cancelado: ya existe una cuenta ADMIN.")
    if db.query(User.id).filter(User.email == email).first() is not None:
        raise ValueError("Ese email ya está registrado. No se modificó ninguna cuenta.")
    admin = User(
        first_name="Administrador",
        email=email,
        password_hash=get_password_hash(password),
        role="ADMIN",
        status="ACTIVE",
    )
    db.add(admin)
    db.flush()
    return admin.id


def main() -> int:
    try:
        from mysql_test_config import assert_selected_test_database, load_test_environment

        load_test_environment()
        from app.database.connection import SessionLocal, engine
        from app.models.user import User
        from mysql_guard import mysql_named_lock

        with engine.connect() as connection:
            assert_selected_test_database(connection)
    except (SQLAlchemyError, RuntimeError, OSError) as exc:
        print(f"Bootstrap detenido: {exc}", file=sys.stderr)
        return 6

    print("Bootstrap de administrador de holokai_test")
    print("Solo está permitido si todavía no existe ningún ADMIN.")
    email = input("Email del administrador: ").strip().lower()
    if len(email) > 190 or not EMAIL_PATTERN.fullmatch(email):
        print("Email no válido.", file=sys.stderr)
        return 2

    password = getpass.getpass("Contraseña (mínimo 12 caracteres): ")
    confirmation = getpass.getpass("Repite la contraseña: ")
    if len(password) < MIN_PASSWORD_LENGTH or len(password) > 128:
        print("La contraseña debe tener entre 12 y 128 caracteres.", file=sys.stderr)
        return 2
    if password != confirmation:
        print("Las contraseñas no coinciden.", file=sys.stderr)
        return 2

    try:
        with mysql_named_lock(LOCK_NAME):
            with SessionLocal.begin() as db:
                admin_id = create_first_admin(db, email, password)
        print(f"Administrador creado correctamente (id={admin_id}, email={email}).")
        print("La contraseña no se ha mostrado ni guardado. Ya puedes iniciar sesión en el panel conectado a holokai_test.")
        return 0
    except IntegrityError:
        print("No se pudo crear el administrador por una restricción de MySQL; no se modificaron credenciales existentes.", file=sys.stderr)
        return 5
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 3
    except (SQLAlchemyError, RuntimeError, OSError) as exc:
        print(f"No se pudo completar el bootstrap: {exc}", file=sys.stderr)
        return 6


if __name__ == "__main__":
    raise SystemExit(main())
