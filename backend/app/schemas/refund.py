from decimal import Decimal
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class RefundRequestCreate(BaseModel):
    order_number: str = Field(min_length=1, max_length=50)
    amount: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    reason: str = Field(min_length=5, max_length=1000)


class RefundEligibilityResponse(BaseModel):
    eligible: bool
    reason: str
    order_number: Optional[str] = None
    order_total: Optional[Decimal] = None
    currency: Optional[str] = None


class RefundResponse(BaseModel):
    id: str
    order_number: str
    amount: Decimal
    currency: str
    reason: str
    status: str
    created_at: datetime

class RefundReviewRequest(BaseModel):
    review_note: str = Field(
        min_length=5,
        max_length=1000,
    )


class PendingRefundResponse(BaseModel):
    id: str
    order_number: str
    customer_email: str
    amount: Decimal
    currency: str
    reason: str
    status: str
    created_at: datetime
