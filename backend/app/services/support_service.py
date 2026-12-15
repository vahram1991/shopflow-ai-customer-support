
from typing import Optional
from uuid import UUID

from sqlalchemy.orm import Session

from app.models.support_ticket import SupportTicket
from app.models.audit_event import AuditEvent


ALLOWED_PRIORITIES = {"low", "medium", "high", "urgent"}


def create_support_ticket(
    db: Session,
    customer_id: UUID,
    subject: str,
    description: str,
    priority: str = "medium",
    conversation_id: Optional[UUID] = None,
):
    subject = subject.strip()
    description = description.strip()
    priority = priority.lower().strip()

    if len(subject) < 5:
        raise ValueError("Ticket subject must contain at least 5 characters.")

    if not description:
        raise ValueError("Ticket description is required.")

    if priority not in ALLOWED_PRIORITIES:
        raise ValueError("Invalid ticket priority.")

    ticket = SupportTicket(
        customer_id=customer_id,
        conversation_id=conversation_id,
        subject=subject,
        description=description,
        priority=priority,
        status="open",
    )

    try:
        db.add(ticket)
        db.flush()

        audit_event = AuditEvent(
            actor_type="customer",
            actor_id=str(customer_id),
            action="support_ticket.created",
            resource_type="support_ticket",
            resource_id=str(ticket.id),
            status="success",
            details={
                "subject": subject,
                "priority": priority,
            },
        )

        db.add(audit_event)
        db.commit()
        db.refresh(ticket)

    except Exception:
        db.rollback()
        raise

    return {
        "id": str(ticket.id),
        "subject": ticket.subject,
        "description": ticket.description,
        "status": ticket.status,
        "priority": ticket.priority,
        "created_at": ticket.created_at.isoformat(),
    }


from app.models.customer import Customer


def get_support_tickets(db: Session):
    tickets = (
        db.query(SupportTicket, Customer.email)
        .join(Customer, SupportTicket.customer_id == Customer.id)
        .order_by(SupportTicket.created_at.desc())
        .all()
    )

    return [
        {
            "id": str(ticket.id),
            "customer_email": customer_email,
            "subject": ticket.subject,
            "description": ticket.description,
            "status": ticket.status,
            "priority": ticket.priority,
            "assigned_to": ticket.assigned_to,
            "created_at": ticket.created_at.isoformat(),
        }
        for ticket, customer_email in tickets
    ]
