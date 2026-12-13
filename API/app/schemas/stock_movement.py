from datetime import datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class StockMovementType(str, Enum):
    ENTRY = "ENTRY"
    SALE = "SALE"
    RETURN = "RETURN"
    ADJUSTMENT = "ADJUSTMENT"


class StockMovementCreate(BaseModel):
    product_id: int = Field(gt=0)
    movement_type: StockMovementType
    quantity: int = Field(gt=0)
    reason: str | None = Field(default=None, max_length=255)


class StockMovementResponse(BaseModel):
    id: int
    product_id: int
    user_id: int | None = None
    movement_type: StockMovementType
    quantity: int
    previous_stock: int
    new_stock: int
    reason: str | None = None
    created_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
