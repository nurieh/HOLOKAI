"""Crea interactivamente el primer administrador; nunca guarda credenciales de ejemplo."""
import getpass

from pwdlib import PasswordHash
from sqlalchemy import select

from app.database.connection import SessionLocal
from app.models.entities import User
from app.schemas.user import UserRole, UserStatus


def main() -> None:
    if SessionLocal is None:
        raise SystemExit("Configura DATABASE_URL o DB_* en API/.env antes de crear el administrador.")
    email = input("Correo del administrador: ").strip().lower()
    password = getpass.getpass("Contraseña (mínimo 12 caracteres): ")
    if len(password) < 12:
        raise SystemExit("La contraseña debe tener al menos 12 caracteres.")
    with SessionLocal.begin() as session:
        if session.scalar(select(User).where(User.email == email)):
            raise SystemExit("Ya existe una cuenta con ese correo.")
        session.add(User(
            first_name=input("Nombre: ").strip(),
            last_name=input("Apellidos: ").strip() or None,
            email=email,
            password_hash=PasswordHash.recommended().hash(password),
            role=UserRole.ADMIN,
            status=UserStatus.ACTIVE,
        ))
    print("Cuenta administradora creada.")


if __name__ == "__main__":
    main()
