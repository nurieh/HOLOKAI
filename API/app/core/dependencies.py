from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.security import decode_access_token
from app.database.connection import get_db
from app.models.user import User
from app.schemas.user import UserRole, UserStatus

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
):
    payload = decode_access_token(token)
    if payload is None:
        raise HTTPException(status_code=401, detail="Token inválido o caducado", headers={"WWW-Authenticate": "Bearer"})
    try:
        user_id = int(payload.get("sub"))
    except (TypeError, ValueError):
        raise HTTPException(status_code=401, detail="Token inválido", headers={"WWW-Authenticate": "Bearer"})

    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=401, detail="El usuario ya no existe", headers={"WWW-Authenticate": "Bearer"})
    if user.status != UserStatus.ACTIVE.value:
        raise HTTPException(status_code=403, detail="La cuenta no está activa")
    return {
        "id": user.id,
        "first_name": user.first_name,
        "last_name": user.last_name,
        "email": user.email,
        "password_hash": user.password_hash,
        "phone": user.phone,
        "avatar_url": user.avatar_url,
        "role": UserRole(user.role),
        "status": UserStatus(user.status),
        "created_at": user.created_at,
        "updated_at": user.updated_at,
    }


def get_current_admin(current_user: dict = Depends(get_current_user)):
    if current_user["role"] != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="No tienes permisos de administrador")
    return current_user