
from app.database.session import SessionLocal
from app.models.customer import Customer
from app.agents.tool_setup import build_tool_registry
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

        print("===== REGISTERED TOOLS =====")

        definitions = registry.get_tool_definitions()

        for tool in definitions:
            print("\nTool:", tool["name"])
            print("Description:", tool["description"])
            print("Required fields:", tool["input_schema"].get("required", []))

        assert len(definitions) == 5
        assert len(registry.list_tools()) == 5

        print("\n===== MOCK AGENT REGRESSION TESTS =====")

        cases = [
            (
                "What is your refund policy?",
                "search_knowledge_base",
            ),
            (
                "I want to request a refund for ORD-1004 "
                "for $25.00 because the product arrived damaged.",
                "check_refund_eligibility",
            ),
            (
                "I need to speak to a human agent.",
                "create_support_ticket",
            ),
            (
                "Where is my order ORD-1004?",
                "get_order_status",
            ),
        ]

        for message, expected_tool in cases:
            decision = mock_agent_step([
                {
                    "role": "user",
                    "content": message,
                }
            ])

            actual_tool = decision.get("tool_name")

            assert actual_tool == expected_tool, (
                message + ": expected " + expected_tool
                + ", got " + str(actual_tool)
            )

            print("PASS:", expected_tool)

        print("\nALL TESTS PASSED")

    finally:
        db.close()


if __name__ == "__main__":
    main()
