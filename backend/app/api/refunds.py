from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from decimal import Decimal

from app.core.dependencies import require_support_agent
from app.schemas.refund import PendingRefundResponse
from app.services.refund_service import get_pending_refunds
from typing import List

from app.database.session import get_db
from app.core.dependencies import get_current_customer
from app.models.customer import Customer

from uuid import UUID

from app.schemas.refund import RefundReviewRequest
from app.services.refund_service import review_refund_request

from app.services.refund_service import get_customer_refunds

from app.schemas.refund import (
    RefundRequestCreate,
    RefundEligibilityResponse,
    RefundResponse,
)

from app.services.refund_service import (
    check_refund_eligibility,
    create_refund_request,
)


router = APIRouter(
    prefix="/api/refunds",
    tags=["Refunds"],
)


@router.post(
    "/check-eligibility",
    response_model=RefundEligibilityResponse,
)
def check_eligibility(
    request: RefundRequestCreate,
    db: Session = Depends(get_db),
    current_customer: Customer = Depends(get_current_customer),
):
    result = check_refund_eligibility(
        db=db,
        customer_id=current_customer.id,
        order_number=request.order_number,
        amount=request.amount,
    )

    return result


@router.post(
    "",
    response_model=RefundResponse,
    status_code=status.HTTP_201_CREATED,
)
def request_refund(
    request: RefundRequestCreate,
    db: Session = Depends(get_db),
    current_customer: Customer = Depends(get_current_customer),
):
    try:
        result = create_refund_request(
            db=db,
            customer_id=current_customer.id,
            order_number=request.order_number,
            amount=request.amount,
            reason=request.reason,
        )

        return result

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )

@router.get(
    "/pending",
    response_model=List[PendingRefundResponse],
)
def read_pending_refunds(
    db: Session = Depends(get_db),
    support_agent: Customer = Depends(require_support_agent),
):
    return get_pending_refunds(db=db)

@router.post("/{refund_id}/approve")
def approve_refund(
    refund_id: UUID,
    request: RefundReviewRequest,
    db: Session = Depends(get_db),
    support_agent: Customer = Depends(require_support_agent),
):
    try:
        return review_refund_request(
            db=db,
            refund_id=refund_id,
            support_agent=support_agent,
            decision="approved",
            review_note=request.review_note,
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND
            if str(error) == "Refund request not found."
            else status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )


@router.post("/{refund_id}/reject")
def reject_refund(
    refund_id: UUID,
    request: RefundReviewRequest,
    db: Session = Depends(get_db),
    support_agent: Customer = Depends(require_support_agent),
):
    try:
        return review_refund_request(
            db=db,
            refund_id=refund_id,
            support_agent=support_agent,
            decision="rejected",
            review_note=request.review_note,
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND
            if str(error) == "Refund request not found."
            else status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )

@router.get("/my-requests")
def read_my_refund_requests(
    db: Session = Depends(get_db),
    current_customer: Customer = Depends(get_current_customer),
):
    return get_customer_refunds(
        db=db,
        customer_id=current_customer.id,
    )