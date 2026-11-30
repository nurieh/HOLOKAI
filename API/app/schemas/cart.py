
from datetime import datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict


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
