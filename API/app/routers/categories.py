from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_admin
from app.database.connection import get_db
from app.models.category import Category
from app.schemas.category import CategoryCreate, CategoryResponse, CategoryUpdate

router = APIRouter(prefix="/categories", tags=["Categories"])


def _commit(db: Session) -> None:
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="El nombre ya existe o hay productos asociados a la categoría",
        ) from exc
    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail="Error al guardar la categoría") from exc


def _active_category(db: Session, category_id: int) -> Category:
    row = db.get(Category, category_id)
    if row is None or not row.is_active:
        raise HTTPException(status_code=404, detail="Categoría no encontrada")
    return row


def _check_name(db: Session, name: str, exclude_id: int | None = None) -> None:
    query = db.query(Category).filter(Category.name == name)
    if exclude_id is not None:
        query = query.filter(Category.id != exclude_id)
    if query.first() is not None:
        raise HTTPException(status_code=409, detail="Ya existe una categoría con ese nombre")


@router.get("/", response_model=list[CategoryResponse])
def get_categories(db: Session = Depends(get_db)):
    return db.query(Category).filter(Category.is_active.is_(True)).order_by(Category.id).all()


@router.get("/{category_id}", response_model=CategoryResponse)
def get_category(category_id: int, db: Session = Depends(get_db)):
    return _active_category(db, category_id)


@router.post("/", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
def create_category(
    category: CategoryCreate,
    db: Session = Depends(get_db),
    current_admin: dict = Depends(get_current_admin),
):
    _check_name(db, category.name)
    if category.parent_id is not None and db.get(Category, category.parent_id) is None:
        raise HTTPException(status_code=400, detail="La categoría padre no existe")
    row = Category(**category.model_dump(), is_active=True)
    db.add(row)
    _commit(db)
    db.refresh(row)
    return row


@router.put("/{category_id}", response_model=CategoryResponse)
def update_category(
    category_id: int,
    category: CategoryUpdate,
    db: Session = Depends(get_db),
    current_admin: dict = Depends(get_current_admin),
):
    row = _active_category(db, category_id)
    changes = category.model_dump(exclude_unset=True)
    if "name" in changes and changes["name"] is not None:
        _check_name(db, changes["name"], exclude_id=category_id)
    if "parent_id" in changes and changes["parent_id"] is not None:
        if changes["parent_id"] == category_id or db.get(Category, changes["parent_id"]) is None:
            raise HTTPException(status_code=400, detail="La categoría padre indicada no es válida")
    for field, value in changes.items():
        setattr(row, field, value)
    _commit(db)
    db.refresh(row)
    return row


@router.delete("/{category_id}")
def delete_category(
    category_id: int,
    db: Session = Depends(get_db),
    current_admin: dict = Depends(get_current_admin),
):
    row = _active_category(db, category_id)
    row.is_active = False
    _commit(db)
    return {"message": "Categoría desactivada correctamente"}