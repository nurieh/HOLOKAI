from fastapi import APIRouter, Depends, HTTPException, Path, Query, status
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_admin, get_current_user
from app.core.security import get_password_hash, verify_password
from app.database.connection import get_db
from app.models.user import User
from app.schemas.user import (
    UserCreate, UserPasswordChange, UserProfileUpdate, UserResponse,
    UserRole, UserStatus, UserUpdate,
)

router = APIRouter(prefix="/users", tags=["Users"])


def _commit(db: Session) -> None:
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="Ya existe un usuario con ese email o los datos no son válidos") from exc
    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail="Error al guardar el usuario") from exc


def get_existing_user(db: Session, user_id: int) -> User:
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    return user


def check_email(db: Session, email: str, exclude_id: int | None = None) -> None:
    query = db.query(User).filter(User.email == email)
    if exclude_id is not None:
        query = query.filter(User.id != exclude_id)
    if query.first() is not None:
        raise HTTPException(status_code=409, detail="Ya existe un usuario con ese email")


def _apply_changes(db: Session, user: User, changes: dict) -> User:
    if not changes:
        raise HTTPException(status_code=400, detail="No se han enviado campos para actualizar")
    for field, value in changes.items():
        if value is None and field not in ("last_name", "phone", "avatar_url"):
            raise HTTPException(status_code=400, detail=f"El campo '{field}' no puede ser null")
    if changes.get("email") is not None:
        email = changes["email"].strip().lower()
        check_email(db, email, exclude_id=user.id)
        changes["email"] = email
    if "password" in changes:
        changes["password_hash"] = get_password_hash(changes.pop("password"))
    for field, value in changes.items():
        if hasattr(value, "value"):
            value = value.value
        setattr(user, field, value)
    _commit(db)
    db.refresh(user)
    return user


@router.get("/", response_model=list[UserResponse])
def get_users(
    search: str | None = Query(default=None),
    role: UserRole | None = Query(default=None),
    user_status: UserStatus | None = Query(default=None, alias="status"),
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_admin: dict = Depends(get_current_admin),
):
    query = db.query(User)
    if search:
        pattern = f"%{search}%"
        query = query.filter(or_(User.first_name.ilike(pattern), User.last_name.ilike(pattern), User.email.ilike(pattern)))
    if role is not None:
        query = query.filter(User.role == role.value)
    if user_status is not None:
        query = query.filter(User.status == user_status.value)
    return query.order_by(User.id).offset((page - 1) * limit).limit(limit).all()


@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(user_data: UserCreate, db: Session = Depends(get_db)):
    email = user_data.email.strip().lower()
    check_email(db, email)
    user = User(
        first_name=user_data.first_name,
        last_name=user_data.last_name,
        email=email,
        password_hash=get_password_hash(user_data.password),
        phone=user_data.phone,
        avatar_url=user_data.avatar_url,
        role=UserRole.CUSTOMER.value,
        status=UserStatus.ACTIVE.value,
    )
    db.add(user)
    _commit(db)
    db.refresh(user)
    return user


@router.get("/me", response_model=UserResponse)
def get_my_profile(current_user: dict = Depends(get_current_user)):
    return current_user


@router.put("/me", response_model=UserResponse)
def update_my_profile(
    profile_data: UserProfileUpdate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    user = get_existing_user(db, current_user["id"])
    return _apply_changes(db, user, profile_data.model_dump(exclude_unset=True))


@router.put("/me/change-password")
def change_my_password(
    password_data: UserPasswordChange,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    user = get_existing_user(db, current_user["id"])
    if not verify_password(password_data.current_password, user.password_hash):
        raise HTTPException(status_code=400, detail="La contraseña actual es incorrecta")
    if password_data.current_password == password_data.new_password:
        raise HTTPException(status_code=400, detail="La nueva contraseña debe ser diferente")
    user.password_hash = get_password_hash(password_data.new_password)
    _commit(db)
    return {"message": "Contraseña actualizada correctamente"}


@router.get("/{user_id}", response_model=UserResponse)
def get_user(
    user_id: int = Path(gt=0),
    db: Session = Depends(get_db),
    current_admin: dict = Depends(get_current_admin),
):
    return get_existing_user(db, user_id)


@router.put("/{user_id}", response_model=UserResponse)
def update_user(
    user_data: UserUpdate,
    user_id: int = Path(gt=0),
    db: Session = Depends(get_db),
    current_admin: dict = Depends(get_current_admin),
):
    user = get_existing_user(db, user_id)
    return _apply_changes(db, user, user_data.model_dump(exclude_unset=True))


@router.delete("/{user_id}")
def delete_user(
    user_id: int = Path(gt=0),
    db: Session = Depends(get_db),
    current_admin: dict = Depends(get_current_admin),
):
    user = get_existing_user(db, user_id)
    if user.status == UserStatus.INACTIVE.value:
        raise HTTPException(status_code=400, detail="El usuario ya está desactivado")
    user.status = UserStatus.INACTIVE.value
    _commit(db)
    return {"message": "Usuario desactivado correctamente", "user_id": user_id}