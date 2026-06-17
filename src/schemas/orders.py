"""Order request/response schemas."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class OrderCreate(BaseModel):
    customer_id: str
    product: str
    quantity: int = Field(gt=0)
    total: float = Field(gt=0)


class OrderResponse(BaseModel):
    id: str
    customer_id: str
    product: str
    quantity: int
    total: float
    status: str
    created_at: datetime
    cancelled_at: Optional[datetime] = None
