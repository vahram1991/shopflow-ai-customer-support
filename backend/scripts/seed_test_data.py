import uuid
from decimal import Decimal

from app.database.session import SessionLocal
from app.models.customer import Customer
from app.models.order import Order


db = SessionLocal()

try:
    alice = db.query(Customer).filter(
        Customer.email == "alice@example.com"
    ).first()

    if alice is None:
        alice = Customer(
            full_name="Alice Smith",
            email="alice@example.com",
        )
        db.add(alice)
        db.flush()

    bob = db.query(Customer).filter(
        Customer.email == "bob@example.com"
    ).first()

    if bob is None:
        bob = Customer(
            full_name="Bob Johnson",
            email="bob@example.com",
        )
        db.add(bob)
        db.flush()

    alice_order = db.query(Order).filter(
        Order.order_number == "ORD-1001"
    ).first()

    if alice_order is None:
        alice_order = Order(
            customer_id=alice.id,
            order_number="ORD-1001",
            status="shipped",
            total_amount=Decimal("149.99"),
            currency="USD",
        )
        db.add(alice_order)

    bob_order = db.query(Order).filter(
        Order.order_number == "ORD-1002"
    ).first()

    if bob_order is None:
        bob_order = Order(
            customer_id=bob.id,
            order_number="ORD-1002",
            status="processing",
            total_amount=Decimal("89.50"),
            currency="USD",
        )
        db.add(bob_order)

    db.commit()

    print("TEST DATA CREATED SUCCESSFULLY")
    print(f"Alice ID: {alice.id}")
    print(f"Bob ID: {bob.id}")

except Exception:
    db.rollback()
    raise

finally:
    db.close()
