from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.core.dependencies import get_current_customer
from app.models.customer import Customer

from app.services.order_service import (
    get_order_status,
    get_customer_orders,
)
from app.schemas.order import OrderStatusResponse


router = APIRouter(
    prefix="/api/orders",
    tags=["Orders"],
)


@router.get(
    "/{order_number}",
    response_model=OrderStatusResponse,
)
def read_order_status(
    order_number: str,
    db: Session = Depends(get_db),
    current_customer: Customer = Depends(get_current_customer),
):
    order = get_order_status(
        db=db,
        customer_id=current_customer.id,
        order_number=order_number,
    )

    if order is None:
        raise HTTPException(
            status_code=404,
            detail="Order not found",
        )

    return order

@router.get("/")
def read_customer_orders(
    db: Session = Depends(get_db),
    current_customer: Customer = Depends(get_current_customer),
):
    orders = get_customer_orders(
        db=db,
        customer_id=current_customer.id,
    )

    return {
        "total": len(orders),
        "orders": orders,
    }