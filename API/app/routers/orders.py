from collections import defaultdict
from datetime import datetime
from decimal import Decimal
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Path, Query, status
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session, selectinload

from app.core.dependencies import get_current_admin, get_current_user
from app.database.connection import get_db
from app.models.coupon import Coupon
from app.models.coupon_redemption import CouponRedemption
from app.models.order import Order, OrderItem
from app.models.product import Product
from app.models.stock_movement import StockMovement
from app.schemas.order import OrderCreate, OrderResponse, OrderStatus, OrderUpdate
from app.schemas.product import ProductStatus
from app.schemas.user import UserRole
from app.routers.coupons import normalize_code, register_coupon_redemption, validate_coupon_rules

router = APIRouter(prefix="/orders", tags=["Orders"])


def _handle_commit_error(db: Session, exc: Exception):
    db.rollback()
    if isinstance(exc, IntegrityError):
        raise HTTPException(status_code=409, detail="El pedido infringe una restricción de datos") from exc
    raise HTTPException(status_code=500, detail="Error al guardar el pedido") from exc


def get_existing_order(db: Session, order_id: int) -> Order:
    order = db.query(Order).options(selectinload(Order.items)).filter(Order.id == order_id).first()
    if order is None:
        raise HTTPException(status_code=404, detail="Pedido no encontrado")
    return order


def check_order_owner(order: Order, user: dict) -> None:
    if user["role"] != UserRole.ADMIN and order.user_id != user["id"]:
        raise HTTPException(status_code=403, detail="No tienes permiso para consultar este pedido")


def generate_order_number() -> str:
    return f"HK-{datetime.now():%Y%m%d}-{uuid4().hex[:8].upper()}"


