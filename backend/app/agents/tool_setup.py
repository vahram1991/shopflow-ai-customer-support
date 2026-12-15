
from uuid import UUID
from decimal import Decimal
from sqlalchemy.orm import Session

from app.agents.tool_registry import ToolRegistry
from app.services.order_service import get_order_status
from app.services.knowledge_service import search_knowledge_base
from app.services.support_service import create_support_ticket as create_ticket
from app.services.refund_service import (
    check_refund_eligibility,
    create_refund_request,
)


def build_tool_registry(
    db: Session,
    customer_id: UUID,
) -> ToolRegistry:

    registry = ToolRegistry()

    def order_status_tool(order_number: str):
        return get_order_status(
            db=db,
            customer_id=customer_id,
            order_number=order_number,
        )

    def knowledge_search_tool(query: str):
        return search_knowledge_base(query=query)

    def refund_eligibility_tool(
        order_number: str,
        amount: str,
    ):
        return check_refund_eligibility(
            db=db,
            customer_id=customer_id,
            order_number=order_number,
            amount=Decimal(amount),
        )

    def create_refund_tool(
        order_number: str,
        amount: str,
        reason: str,
    ):
        return create_refund_request(
            db=db,
            customer_id=customer_id,
            order_number=order_number,
            amount=Decimal(amount),
            reason=reason,
        )

    def create_support_ticket_tool(
        subject: str,
        description: str,
        priority: str = "medium",
    ):
        return create_ticket(
            db=db,
            customer_id=customer_id,
            subject=subject,
            description=description,
            priority=priority,
        )

    registry.register(
        name="get_order_status",
        function=order_status_tool,
        description=(
            "Retrieve the status and details of an order belonging "
            "to the authenticated customer."
        ),
        input_schema={
            "type": "object",
            "properties": {
                "order_number": {
                    "type": "string",
                    "description": "Order number, for example ORD-1004."
                }
            },
            "required": ["order_number"],
        },
    )

    registry.register(
        name="search_knowledge_base",
        function=knowledge_search_tool,
        description=(
            "Search the ShopFlow knowledge base for shipping, returns, "
            "refund policies, payments, and general customer questions."
        ),
        input_schema={
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Customer question or search query."
                }
            },
            "required": ["query"],
        },
    )

    registry.register(
        name="check_refund_eligibility",
        function=refund_eligibility_tool,
        description=(
            "Check whether the authenticated customer can request a refund. "
            "Always call this before creating a refund request. "
            "Only delivered orders are eligible."
        ),
        input_schema={
            "type": "object",
            "properties": {
                "order_number": {
                    "type": "string",
                    "description": "Order number belonging to the customer."
                },
                "amount": {
                    "type": "string",
                    "description": "Requested refund amount as a decimal string, for example 25.00."
                }
            },
            "required": ["order_number", "amount"],
        },
    )

    registry.register(
        name="create_refund_request",
        function=create_refund_tool,
        description=(
            "Create a refund request after eligibility has been confirmed. "
            "The request remains pending_approval until a human support "
            "agent reviews it. Never claim that a payment has been processed."
        ),
        input_schema={
            "type": "object",
            "properties": {
                "order_number": {
                    "type": "string",
                    "description": "Eligible order number."
                },
                "amount": {
                    "type": "string",
                    "description": "Refund amount as a decimal string."
                },
                "reason": {
                    "type": "string",
                    "description": "Customer's reason for requesting a refund."
                }
            },
            "required": ["order_number", "amount", "reason"],
        },
    )

    registry.register(
        name="create_support_ticket",
        function=create_support_ticket_tool,
        description=(
            "Create a support ticket when the customer requests a human "
            "agent or when the issue requires human assistance."
        ),
        input_schema={
            "type": "object",
            "properties": {
                "subject": {
                    "type": "string",
                    "description": "Short support ticket subject."
                },
                "description": {
                    "type": "string",
                    "description": "Customer's issue and request."
                },
                "priority": {
                    "type": "string",
                    "enum": ["low", "medium", "high", "urgent"],
                    "description": "Ticket priority. Defaults to medium."
                }
            },
            "required": ["subject", "description"],
        },
    )

    return registry
