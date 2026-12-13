from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database.connection import get_db
from app.models.cart import Cart
from app.models.cart_item import CartItem
from app.models.order import OrderItem
from app.models.product import Product
from app.routers.orders import _create_order
from app.schemas.cart import CartCheckout, CartResponse, CartStatus
from app.schemas.order import OrderCreate, OrderItemCreate, OrderResponse
from app.schemas.user import UserRole

router = APIRouter(prefix="/carts", tags=["Carts"])


def _commit(db: Session) -> None:
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="El carrito infringe una restricción de datos") from exc
    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail="Error al guardar el carrito") from exc


def _accessible_cart(db: Session, cart_id: int, user: dict, *, for_update: bool = False) -> Cart:
    query = db.query(Cart).filter(Cart.id == cart_id)
    if for_update:
        # Serialize checkout requests for the same cart. The lock is held until
        # the order, stock movements and cart status are committed together.
        query = query.with_for_update()
    cart = query.first()
    if cart is None:
        raise HTTPException(status_code=404, detail="Cart not found")
    if cart.user_id != user["id"] and user["role"] != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="You do not have permission to access this cart")
    return cart


def _check_active(cart: Cart) -> None:
    if cart.status != CartStatus.ACTIVE.value:
        raise HTTPException(status_code=400, detail="Cannot modify an inactive cart")


@router.post("/", response_model=CartResponse, status_code=status.HTTP_201_CREATED)
def create_cart(db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    cart = db.query(Cart).filter(Cart.user_id == current_user["id"], Cart.status == CartStatus.ACTIVE.value).first()
    if cart is not None:
        return cart
    cart = Cart(user_id=current_user["id"], status=CartStatus.ACTIVE.value)
    db.add(cart)
    _commit(db)
    db.refresh(cart)
    return cart


@router.get("/me", response_model=CartResponse)
def get_my_cart(db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    cart = db.query(Cart).filter(Cart.user_id == current_user["id"], Cart.status == CartStatus.ACTIVE.value).first()
    if cart is None:
        raise HTTPException(status_code=404, detail="No active cart found")
    return cart


@router.get("/history", response_model=list[CartResponse])
def get_cart_history(db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    return db.query(Cart).filter(
        Cart.user_id == current_user["id"], Cart.status != CartStatus.ACTIVE.value
    ).order_by(Cart.created_at.desc(), Cart.id.desc()).all()


@router.get("/{cart_id}", response_model=CartResponse)
def get_cart(cart_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    return _accessible_cart(db, cart_id, current_user)


@router.post("/{cart_id}/checkout", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
def checkout_cart(
    cart_id: int,
    checkout_data: CartCheckout,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    cart = _accessible_cart(db, cart_id, current_user, for_update=True)
    _check_active(cart)
    rows = db.query(CartItem).filter(CartItem.cart_id == cart.id).order_by(CartItem.id).all()
    if not rows:
        raise HTTPException(status_code=400, detail="Cannot checkout an empty cart")
    payload = OrderCreate(
        items=[OrderItemCreate(product_id=item.product_id, quantity=item.quantity) for item in rows],
        **checkout_data.model_dump(),
    )
    try:
        order = _create_order(payload, current_user, db, commit=False)
        cart.status = CartStatus.CONVERTED.value
        db.commit()
        db.refresh(order)
        order.items
        return order
    except HTTPException:
        db.rollback()
        raise
    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail="Error al finalizar el carrito") from exc
