from fastapi import APIRouter, Depends, HTTPException, Path, status
from sqlalchemy import update
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_admin
from app.database.connection import get_db
from app.models.product import Product
from app.models.product_image import ProductImage
from app.schemas.product_image import ProductImageCreate, ProductImageResponse, ProductImageUpdate

router = APIRouter(prefix="/products/{product_id}/images", tags=["Product Images"])


def _commit(db: Session) -> None:
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="La imagen principal ya existe o hay una restricción de datos") from exc
    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail="Error al guardar la imagen") from exc


def _check_product(db: Session, product_id: int) -> None:
    if db.get(Product, product_id) is None:
        raise HTTPException(status_code=404, detail="El producto no existe")


def _get_product_image(db: Session, product_id: int, image_id: int) -> ProductImage:
    row = db.query(ProductImage).filter_by(id=image_id, product_id=product_id).first()
    if row is None:
        raise HTTPException(status_code=404, detail="La imagen no existe para este producto")
    return row


def _unset_other_main(db: Session, product_id: int, exclude_id: int | None = None) -> None:
    query = db.query(ProductImage).filter(ProductImage.product_id == product_id, ProductImage.is_main.is_(True))
    if exclude_id is not None:
        query = query.filter(ProductImage.id != exclude_id)
    query.update({ProductImage.is_main: False}, synchronize_session="fetch")


@router.get("/", response_model=list[ProductImageResponse])
def get_product_images(product_id: int = Path(gt=0), db: Session = Depends(get_db)):
    _check_product(db, product_id)
    return db.query(ProductImage).filter_by(product_id=product_id).order_by(ProductImage.position, ProductImage.id).all()


@router.get("/{image_id}", response_model=ProductImageResponse)
def get_product_image_by_id(product_id: int = Path(gt=0), image_id: int = Path(gt=0), db: Session = Depends(get_db)):
    _check_product(db, product_id)
    return _get_product_image(db, product_id, image_id)


@router.post("/", response_model=ProductImageResponse, status_code=status.HTTP_201_CREATED)
def create_product_image(image_data: ProductImageCreate, product_id: int = Path(gt=0), db: Session = Depends(get_db), current_admin: dict = Depends(get_current_admin)):
    _check_product(db, product_id)
    if image_data.is_main:
        _unset_other_main(db, product_id)
    row = ProductImage(product_id=product_id, **image_data.model_dump())
    db.add(row)
    _commit(db)
    db.refresh(row)
    return row


@router.put("/{image_id}", response_model=ProductImageResponse)
def update_product_image(image_data: ProductImageUpdate, product_id: int = Path(gt=0), image_id: int = Path(gt=0), db: Session = Depends(get_db), current_admin: dict = Depends(get_current_admin)):
    row = _get_product_image(db, product_id, image_id)
    changes = image_data.model_dump(exclude_unset=True)
    if not changes:
        raise HTTPException(status_code=400, detail="No se han enviado campos para actualizar")
    for key in ("image_url", "position", "is_main"):
        if key in changes and changes[key] is None:
            raise HTTPException(status_code=400, detail=f"El campo '{key}' no puede ser null")
    if changes.get("is_main") is True:
        _unset_other_main(db, product_id, exclude_id=image_id)
    for key, value in changes.items():
        setattr(row, key, value)
    _commit(db)
    db.refresh(row)
    return row


@router.delete("/{image_id}")
def delete_product_image(product_id: int = Path(gt=0), image_id: int = Path(gt=0), db: Session = Depends(get_db), current_admin: dict = Depends(get_current_admin)):
    row = _get_product_image(db, product_id, image_id)
    db.delete(row)
    _commit(db)
    return {"message": "Imagen eliminada correctamente", "product_id": product_id, "image_id": image_id}
