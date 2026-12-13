import logging

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, or_
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_admin
from app.database.connection import get_db
from app.models.category import Category
from app.models.product import Product
from app.schemas.product import ProductCreate, ProductResponse, ProductStatus, ProductUpdate

router = APIRouter(prefix="/products", tags=["Products"])
logger = logging.getLogger(__name__)


def _integrity_error_detail(exc: IntegrityError) -> tuple[str, int | None]:
    original = exc.orig
    args = getattr(original, "args", ())
    db_code = args[0] if args and isinstance(args[0], int) else None
    message = str(original).lower()
    if db_code == 1062 or "unique constraint failed: products.sku" in message or "uk_products_sku" in message:
        return "Ya existe un producto con ese SKU (la comparación de MySQL no distingue mayúsculas).", db_code
    if db_code == 1452 or "fk_products_category_id" in message or "products.category_id" in message:
        return "La categoría indicada no existe o no es válida.", db_code
    return "Los datos del producto infringen una restricción de la base de datos.", db_code


def _commit(db: Session) -> None:
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        detail, db_code = _integrity_error_detail(exc)
        logger.warning("Product write rejected by database integrity constraint (db_code=%s)", db_code)
        raise HTTPException(status_code=409, detail=detail) from exc
    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail="Error al guardar el producto") from exc


def get_existing_product(db: Session, product_id: int) -> Product:
    product = db.get(Product, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    return product


def _check_category(db: Session, category_id: int) -> None:
    category = db.get(Category, category_id)
    if category is None or not category.is_active:
        raise HTTPException(status_code=400, detail="La categoría indicada no existe o está inactiva")


def _check_sku(db: Session, sku: str, exclude_id: int | None = None) -> None:
    normalized_sku = sku.strip().upper()
    query = db.query(Product).filter(func.upper(func.trim(Product.sku)) == normalized_sku)
    if exclude_id is not None:
        query = query.filter(Product.id != exclude_id)
    if query.first() is not None:
        raise HTTPException(
            status_code=409,
            detail="Ese SKU ya está registrado. MySQL compara SKU sin distinguir mayúsculas/minúsculas; usa otra secuencia.",
        )


@router.get("/", response_model=list[ProductResponse])
def get_products(
    category_id: int | None = None,
    product_status: ProductStatus | None = Query(default=None, alias="status"),
    search: str | None = None,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    query = db.query(Product).filter(Product.status != ProductStatus.INACTIVE.value)
    if category_id is not None:
        query = query.filter(Product.category_id == category_id)
    if product_status is not None:
        query = query.filter(Product.status == product_status.value)
    if search:
        pattern = f"%{search}%"
        query = query.filter(or_(Product.name.ilike(pattern), Product.description.ilike(pattern)))
    return query.order_by(Product.id).offset((page - 1) * limit).limit(limit).all()


@router.get("/featured", response_model=list[ProductResponse])
def get_featured_products(db: Session = Depends(get_db)):
    return db.query(Product).filter(
        Product.is_featured.is_(True), Product.status == ProductStatus.ACTIVE.value
    ).order_by(Product.id).all()


@router.get("/new", response_model=list[ProductResponse])
def get_new_products(db: Session = Depends(get_db)):
    return db.query(Product).filter(
        Product.is_new.is_(True), Product.status == ProductStatus.ACTIVE.value
    ).order_by(Product.id).all()


@router.get("/{product_id}", response_model=ProductResponse)
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = get_existing_product(db, product_id)
    if product.status == ProductStatus.INACTIVE.value:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    return product


@router.post("/", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
def create_product(
    product: ProductCreate,
    db: Session = Depends(get_db),
    current_admin: dict = Depends(get_current_admin),
):
    _check_category(db, product.category_id)
    _check_sku(db, product.sku)
    row = Product(**product.model_dump())
    db.add(row)
    _commit(db)
    db.refresh(row)
    return row


@router.put("/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: int,
    product: ProductUpdate,
    db: Session = Depends(get_db),
    current_admin: dict = Depends(get_current_admin),
):
    row = get_existing_product(db, product_id)
    changes = product.model_dump(exclude_unset=True)
    required_fields = {"category_id", "name", "sku", "price", "stock", "status", "is_featured", "is_new"}
    for field in required_fields & changes.keys():
        if changes[field] is None:
            raise HTTPException(status_code=422, detail=f"El campo {field} no puede ser nulo")
    if "category_id" in changes:
        _check_category(db, changes["category_id"])
    if "sku" in changes:
        _check_sku(db, changes["sku"], exclude_id=product_id)
    for field, value in changes.items():
        setattr(row, field, value.value if isinstance(value, ProductStatus) else value)
    _commit(db)
    db.refresh(row)
    return row


@router.delete("/{product_id}")
def delete_product(
    product_id: int,
    db: Session = Depends(get_db),
    current_admin: dict = Depends(get_current_admin),
):
    row = get_existing_product(db, product_id)
    if row.status == ProductStatus.INACTIVE.value:
        raise HTTPException(status_code=404, detail="El producto ya está desactivado")
    row.status = ProductStatus.INACTIVE.value
    _commit(db)
    return {"message": "Producto desactivado correctamente", "product_id": product_id}
