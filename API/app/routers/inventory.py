from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select

from app.core.dependencies import get_current_admin
from app.database.connection import current_session
from app.models.entities import Product, StockMovement
from app.schemas.product import ProductStatus
from app.schemas.stock_movement import (
    StockMovementCreate,
    StockMovementResponse,
    StockMovementType,
)


router = APIRouter(tags=["Inventory"])


@router.get(
    "/products/{product_id}/stock-movements",
    response_model=list[StockMovementResponse],
)
def get_stock_movements(
    product_id: int,
    current_admin: dict = Depends(get_current_admin),
):
    session = current_session()
    if session.get(Product, product_id) is None:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    return session.scalars(select(StockMovement).where(
        StockMovement.product_id == product_id
    ).order_by(StockMovement.created_at.desc(), StockMovement.id.desc())).all()


@router.post(
    "/stock-movements",
    response_model=StockMovementResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_stock_movement(
    movement_data: StockMovementCreate,
    current_admin: dict = Depends(get_current_admin),
):
    session = current_session()
    product = session.scalar(select(Product).where(
        Product.id == movement_data.product_id
    ).with_for_update())
    if product is None:
        raise HTTPException(status_code=404, detail="Producto no encontrado")

    previous_stock = product.stock
    if movement_data.movement_type in (StockMovementType.ENTRY, StockMovementType.RETURN):
        new_stock = previous_stock + movement_data.quantity
    elif movement_data.movement_type == StockMovementType.SALE:
        new_stock = previous_stock - movement_data.quantity
    else:
        new_stock = movement_data.new_stock

    if new_stock < 0:
        raise HTTPException(status_code=409, detail="El movimiento dejaría el stock en negativo")
    quantity = abs(new_stock - previous_stock)
    if quantity == 0:
        raise HTTPException(status_code=400, detail="El movimiento no cambia el stock")

    product.stock = new_stock
    if new_stock == 0:
        product.status = ProductStatus.OUT_OF_STOCK
    elif product.status == ProductStatus.OUT_OF_STOCK:
        product.status = ProductStatus.ACTIVE

    movement = StockMovement(
        product_id=product.id,
        user_id=current_admin["id"],
        movement_type=movement_data.movement_type,
        quantity=quantity,
        previous_stock=previous_stock,
        new_stock=new_stock,
        reason=movement_data.reason,
    )
    session.add(movement)
    session.flush()
    return movement