@router.get("/", response_model=list[OrderResponse])
def get_orders(
    current_user: dict = Depends(get_current_user),
    order_status: OrderStatus | None = Query(default=None, alias="status"),
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    query = db.query(Order).options(selectinload(Order.items))
    if current_user["role"] != UserRole.ADMIN:
        query = query.filter(Order.user_id == current_user["id"])
    if order_status is not None:
        query = query.filter(Order.status == order_status.value)
    return query.order_by(Order.created_at.desc(), Order.id.desc()).offset((page - 1) * limit).limit(limit).all()


@router.get("/{order_id}", response_model=OrderResponse)
def get_order(
    order_id: int = Path(gt=0),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    order = get_existing_order(db, order_id)
    check_order_owner(order, current_user)
    return order


def _create_order(order_data: OrderCreate, current_user: dict, db: Session, *, commit: bool = True) -> Order:
    quantities = defaultdict(int)
    for item in order_data.items:
        quantities[item.product_id] += item.quantity

    selected_products = {}
    for product_id, quantity in quantities.items():
        product = db.query(Product).filter(Product.id == product_id).with_for_update().first()
        if product is None or product.status != ProductStatus.ACTIVE.value:
            raise HTTPException(status_code=404, detail=f"El producto {product_id} no existe o no está activo")
        if product.stock < quantity:
            raise HTTPException(status_code=400, detail=f"Stock insuficiente para el producto '{product.name}'. Stock disponible: {product.stock}")
        selected_products[product_id] = product

    subtotal = Decimal("0.00")
    items = []
    for product_id, quantity in quantities.items():
        product = selected_products[product_id]
        unit_price = Decimal(str(product.price))
        line_total = unit_price * quantity
        subtotal += line_total
        items.append(OrderItem(
            product_id=product.id,
            product_name=product.name,
            product_sku=product.sku,
            unit_price=unit_price,
            quantity=quantity,
            subtotal=line_total,
        ))

    coupon = None
    discount = Decimal("0.00")
    if order_data.coupon_code is not None:
        coupon = db.query(Coupon).filter(Coupon.code == normalize_code(order_data.coupon_code)).with_for_update().first()
        if coupon is None:
            raise HTTPException(status_code=404, detail="El código de cupón no existe")
        discount = validate_coupon_rules(coupon, current_user["id"], subtotal, db)

    order = Order(
        order_number=generate_order_number(),
        user_id=current_user["id"],
        coupon_id=coupon.id if coupon else None,
        recipient_name=order_data.recipient_name,
        phone=order_data.phone,
        street=order_data.street,
        city=order_data.city,
        postal_code=order_data.postal_code,
        province=order_data.province,
        country=order_data.country,
        subtotal=subtotal,
        discount=discount,
        shipping_cost=Decimal("0.00"),
        total=subtotal - discount,
        status=OrderStatus.PENDING.value,
        items=items,
    )
    db.add(order)
    try:
        db.flush()
        for product_id, quantity in quantities.items():
            product = selected_products[product_id]
            previous_stock = product.stock
            product.stock -= quantity
            db.add(StockMovement(
                product_id=product.id,
                user_id=current_user["id"],
                movement_type="SALE",
                quantity=quantity,
                previous_stock=previous_stock,
                new_stock=product.stock,
                reason=f"Pedido {order.order_number}",
            ))
        if coupon is not None:
            register_coupon_redemption(db, coupon, current_user["id"], order.id, discount)
        if commit:
            db.commit()
            db.refresh(order)
        else:
            db.flush()
        order.items  # Load response details before the request session closes.
        return order
    except (IntegrityError, SQLAlchemyError) as exc:
        _handle_commit_error(db, exc)


@router.post("/", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
def create_order(
    order_data: OrderCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        return _create_order(order_data, current_user, db)
    except HTTPException:
        db.rollback()
        raise


@router.put("/{order_id}", response_model=OrderResponse)
def update_order(
    order_data: OrderUpdate,
    order_id: int = Path(gt=0),
    db: Session = Depends(get_db),
    current_admin: dict = Depends(get_current_admin),
):
    order = get_existing_order(db, order_id)
    if order.status == OrderStatus.CANCELLED.value:
        raise HTTPException(status_code=400, detail="No se puede modificar un pedido cancelado")
    if order.status == OrderStatus.DELIVERED.value:
        raise HTTPException(status_code=400, detail="No se puede modificar un pedido entregado")
    if order_data.status == OrderStatus.CANCELLED:
        raise HTTPException(status_code=400, detail="Utiliza el endpoint de cancelación para cancelar el pedido")
    order.status = order_data.status.value
    try:
        db.commit()
        db.refresh(order)
    except (IntegrityError, SQLAlchemyError) as exc:
        _handle_commit_error(db, exc)
    return order


@router.post("/{order_id}/cancel")
def cancel_order(
    order_id: int = Path(gt=0),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    order = get_existing_order(db, order_id)
    check_order_owner(order, current_user)
    is_admin = current_user["role"] == UserRole.ADMIN
    if order.status in (OrderStatus.CANCELLED.value, OrderStatus.DELIVERED.value):
        raise HTTPException(status_code=400, detail="Este pedido no se puede cancelar")
    if not is_admin and order.status != OrderStatus.PENDING.value:
        raise HTTPException(status_code=400, detail="Solo puedes cancelar pedidos que estén en estado PENDING")
    try:
        for item in order.items:
            product = db.query(Product).filter(Product.id == item.product_id).with_for_update().first()
            if product is None:
                continue
            previous_stock = product.stock
            product.stock += item.quantity
            db.add(StockMovement(
                product_id=product.id,
                user_id=current_user["id"],
                movement_type="RETURN",
                quantity=item.quantity,
                previous_stock=previous_stock,
                new_stock=product.stock,
                reason=f"Cancelación del pedido {order.order_number}",
            ))
        order.status = OrderStatus.CANCELLED.value
        db.commit()
    except (IntegrityError, SQLAlchemyError) as exc:
        _handle_commit_error(db, exc)
    return {"message": "Pedido cancelado correctamente", "order_id": order_id, "order_number": order.order_number}
