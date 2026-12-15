
from datetime import datetime
from typing import List

from pydantic import BaseModel, Field


class OrderItemResponse(BaseModel):
    id: str
    product_name: str
    quantity: int
    unit_price: str
    line_total: str


class OrderStatusResponse(BaseModel):
    order_id: str
    order_number: str
    status: str
    total_amount: str
    currency: str
    created_at: datetime
    items: List[OrderItemResponse] = Field(default_factory=list)
