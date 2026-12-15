from uuid import UUID

import jwt

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.config import settings
from app.database.session import get_db
from app.models.customer import Customer


oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/api/auth/login"
)


def get_current_customer(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> Customer:
    """
    Authenticate customer using JWT access token.
    """

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
        )

        customer_id = payload.get("sub")

        if not customer_id:
            raise credentials_exception

        customer_uuid = UUID(customer_id)

    except (jwt.InvalidTokenError, ValueError, TypeError):
        raise credentials_exception

    customer = (
        db.query(Customer)
        .filter(Customer.id == customer_uuid)
        .first()
    )

    if customer is None:
        raise credentials_exception

    return customer

def require_support_agent(
    current_customer: Customer = Depends(get_current_customer),
) -> Customer:
    if current_customer.role != "support_agent":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Support agent access required",
        )

    return current_customer
