
from app.database.session import SessionLocal
from app.models.customer import Customer
from app.models.order import Order
from app.models.refund_request import RefundRequest
from app.agents.tool_setup import build_tool_registry
from app.agents.tool_loop import run_agent_loop
from app.agents.mock_agent import mock_agent_step


def main():
    db = SessionLocal()

    try:
        customer = (
            db.query(Customer)
            .filter(Customer.email == "alice@example.com")
            .first()
        )

        if customer is None:
            raise ValueError("Test customer not found.")

        registry = build_tool_registry(
            db=db,
            customer_id=customer.id,
        )

        print("REGISTERED TOOLS:")
        print(registry.list_tools())

        print("\n===== REFUND WORKFLOW =====")

        delivered_orders = (
            db.query(Order)
            .filter(
                Order.customer_id == customer.id,
                Order.status == "delivered",
            )
            .order_by(Order.order_number.asc())
            .all()
        )

        eligible_order = None

        for order in delivered_orders:
            pending = (
                db.query(RefundRequest)
                .filter(
                    RefundRequest.order_id == order.id,
                    RefundRequest.status == "pending_approval",
                )
                .first()
            )

            if pending is None:
                eligible_order = order
                break

        if eligible_order:
            refund_message = (
                "Please request a refund for "
                + eligible_order.order_number
                + " for $10.00 because the item was damaged."
            )

            refund_result = run_agent_loop(
                registry=registry,
                agent_step=mock_agent_step,
                user_message=refund_message,
            )

            print("Status:", refund_result["status"])
            print("Answer:", refund_result["answer"])
            print("Tool calls:", refund_result["tool_calls_count"])
            print(
                "Executed tools:",
                [
                    item["tool_name"]
                    for item in refund_result["history"]
                    if item["role"] == "tool"
                ],
            )
        else:
            print("SKIPPED: No delivered order without a pending refund.")

        print("\n===== HUMAN HANDOFF WORKFLOW =====")

        handoff_result = run_agent_loop(
            registry=registry,
            agent_step=mock_agent_step,
            user_message=(
                "I need to speak to a human agent "
                "about my account."
            ),
        )

        print("Status:", handoff_result["status"])
        print("Answer:", handoff_result["answer"])
        print("Tool calls:", handoff_result["tool_calls_count"])

        print(
            "Executed tools:",
            [
                item["tool_name"]
                for item in handoff_result["history"]
                if item["role"] == "tool"
            ],
        )

        print("\nAGENT WORKFLOW TEST COMPLETED")

    finally:
        db.close()


if __name__ == "__main__":
    main()
