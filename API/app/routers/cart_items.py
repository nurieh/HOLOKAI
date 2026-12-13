from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database.connection import get_db
from app.models.cart import Cart
from app.models.cart_item import CartItem
from app.models.product import Product
from app.schemas.cart import CartStatus
from app.schemas.cart_item import CartItemCreate, CartItemResponse, CartItemUpdate
from app.schemas.product import ProductStatus
from app.schemas.user import UserRole

router = APIRouter(tags=["Cart Items"])


def get_accessible_cart(db: Session, cart_id: int, current_user: dict) -> Cart:
    cart = db.get(Cart, cart_id)
    if cart is None:
        raise HTTPException(status_code=404, detail="Cart not found")
    if cart.user_id != current_user["id"] and current_user["role"] != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="You do not have permission to access this cart")
    return cart


def _check_product(db: Session, product_id: int) -> Product:
    product = db.get(Product, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    if product.status != ProductStatus.ACTIVE.value:
        raise HTTPException(status_code=400, detail="Product is not available")
    return product


def _commit(db: Session) -> None:
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="El producto ya está en el carrito o infringe una restricción") from exc
    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail="Error al guardar el carrito") from exc


@router.post("/carts/{cart_id}/items", response_model=CartItemResponse, status_code=status.HTTP_201_CREATED)
def add_cart_item(cart_id: int, item_data: CartItemCreate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    cart = get_accessible_cart(db, cart_id, current_user)
    if cart.status != CartStatus.ACTIVE.value:
        raise HTTPException(status_code=400, detail="Cannot modify an inactive cart")
    product = _check_product(db, item_data.product_id)
    item = db.query(CartItem).filter_by(cart_id=cart_id, product_id=product.id).first()
    quantity = item.quantity + item_data.quantity if item else item_data.quantity
    if quantity > product.stock:
        raise HTTPException(status_code=400, detail="Not enough stock available")
    if item is not None:
        item.quantity = quantity
    else:
        item = CartItem(cart_id=cart.id, product_id=product.id, quantity=quantity)
        db.add(item)
    _commit(db)
    db.refresh(item)
    return item


@router.get("/carts/{cart_id}/items", response_model=list[CartItemResponse])
def get_cart_items(cart_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    get_accessible_cart(db, cart_id, current_user)
    return db.query(CartItem).filter(CartItem.cart_id == cart_id).order_by(CartItem.id).all()


@router.put("/carts/{cart_id}/items/{item_id}", response_model=CartItemResponse)
def update_cart_item(cart_id: int, item_id: int, item_data: CartItemUpdate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    cart = get_accessible_cart(db, cart_id, current_user)
    if cart.status != CartStatus.ACTIVE.value:
        raise HTTPException(status_code=400, detail="Cannot modify an inactive cart")
    item = db.query(CartItem).filter_by(id=item_id, cart_id=cart_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Cart item not found")
    product = _check_product(db, item.product_id)
    if item_data.quantity > product.stock:
        raise HTTPException(status_code=400, detail="Not enough stock available")
    item.quantity = item_data.quantity
    _commit(db)
    db.refresh(item)
    return item


@router.delete("/carts/{cart_id}/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_cart_item(cart_id: int, item_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    cart = get_accessible_cart(db, cart_id, current_user)
    if cart.status != CartStatus.ACTIVE.value:
        raise HTTPException(status_code=400, detail="Cannot modify an inactive cart")
    item = db.query(CartItem).filter_by(id=item_id, cart_id=cart_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Cart item not found")
    db.delete(item)
    _commit(db)


@router.delete("/carts/{cart_id}/items")
def clear_cart(cart_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    cart = get_accessible_cart(db, cart_id, current_user)
    if cart.status != CartStatus.ACTIVE.value:
        raise HTTPException(status_code=400, detail="Cannot modify an inactive cart")
    count = db.query(CartItem).filter(CartItem.cart_id == cart_id).delete(synchronize_session=False)
    _commit(db)
    return {"message": "Cart emptied successfully", "deleted_items": count}