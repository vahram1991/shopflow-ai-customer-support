from typing import Optional

from sqlalchemy.orm import Session

from app.models.customer import Customer
from app.core.security import hash_password, verify_password


def register_customer(
    db: Session,
    full_name: str,
    email: str,
    password: str,
) -> Customer:
    """
    Register a new customer with a hashed password.
    """

    existing_customer = (
        db.query(Customer)
        .filter(Customer.email == email)
        .first()
    )

    if existing_customer:
        raise ValueError("Email is already registered")

    customer = Customer(
        full_name=full_name,
        email=email,
        password_hash=hash_password(password),
    )

    db.add(customer)
    db.commit()
    db.refresh(customer)

    return customer


def authenticate_customer(
    db: Session,
    email: str,
    password: str,
) -> Optional[Customer]:
    """
    Authenticate customer using email and password.
    """

    customer = (
        db.query(Customer)
        .filter(Customer.email == email)
        .first()
    )

    if customer is None:
        return None

    if customer.password_hash is None:
        return None

    if not verify_password(password, customer.password_hash):
        return None

    return customer
