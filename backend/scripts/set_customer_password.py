from app.database.session import SessionLocal
from app.models.customer import Customer
from app.core.security import hash_password


db = SessionLocal()

try:
    email = input("Customer email: ").strip().lower()
    password = input("New password: ")
    confirm_password = input("Confirm password: ")

    if password != confirm_password:
        raise ValueError("Passwords do not match.")

    if len(password) < 8:
        raise ValueError("Password must contain at least 8 characters.")

    customer = (
        db.query(Customer)
        .filter(Customer.email == email)
        .first()
    )

    if customer is None:
        raise ValueError("Customer not found.")

    customer.password_hash = hash_password(password)

    db.commit()

    print("PASSWORD UPDATED SUCCESSFULLY")
    print("Customer:", customer.email)

except Exception:
    db.rollback()
    raise

finally:
    db.close()