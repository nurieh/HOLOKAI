
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status

from app.schemas.cart import CartResponse, CartStatus, CartCheckout
from app.core.dependencies import get_current_user, get_current_admin

from app.schemas.order import (
    OrderCreate,
    OrderItemCreate,
    OrderResponse
)

from app.routers.orders import create_order


router = APIRouter(
    prefix="/carts",
    tags=["Carts"]
)


# Almacenamiento temporal en memoria
carts = {}
next_cart_id = 1


# Crear un carrito activo
@router.post("/", response_model=CartResponse, status_code=status.HTTP_201_CREATED)
def create_cart(current_user: dict = Depends(get_current_user)):
    global next_cart_id

    # Comprobar si el usuario ya tiene un carrito activo
    for cart in carts.values():
        if (
            cart["user_id"] == current_user["id"]
            and cart["status"] == CartStatus.ACTIVE
        ):
            return cart

    now = datetime.now()

    cart = {
        "id": next_cart_id,
        "user_id": current_user["id"],
        "status": CartStatus.ACTIVE,
        "created_at": now,
        "updated_at": now
    }

    carts[next_cart_id] = cart
    next_cart_id += 1

    return cart


# Consultar el carrito activo del usuario
@router.get("/me", response_model=CartResponse)
def get_my_cart(current_user: dict = Depends(get_current_user)):
    for cart in carts.values():
        if (
            cart["user_id"] == current_user["id"]
            and cart["status"] == CartStatus.ACTIVE
        ):
            return cart

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="No active cart found"
    )


# Consultar el historial de carritos del usuario
@router.get("/history", response_model=list[CartResponse])
def get_cart_history(current_user: dict = Depends(get_current_user)):
    history = [
        cart
        for cart in carts.values()
        if (
            cart["user_id"] == current_user["id"]
            and cart["status"] != CartStatus.ACTIVE
        )
    ]

    return sorted(
        history,
        key=lambda cart: cart["created_at"],
        reverse=True
    )


# Consultar un carrito por su ID
@router.get("/{cart_id}", response_model=CartResponse)
def get_cart(
    cart_id: int,
    current_user: dict = Depends(get_current_user)
):
    cart = carts.get(cart_id)

    if cart is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cart not found"
        )

    if (
        cart["user_id"] != current_user["id"]
        and current_user["role"] != "ADMIN"
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to access this cart"
        )

    return cart


# Finalizar compra y convertir carrito en pedido
@router.post(
    "/{cart_id}/checkout",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED
)
def checkout_cart(
    cart_id: int,
    checkout_data: CartCheckout,
    current_user: dict = Depends(get_current_user)
):
    # Comprobar que el carrito existe
    cart = carts.get(cart_id)

    if cart is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cart not found"
        )

    # El carrito debe pertenecer al usuario autenticado
    if cart["user_id"] != current_user["id"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to checkout this cart"
        )

    # Comprobar que el carrito está activo
    if cart["status"] != CartStatus.ACTIVE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This cart is not active"
        )

    # Obtener los artículos del carrito
    from app.routers.cart_items import cart_items

    selected_items = [
        item
        for item in cart_items.values()
        if item["cart_id"] == cart_id
    ]

    if not selected_items:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot checkout an empty cart"
        )

    # Preparar los productos para la creación del pedido
    order_items = [
        OrderItemCreate(
            product_id=item["product_id"],
            quantity=item["quantity"]
        )
        for item in selected_items
    ]

    # Construir los datos del pedido, incluyendo el cupón
    order_data = OrderCreate(
        items=order_items,
        **checkout_data.model_dump()
    )

    # Reutilizar la función existente de creación de pedidos
    new_order = create_order(order_data, current_user)

    # Convertir el carrito después de crear correctamente el pedido
    cart["status"] = CartStatus.CONVERTED
    cart["updated_at"] = datetime.now()

    return new_order
