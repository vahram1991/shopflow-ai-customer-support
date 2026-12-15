
from uuid import UUID

from app.database.session import SessionLocal
from app.agents.tool_setup import build_tool_registry


db = SessionLocal()

try:
    customer_id = UUID(
        "43ca4610-1bf4-4f6a-afe0-104d2981e30f"
    )

    registry = build_tool_registry(
        db=db,
        customer_id=customer_id,
    )

    result = registry.execute(
        "create_refund_request",
        {
            "order_number": "ORD-1004",
            "amount": "25.00",
            "reason": "Product arrived damaged during delivery.",
        },
    )

    print("REFUND REQUEST RESULT:")
    print(result)

finally:
    db.close()
