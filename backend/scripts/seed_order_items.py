
from decimal import Decimal

from app.database.session import SessionLocal
from app.models.order import Order
from app.models.order_item import OrderItem


ORDER_ITEMS = {
    "ORD-1001": [
        {
            "product_name": "Wireless Headphones",
            "quantity": 1,
            "unit_price": Decimal("99.99"),
        },
        {
            "product_name": "USB-C Charging Cable",
            "quantity": 2,
            "unit_price": Decimal("25.00"),
        },
    ],
    "ORD-1002": [
        {
            "product_name": "Laptop Stand",
            "quantity": 1,
            "unit_price": Decimal("49.50"),
        },
        {
            "product_name": "Wireless Mouse",
            "quantity": 1,
            "unit_price": Decimal("40.00"),
        },
    ],
    "ORD-1003": [
        {
            "product_name": "Mechanical Keyboard",
            "quantity": 1,
            "unit_price": Decimal("89.99"),
        },
        {
            "product_name": "Desk Mat",
            "quantity": 2,
            "unit_price": Decimal("30.00"),
        },
    ],
    "ORD-1004": [
        {
            "product_name": "27-inch Monitor",
            "quantity": 1,
            "unit_price": Decimal("179.99"),
        },
        {
            "product_name": "HDMI Cable",
            "quantity": 1,
            "unit_price": Decimal("20.00"),
        },
    ],
}


db = SessionLocal()

try:
    for order_number, items in ORDER_ITEMS.items():
        order = (
            db.query(Order)
            .filter(Order.order_number == order_number)
            .first()
        )

        if order is None:
            raise ValueError(
                "Order not found: {}".format(order_number)
            )

        existing_items = (
            db.query(OrderItem)
            .filter(OrderItem.order_id == order.id)
            .count()
        )

        if existing_items > 0:
            print(
                "{} already has items. Skipping.".format(order_number)
            )
            continue

        items_total = sum(
            item["unit_price"] * item["quantity"]
            for item in items
        )

        if items_total != order.total_amount:
            raise ValueError(
                "{} total mismatch: items={}, order={}".format(
                    order_number,
                    items_total,
                    order.total_amount,
                )
            )

        for item_data in items:
            db.add(
                OrderItem(
                    order_id=order.id,
                    product_name=item_data["product_name"],
                    quantity=item_data["quantity"],
                    unit_price=item_data["unit_price"],
                )
            )

        print(
            "{}: {} items prepared.".format(
                order_number,
                len(items),
            )
        )

    db.commit()
    print("ORDER ITEMS SEEDED SUCCESSFULLY")

except Exception:
    db.rollback()
    raise

finally:
    db.close()
