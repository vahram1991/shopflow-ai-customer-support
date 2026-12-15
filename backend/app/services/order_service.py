
from uuid import UUID

from sqlalchemy.orm import Session

from app.models.order import Order
from app.models.order_item import OrderItem


def get_order_status(
    db: Session,
    customer_id: UUID,
    order_number: str,
):
    """
    Retrieve an order with its items,
    belonging to the authenticated customer.
    """

    order = (
        db.query(Order)
        .filter(
            Order.order_number == order_number,
            Order.customer_id == customer_id,
        )
        .first()
    )

    if order is None:
        return None

    items = (
        db.query(OrderItem)
        .filter(OrderItem.order_id == order.id)
        .all()
    )

    return {
        "order_id": str(order.id),
        "order_number": order.order_number,
        "status": order.status,
        "total_amount": str(order.total_amount),
        "currency": order.currency,
        "created_at": order.created_at.isoformat(),
        "items": [
            {
                "id": str(item.id),
                "product_name": item.product_name,
                "quantity": item.quantity,
                "unit_price": str(item.unit_price),
                "line_total": str(
                    item.unit_price * item.quantity
                ),
            }
            for item in items
        ],
    }


def get_customer_orders(
    db: Session,
    customer_id: UUID,
):
    """
    Retrieve all orders belonging to the authenticated customer.
    """

    orders = (
        db.query(Order)
        .filter(Order.customer_id == customer_id)
        .order_by(Order.created_at.desc())
        .all()
    )

    return [
        {
            "order_id": str(order.id),
            "order_number": order.order_number,
            "status": order.status,
            "total_amount": str(order.total_amount),
            "currency": order.currency,
            "created_at": order.created_at.isoformat(),
        }
        for order in orders
    ]
