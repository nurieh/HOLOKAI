from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status

from app.schemas.favorite import (
    FavoriteCreate,
    FavoriteResponse
)
from app.schemas.product import ProductStatus
from app.core.dependencies import get_current_user

from app.routers.products import products


router = APIRouter(
    prefix="/favorites",
    tags=["Favorites"]
)


# ==========================================
# ALMACENAMIENTO TEMPORAL DE FAVORITOS
# ==========================================

favorites = {}
next_favorite_id = 1


# ==========================================
# POST: AÑADIR UN FAVORITO
# ==========================================

@router.post(
    "/",
    response_model=FavoriteResponse,
    status_code=status.HTTP_201_CREATED
)
def add_favorite(
    favorite_data: FavoriteCreate,
    current_user: dict = Depends(get_current_user)
):
    global next_favorite_id

    # Comprobar que el producto existe
    product = products.get(favorite_data.product_id)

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

    # Comprobar si ya está guardado en favoritos
    for favorite in favorites.values():
        if (
            favorite["user_id"] == current_user["id"]
            and favorite["product_id"] == favorite_data.product_id
        ):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Product is already in favorites"
            )

    # Crear favorito
    new_favorite = {
        "id": next_favorite_id,
        "user_id": current_user["id"],
        "product_id": favorite_data.product_id,
        "created_at": datetime.now()
    }

    favorites[next_favorite_id] = new_favorite
    next_favorite_id += 1

    return new_favorite


# ==========================================
# GET: CONSULTAR MIS FAVORITOS
# ==========================================

@router.get(
    "/",
    response_model=list[FavoriteResponse]
)
def get_favorites(
    current_user: dict = Depends(get_current_user)
):
    user_favorites = [
        favorite
        for favorite in favorites.values()
        if favorite["user_id"] == current_user["id"]
    ]

    return sorted(
        user_favorites,
        key=lambda favorite: favorite["created_at"],
        reverse=True
    )


# ==========================================
# GET: CONSULTAR UN FAVORITO
# ==========================================

@router.get(
    "/{product_id}",
    response_model=FavoriteResponse
)
def get_favorite(
    product_id: int,
    current_user: dict = Depends(get_current_user)
):
    for favorite in favorites.values():
        if (
            favorite["user_id"] == current_user["id"]
            and favorite["product_id"] == product_id
        ):
            return favorite

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Favorite not found"
    )


# ==========================================
# DELETE: ELIMINAR UN FAVORITO
# ==========================================

@router.delete(
    "/{product_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_favorite(
    product_id: int,
    current_user: dict = Depends(get_current_user)
):
    for favorite_id, favorite in list(favorites.items()):
        if (
            favorite["user_id"] == current_user["id"]
            and favorite["product_id"] == product_id
        ):
            del favorites[favorite_id]
            return None

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Favorite not found"
    )