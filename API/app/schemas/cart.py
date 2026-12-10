
from datetime import datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


# Estados disponibles para un carrito
class CartStatus(str, Enum):
    ACTIVE = "ACTIVE"
    CONVERTED = "CONVERTED"
    ABANDONED = "ABANDONED"


# Esquema de respuesta del carrito
class CartResponse(BaseModel):
    id: int
    user_id: int
    status: CartStatus
    created_at: datetime | None = None
    updated_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


# Datos necesarios para finalizar la compra
class CartCheckout(BaseModel):
    recipient_name: str = Field(min_length=2, max_length=160)
    phone: str = Field(min_length=1, max_length=25)
    street: str = Field(min_length=1, max_length=220)
    city: str = Field(min_length=1, max_length=100)
    postal_code: str = Field(min_length=1, max_length=15)
    province: str = Field(min_length=1, max_length=100)
    country: str = Field(default="España", max_length=100)

    # Cupón de descuento opcional
    coupon_code: str | None = Field(
        default=None,
        min_length=1,
        max_length=50
    )
