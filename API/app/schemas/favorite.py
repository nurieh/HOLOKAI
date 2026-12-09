from datetime import datetime

from pydantic import BaseModel, ConfigDict


# Datos necesarios para añadir un favorito
class FavoriteCreate(BaseModel):
    product_id: int


# Datos de respuesta de un favorito
class FavoriteResponse(BaseModel):
    id: int
    user_id: int
    product_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)