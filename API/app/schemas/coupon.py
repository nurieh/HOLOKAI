
from datetime import datetime
from decimal import Decimal
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class CouponDiscountType(str, Enum):
    PERCENTAGE = "PERCENTAGE"
    FIXED = "FIXED"


class CouponBase(BaseModel):
    code: str = Field(min_length=1, max_length=50)
    description: str | None = Field(default=None, max_length=255)
    discount_type: CouponDiscountType
    discount_value: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    min_purchase: Decimal = Field(default=Decimal("0.00"), ge=0)
    max_uses: int | None = Field(default=None, gt=0)
    start_date: datetime | None = None
    end_date: datetime | None = None
    is_active: bool = True


class CouponCreate(CouponBase):
    pass


class CouponUpdate(BaseModel):
    code: str | None = Field(default=None, min_length=1, max_length=50)
    description: str | None = Field(default=None, max_length=255)
    discount_type: CouponDiscountType | None = None
    discount_value: Decimal | None = Field(
        default=None, gt=0, max_digits=10, decimal_places=2
    )
    min_purchase: Decimal | None = Field(default=None, ge=0)
    max_uses: int | None = Field(default=None, gt=0)
    start_date: datetime | None = None
    end_date: datetime | None = None
    is_active: bool | None = None


class CouponResponse(CouponBase):
    id: int
    used_count: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CouponValidationRequest(BaseModel):
    code: str = Field(min_length=1, max_length=50)
    purchase_amount: Decimal = Field(gt=0)


class CouponValidationResponse(BaseModel):
    valid: bool
    message: str
    coupon_id: int | None = None
    discount: Decimal = Decimal("0.00")
