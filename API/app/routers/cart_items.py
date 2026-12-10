from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status

from app.schemas.cart import CartStatus
from app.schemas.cart_item import (
    CartItemCreate,
    CartItemUpdate,
    CartItemResponse
)
from app.schemas.product import ProductStatus
from app.schemas.user import UserRole
from app.core.dependencies import get_current_user

from app.routers.carts import carts
from app.routers.products import products


router = APIRouter(
    tags=["Cart Items"]
)


# Almacenamiento temporal en memoria
cart_items = {}
next_cart_item_id = 1


# Comprobar que el carrito existe y que el usuario tiene permiso
def get_accessible_cart(cart_id: int, current_user: dict):
    cart = carts.get(cart_id)

    if cart is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cart not found"
        )

    if (
        cart["user_id"] != current_user["id"]
        and current_user["role"] != UserRole.ADMIN
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to access this cart"
        )

    return cart


# Comprobar que el carrito está activo
def check_active_cart(cart: dict):
    if cart["status"] != CartStatus.ACTIVE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot modify an inactive cart"
        )


# Añadir un producto al carrito
@router.post(
    "/carts/{cart_id}/items",
    response_model=CartItemResponse,
    status_code=status.HTTP_201_CREATED
)
def add_cart_item(
    cart_id: int,
    item_data: CartItemCreate,
    current_user: dict = Depends(get_current_user)
):
    global next_cart_item_id

    cart = get_accessible_cart(cart_id, current_user)
    check_active_cart(cart)

    # Comprobar que el producto existe
    product = products.get(item_data.product_id)

    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )

    # Comprobar que el producto está activo
    if product["status"] != ProductStatus.ACTIVE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Product is not available"
        )

    # Comprobar que hay stock suficiente
    existing_item = None

    for item in cart_items.values():
        if (
            item["cart_id"] == cart_id
            and item["product_id"] == item_data.product_id
        ):
            existing_item = item
            break

    current_quantity = existing_item["quantity"] if existing_item else 0
    new_quantity = current_quantity + item_data.quantity

    if new_quantity > product["stock"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Not enough stock available"
        )

    # Si el producto ya está en el carrito, aumentar su cantidad
    if existing_item:
        existing_item["quantity"] = new_quantity
        return existing_item

    # Crear una nueva línea del carrito
    new_item = {
        "id": next_cart_item_id,
        "cart_id": cart_id,
        "product_id": item_data.product_id,
        "quantity": item_data.quantity,
        "created_at": datetime.now()
    }

    cart_items[next_cart_item_id] = new_item
    next_cart_item_id += 1

    return new_item


# Consultar los productos de un carrito
@router.get(
    "/carts/{cart_id}/items",
    response_model=list[CartItemResponse]
)
def get_cart_items(
    cart_id: int,
    current_user: dict = Depends(get_current_user)
):
    get_accessible_cart(cart_id, current_user)

    return [
        item
        for item in cart_items.values()
        if item["cart_id"] == cart_id
    ]


# Modificar la cantidad de un producto
@router.put(
    "/carts/{cart_id}/items/{item_id}",
    response_model=CartItemResponse
)
def update_cart_item(
    cart_id: int,
    item_id: int,
    item_data: CartItemUpdate,
    current_user: dict = Depends(get_current_user)
):
    cart = get_accessible_cart(cart_id, current_user)
    check_active_cart(cart)

    item = cart_items.get(item_id)

    if item is None or item["cart_id"] != cart_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cart item not found"
        )

    product = products.get(item["product_id"])

    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )

    if product["status"] != ProductStatus.ACTIVE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Product is not available"
        )

    if item_data.quantity > product["stock"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Not enough stock available"
        )

    item["quantity"] = item_data.quantity

    return item


# Eliminar un producto del carrito
@router.delete(
    "/carts/{cart_id}/items/{item_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_cart_item(
    cart_id: int,
    item_id: int,
    current_user: dict = Depends(get_current_user)
):
    cart = get_accessible_cart(cart_id, current_user)
    check_active_cart(cart)

    item = cart_items.get(item_id)

    if item is None or item["cart_id"] != cart_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cart item not found"
        )

    del cart_items[item_id]

    return None


# Vaciar completamente un carrito
@router.delete(
    "/carts/{cart_id}/items",
    status_code=status.HTTP_200_OK
)
def clear_cart(
    cart_id: int,
    current_user: dict = Depends(get_current_user)
):
    cart = get_accessible_cart(cart_id, current_user)
    check_active_cart(cart)

    deleted_count = 0

    for item_id, item in list(cart_items.items()):
        if item["cart_id"] == cart_id:
            del cart_items[item_id]
            deleted_count += 1

    return {
        "message": "Cart emptied successfully",
        "deleted_items": deleted_count
    }