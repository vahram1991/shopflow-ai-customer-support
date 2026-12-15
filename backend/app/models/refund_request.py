
import uuid
from typing import Optional

from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    String,
    Text,
    DateTime,
    Numeric,
    ForeignKey,
    CheckConstraint,
    Index,
    text,
    func,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.database.session import Base


class RefundRequest(Base):
    __tablename__ = "refund_requests"

    __table_args__ = (
    CheckConstraint(
        "status IN ('pending_approval', 'approved', 'rejected')",
        name="check_refund_status",
    ),
    CheckConstraint(
        "amount > 0",
        name="check_refund_amount_positive",
    ),
    Index(
        "idx_one_pending_refund_per_order",
        "order_id",
        unique=True,
        postgresql_where=text("status = 'pending_approval'"),
    ),
)

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    customer_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("customers.id"),
        nullable=False,
        index=True,
    )

    order_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("orders.id"),
        nullable=False,
        index=True,
    )

    amount: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
    )

    reason: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="pending_approval",
        server_default="pending_approval",
    )

    reviewed_by: Mapped[Optional[str]] = mapped_column(
    String(150),
    nullable=True,
    )

    review_note: Mapped[Optional[str]] = mapped_column(
    Text,
    nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    reviewed_at: Mapped[Optional[datetime]] = mapped_column(
    DateTime(timezone=True),
    nullable=True,
    )
