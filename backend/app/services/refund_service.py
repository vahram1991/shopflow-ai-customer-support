from decimal import Decimal
from uuid import UUID
from app.models.customer import Customer

from sqlalchemy.orm import Session

from app.models.order import Order
from app.models.refund_request import RefundRequest

from app.models.audit_event import AuditEvent


def check_refund_eligibility(
    db: Session,
    customer_id: UUID,
    order_number: str,
    amount: Decimal,
):
    """
    Check whether a customer can request a refund.
    """

    if amount <= Decimal("0"):
        return {
            "eligible": False,
            "reason": "Refund amount must be greater than zero.",
        }

    order = (
        db.query(Order)
        .filter(
            Order.order_number == order_number,
            Order.customer_id == customer_id,
        )
        .first()
    )

    if order is None:
        return {
            "eligible": False,
            "reason": "Order not found.",
        }

    if order.status != "delivered":
        return {
            "eligible": False,
            "reason": "Only delivered orders are eligible for refunds.",
        }

    if amount > order.total_amount:
        return {
            "eligible": False,
            "reason": "Refund amount exceeds the order total.",
        }

    existing_refund = (
        db.query(RefundRequest)
        .filter(
            RefundRequest.order_id == order.id,
            RefundRequest.status == "pending_approval",
        )
        .first()
    )

    if existing_refund:
        return {
            "eligible": False,
            "reason": "A pending refund request already exists.",
        }

    return {
        "eligible": True,
        "reason": "Order is eligible for a refund request.",
        "order_id": order.id,
        "order_number": order.order_number,
        "order_total": order.total_amount,
        "currency": order.currency,
    }


def create_refund_request(
    db: Session,
    customer_id: UUID,
    order_number: str,
    amount: Decimal,
    reason: str,
):
    """
    Create a refund request requiring human approval.
    """

    eligibility = check_refund_eligibility(
        db=db,
        customer_id=customer_id,
        order_number=order_number,
        amount=amount,
    )

    if not eligibility["eligible"]:
        raise ValueError(eligibility["reason"])

    refund_request = RefundRequest(
        customer_id=customer_id,
        order_id=eligibility["order_id"],
        amount=amount,
        reason=reason,
        status="pending_approval",
    )

    try:
        db.add(refund_request)
        db.commit()
        db.refresh(refund_request)

    except Exception:
        db.rollback()
        raise

    return {
        "id": str(refund_request.id),
        "order_number": order_number,
        "amount": str(refund_request.amount),
        "currency": eligibility["currency"],
        "reason": refund_request.reason,
        "status": refund_request.status,
        "created_at": refund_request.created_at.isoformat(),
    }

def get_pending_refunds(db: Session):
    refunds = (
        db.query(
            RefundRequest,
            Order.order_number,
            Order.currency,
            Customer.email,
        )
        .join(
            Order,
            RefundRequest.order_id == Order.id,
        )
        .join(
            Customer,
            RefundRequest.customer_id == Customer.id,
        )
        .filter(
            RefundRequest.status == "pending_approval"
        )
        .order_by(
            RefundRequest.created_at.asc()
        )
        .all()
    )

    return [
        {
            "id": str(refund.id),
            "order_number": order_number,
            "customer_email": customer_email,
            "amount": refund.amount,
            "currency": currency,
            "reason": refund.reason,
            "status": refund.status,
            "created_at": refund.created_at,
        }
        for (
            refund,
            order_number,
            currency,
            customer_email,
        ) in refunds
    ]


from datetime import datetime, timezone



def review_refund_request(
    db: Session,
    refund_id: UUID,
    support_agent: Customer,
    decision: str,
    review_note: str,
):
    if decision not in ("approved", "rejected"):
        raise ValueError("Invalid refund decision.")

    refund = (
        db.query(RefundRequest)
        .filter(RefundRequest.id == refund_id)
        .with_for_update()
        .first()
    )

    if refund is None:
        raise ValueError("Refund request not found.")

    if refund.status != "pending_approval":
        raise ValueError("Refund request has already been reviewed.")

    refund.status = decision
    refund.reviewed_by = support_agent.email
    refund.review_note = review_note
    refund.reviewed_at = datetime.now(timezone.utc)

    audit_event = AuditEvent(
        actor_type="support_agent",
        actor_id=str(support_agent.id),
        action="refund_" + decision,
        resource_type="refund_request",
        resource_id=str(refund.id),
        status="success",
        details={
            "review_note": review_note,
            "refund_amount": str(refund.amount),
        },
    )

    db.add(audit_event)

    try:
        db.commit()
        db.refresh(refund)
    except Exception:
        db.rollback()
        raise

    return {
        "id": str(refund.id),
        "status": refund.status,
        "reviewed_by": refund.reviewed_by,
        "review_note": refund.review_note,
        "reviewed_at": refund.reviewed_at,
    }


def get_customer_refunds(
    db: Session,
    customer_id: UUID,
):
    refunds = (
        db.query(
            RefundRequest,
            Order.order_number,
            Order.currency,
        )
        .join(
            Order,
            RefundRequest.order_id == Order.id,
        )
        .filter(
            RefundRequest.customer_id == customer_id
        )
        .order_by(
            RefundRequest.created_at.desc()
        )
        .all()
    )

    return [
        {
            "id": str(refund.id),
            "order_number": order_number,
            "amount": refund.amount,
            "currency": currency,
            "reason": refund.reason,
            "status": refund.status,
            "review_note": refund.review_note,
            "created_at": refund.created_at,
            "reviewed_at": refund.reviewed_at,
        }
        for refund, order_number, currency in refunds
    ]
