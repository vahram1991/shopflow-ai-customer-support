from getpass import getpass

from app.database.session import SessionLocal
from app.models.customer import Customer
from app.core.security import hash_password


db = SessionLocal()

try:
    full_name = input("Support agent name: ").strip()
    email = input("Support agent email: ").strip().lower()

    password = getpass("Password: ")
    confirm_password = getpass("Confirm password: ")

    if password != confirm_password:
        raise ValueError("Passwords do not match.")

    if len(password) < 8:
        raise ValueError("Password must contain at least 8 characters.")

    existing_customer = (
        db.query(Customer)
        .filter(Customer.email == email)
        .first()
    )

    if existing_customer:
        raise ValueError("Email is already registered.")

    support_agent = Customer(
        full_name=full_name,
        email=email,
        password_hash=hash_password(password),
        role="support_agent",
    )

    db.add(support_agent)
    db.commit()
    db.refresh(support_agent)

    print("SUPPORT AGENT CREATED SUCCESSFULLY")
    print("Email:", support_agent.email)
    print("Role:", support_agent.role)

except Exception:
    db.rollback()
    raise

finally:
    db.close()