from datetime import datetime

from pydantic import BaseModel, Field, ConfigDict


# Datos necesarios para añadir un producto al carrito
class CartItemCreate(BaseModel):
    product_id: int
    quantity: int = Field(default=1, gt=0)


# Datos para modificar la cantidad de un producto
class CartItemUpdate(BaseModel):
    quantity: int = Field(gt=0)


# Datos de respuesta de un producto del carrito
class CartItemResponse(BaseModel):
    id: int
    cart_id: int
    product_id: int
    quantity: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)