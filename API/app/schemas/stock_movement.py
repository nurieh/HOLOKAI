from enum import Enum

from pydantic import BaseModel, Field, model_validator


class StockMovementType(str, Enum):
    ENTRY = "ENTRY"
    SALE = "SALE"
    RETURN = "RETURN"
    ADJUSTMENT = "ADJUSTMENT"


class StockMovementCreate(BaseModel):
    product_id: int = Field(gt=0)
    movement_type: StockMovementType
    quantity: int = Field(gt=0)
    new_stock: int | None = Field(default=None, ge=0)
    reason: str | None = Field(default=None, max_length=255)

    @model_validator(mode="after")
    def validate_adjustment(self):
        if self.movement_type == StockMovementType.ADJUSTMENT and self.new_stock is None:
            raise ValueError("new_stock es obligatorio para un ajuste")
        if self.movement_type != StockMovementType.ADJUSTMENT and self.new_stock is not None:
            raise ValueError("new_stock solo se admite para un ajuste")
        return self


class StockMovementResponse(BaseModel):
    id: int
    product_id: int
    user_id: int | None = None
    movement_type: StockMovementType
    quantity: int
    previous_stock: int
    new_stock: int
    reason: str | None = None
