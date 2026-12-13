from fastapi import APIRouter, Depends, HTTPException, Path, status
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_admin
from app.database.connection import get_db
from app.models.product import Product
from app.models.stock_movement import StockMovement
from app.schemas.stock_movement import StockMovementCreate, StockMovementResponse, StockMovementType

router = APIRouter(tags=["Stock Movements"])


def _commit(db: Session) -> None:
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="El movimiento de stock infringe una restricción de datos") from exc
    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail="Error al guardar el movimiento de stock") from exc


@router.get("/admin/products/{product_id}/stock-movements", response_model=list[StockMovementResponse])
def get_product_stock_movements(
    product_id: int = Path(gt=0),
    db: Session = Depends(get_db),
    current_admin: dict = Depends(get_current_admin),
):
    if db.get(Product, product_id) is None:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    return db.query(StockMovement).filter_by(product_id=product_id).order_by(StockMovement.created_at.desc(), StockMovement.id.desc()).all()


@router.post("/admin/stock-movements", response_model=StockMovementResponse, status_code=status.HTTP_201_CREATED)
def create_stock_movement(
    movement_data: StockMovementCreate,
    db: Session = Depends(get_db),
    current_admin: dict = Depends(get_current_admin),
):
    product = db.query(Product).filter(Product.id == movement_data.product_id).with_for_update().first()
    if product is None:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    previous_stock = product.stock
    quantity = movement_data.quantity
    kind = movement_data.movement_type

    if kind in (StockMovementType.ENTRY, StockMovementType.RETURN, StockMovementType.ADJUSTMENT):
        # ADJUSTMENT quantity is a positive change; use SALE for reductions.
        new_stock = previous_stock + quantity
    else:
        if quantity > previous_stock:
            raise HTTPException(status_code=400, detail="El stock disponible no alcanza para este movimiento")
        new_stock = previous_stock - quantity

    product.stock = new_stock
    row = StockMovement(
        product_id=product.id,
        user_id=current_admin["id"],
        movement_type=kind.value,
        quantity=quantity,
        previous_stock=previous_stock,
        new_stock=new_stock,
        reason=movement_data.reason,
    )
    db.add(row)
    _commit(db)
    db.refresh(row)
    return row