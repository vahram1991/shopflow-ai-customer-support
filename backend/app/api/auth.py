from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.auth import RegisterRequest, TokenResponse
from app.services.auth_service import (
    register_customer,
    authenticate_customer,
)
from app.core.security import create_access_token


router = APIRouter(
    prefix="/api/auth",
    tags=["Authentication"],
)

from app.core.dependencies import get_current_customer


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(
    request: RegisterRequest,
    db: Session = Depends(get_db),
):
    try:
        customer = register_customer(
            db=db,
            full_name=request.full_name,
            email=request.email,
            password=request.password,
        )

        return {
            "id": str(customer.id),
            "full_name": customer.full_name,
            "email": customer.email,
        }

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        )


@router.post("/login", response_model=TokenResponse)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    customer = authenticate_customer(
        db=db,
        email=form_data.username,
        password=form_data.password,
    )

    if customer is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(
        customer_id=str(customer.id),
    )

    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
    )

@router.get("/me")
def get_my_profile(
    current_customer=Depends(get_current_customer),
):
    return {
        "id": str(current_customer.id),
        "full_name": current_customer.full_name,
        "email": current_customer.email,
        "role": current_customer.role,
        "created_at": current_customer.created_at,
    }