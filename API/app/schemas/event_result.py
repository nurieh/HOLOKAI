from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class EventRegistrationResponse(BaseModel):
    id: int
    event_id: int
    user_id: int
    registration_date: datetime | None = None
    status: str
    payment_status: str

    model_config = ConfigDict(from_attributes=True)


class EventResultCreate(BaseModel):
    user_id: int = Field(gt=0)
    position: int = Field(gt=0)
    points: Decimal = Field(default=Decimal("0.00"), ge=0, max_digits=8, decimal_places=2)
    prize: str | None = Field(default=None, max_length=180)
    notes: str | None = None


class EventResultUpdate(BaseModel):
    position: int | None = Field(default=None, gt=0)
    points: Decimal | None = Field(default=None, ge=0, max_digits=8, decimal_places=2)
    prize: str | None = Field(default=None, max_length=180)
    notes: str | None = None


class EventResultResponse(BaseModel):
    id: int
    event_id: int
    user_id: int
    position: int
    points: Decimal
    prize: str | None = None
    notes: str | None = None
    created_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
