from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import update
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database.connection import get_db
from app.models.address import Address
from app.schemas.address import AddressCreate, AddressResponse, AddressUpdate
from app.schemas.user import UserRole

router = APIRouter(prefix="/addresses", tags=["Addresses"])


def _commit(db: Session) -> None:
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="No se pudo guardar la dirección: revisa las direcciones predeterminadas") from exc
    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail="Error al guardar la dirección") from exc


def get_existing_address(db: Session, address_id: int) -> Address:
    address = db.get(Address, address_id)
    if address is None:
        raise HTTPException(status_code=404, detail="Dirección no encontrada")
    return address


def check_address_owner(address: Address, user: dict) -> Address:
    if user["role"] != UserRole.ADMIN and address.user_id != user["id"]:
        raise HTTPException(status_code=403, detail="No tienes permiso para gestionar esta dirección")
    return address


def set_default_address(db: Session, user_id: int, address_id: int) -> None:
    # Release the generated unique key before marking the new default.
    db.execute(
        update(Address)
        .where(Address.user_id == user_id, Address.is_default.is_(True), Address.id != address_id)
        .values(is_default=False)
    )
    db.execute(
        update(Address)
        .where(Address.user_id == user_id, Address.id == address_id)
        .values(is_default=True)
    )


@router.get("/", response_model=list[AddressResponse])
def get_addresses(
    is_default: bool | None = Query(default=None),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    query = db.query(Address)
    if current_user["role"] != UserRole.ADMIN:
        query = query.filter(Address.user_id == current_user["id"])
    if is_default is not None:
        query = query.filter(Address.is_default.is_(is_default))
    return query.order_by(Address.id).offset(skip).limit(limit).all()


@router.get("/{address_id}", response_model=AddressResponse)
def get_address(
    address_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return check_address_owner(get_existing_address(db, address_id), current_user)


@router.post("/", response_model=AddressResponse, status_code=status.HTTP_201_CREATED)
def create_address(
    address_data: AddressCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    values = address_data.model_dump(exclude={"is_default"})
    row = Address(user_id=current_user["id"], is_default=False, **values)
    db.add(row)
    db.flush()
    if address_data.is_default:
        set_default_address(db, current_user["id"], row.id)
    _commit(db)
    db.refresh(row)
    return row


@router.put("/{address_id}", response_model=AddressResponse)
def update_address(
    address_id: int,
    address_data: AddressUpdate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    row = check_address_owner(get_existing_address(db, address_id), current_user)
    changes = address_data.model_dump(exclude_unset=True)
    for field, value in changes.items():
        if value is None and field != "is_default":
            raise HTTPException(status_code=400, detail=f"El campo '{field}' no puede ser null")
    make_default = changes.pop("is_default", None)
    for field, value in changes.items():
        setattr(row, field, value)
    if make_default is True:
        set_default_address(db, row.user_id, row.id)
    elif make_default is False:
        row.is_default = False
    _commit(db)
    db.refresh(row)
    return row


@router.delete("/{address_id}")
def delete_address(
    address_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    row = check_address_owner(get_existing_address(db, address_id), current_user)
    db.delete(row)
    _commit(db)
    return {"message": "Dirección eliminada correctamente", "address_id": address_id}