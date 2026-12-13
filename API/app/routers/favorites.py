from fastapi import APIRouter, Depends, HTTPException, Path, status
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database.connection import get_db
from app.models.favorite import Favorite
from app.models.product import Product
from app.schemas.favorite import FavoriteCreate, FavoriteResponse
from app.schemas.product import ProductStatus

router = APIRouter(prefix="/favorites", tags=["Favorites"])


def _commit(db: Session) -> None:
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="Product is already in favorites") from exc
    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail="Error saving favorite") from exc


def _get_favorite(db: Session, user_id: int, product_id: int) -> Favorite:
    row = db.query(Favorite).filter_by(user_id=user_id, product_id=product_id).first()
    if row is None:
        raise HTTPException(status_code=404, detail="Favorite not found")
    return row


@router.post("/", response_model=FavoriteResponse, status_code=status.HTTP_201_CREATED)
def add_favorite(favorite_data: FavoriteCreate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    product = db.get(Product, favorite_data.product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    if product.status != ProductStatus.ACTIVE.value:
        raise HTTPException(status_code=400, detail="Product is not available")
    if db.query(Favorite).filter_by(user_id=current_user["id"], product_id=product.id).first() is not None:
        raise HTTPException(status_code=409, detail="Product is already in favorites")
    row = Favorite(user_id=current_user["id"], product_id=product.id)
    db.add(row)
    _commit(db)
    db.refresh(row)
    return row


@router.get("/", response_model=list[FavoriteResponse])
def get_favorites(db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    return db.query(Favorite).filter_by(user_id=current_user["id"]).order_by(Favorite.created_at.desc(), Favorite.product_id).all()


@router.get("/{product_id}", response_model=FavoriteResponse)
def get_favorite(product_id: int = Path(gt=0), db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    return _get_favorite(db, current_user["id"], product_id)


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_favorite(product_id: int = Path(gt=0), db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    row = _get_favorite(db, current_user["id"], product_id)
    db.delete(row)
    _commit(db)