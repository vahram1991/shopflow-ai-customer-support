
import re


def extract_order_number(message):
    match = re.search(r"\bORD-\d+\b", message, re.IGNORECASE)
    return match.group(0).upper() if match else None


def extract_refund_amount(message):
    patterns = [
        r"\$\s*(\d+(?:\.\d{1,2})?)",
        r"\bUSD\s*(\d+(?:\.\d{1,2})?)",
        r"\b(\d+(?:\.\d{1,2})?)\s*(?:USD|dollars?)\b",
        r"\bamount\s*[:=]?\s*(\d+(?:\.\d{1,2})?)\b",
    ]

    for pattern in patterns:
        match = re.search(pattern, message, re.IGNORECASE)
        if match:
            return match.group(1)

    return None


def extract_refund_reason(message):
    match = re.search(
        r"\b(?:because|reason\s*(?:is|:)?|since)\s+(.+)$",
        message,
        re.IGNORECASE,
    )

    if not match:
        return None

    reason = match.group(1).strip().rstrip(".!?")
    return reason if len(reason) >= 5 else None


def is_refund_submission(message):
    patterns = [
        r"\brequest(?:ing)?\s+(?:a\s+)?refund\b",
        r"\b(?:i want|i need|i'd like)\s+(?:to\s+)?(?:get\s+)?(?:a\s+)?refund\b",
        r"\bplease\s+refund\b",
        r"\brefund\s+(?:for|of)\b",
        r"\breturn\s+my\s+money\b",
        r"\bmoney\s+back\b",
        r"\bget\s+my\s+money\s+back\b",
    ]

    return any(
        re.search(pattern, message, re.IGNORECASE)
        for pattern in patterns
    )


def is_handoff_request(message):
    keywords = [
        "speak to a human",
        "talk to a human",
        "human agent",
        "live agent",
        "talk to someone",
        "speak to someone",
        "contact support",
        "support agent",
        "escalate this",
        "need a person",
        "human support",
    ]

    return any(keyword in message.lower() for keyword in keywords)


def mock_agent_step(history):
    last_message = history[-1]
    original_message = history[0]["content"]

    if last_message["role"] == "user":
        message = last_message["content"]

        # 1. Human Handoff
        if is_handoff_request(message):
            priority = (
                "urgent"
                if any(
                    word in message.lower()
                    for word in ["urgent", "emergency", "asap"]
                )
                else "medium"
            )

            order_number = extract_order_number(message)

            subject = "Customer support handoff"
            if order_number:
                subject += " - " + order_number

            return {
                "type": "tool_call",
                "tool_name": "create_support_ticket",
                "arguments": {
                    "subject": subject,
                    "description": message,
                    "priority": priority,
                },
            }

        # 2. Explicit Refund Submission
        if is_refund_submission(message):
            order_number = extract_order_number(message)
            amount = extract_refund_amount(message)
            reason = extract_refund_reason(message)

            missing = []

            if not order_number:
                missing.append("order number (e.g. ORD-1004)")

            if not amount:
                missing.append("refund amount (e.g. $25.00)")

            if not reason:
                missing.append(
                    "reason (e.g. because the product arrived damaged)"
                )

            if missing:
                return {
                    "type": "final_answer",
                    "content": (
                        "To submit a refund request, please provide: "
                        + ", ".join(missing)
                        + "."
                    ),
                }

            return {
                "type": "tool_call",
                "tool_name": "check_refund_eligibility",
                "arguments": {
                    "order_number": order_number,
                    "amount": amount,
                },
            }

        # 3. Order Tracking
        order_number = extract_order_number(message)

        if order_number:
            return {
                "type": "tool_call",
                "tool_name": "get_order_status",
                "arguments": {
                    "order_number": order_number,
                },
            }

        # 4. General Questions / Knowledge Base
        return {
            "type": "tool_call",
            "tool_name": "search_knowledge_base",
            "arguments": {
                "query": message,
            },
        }

    if last_message["role"] == "tool":

        # Tool error handling
        if last_message.get("error"):
            tool_name = last_message.get("tool_name")

            if tool_name == "create_refund_request":
                content = (
                    "I could not create your refund request. "
                    "It may already exist or another validation failed. "
                    "Please check your refund history or contact support."
                )
            elif tool_name == "create_support_ticket":
                content = (
                    "I could not create your support ticket. "
                    "Please try again later."
                )
            else:
                content = (
                    "I could not retrieve the requested information. "
                    "Please try again."
                )

            return {
                "type": "final_answer",
                "content": content,
            }

        result = last_message.get("result")
        tool_name = last_message.get("tool_name")

        if result is None:
            return {
                "type": "final_answer",
                "content": "I could not find the requested information.",
            }

        # 5. Refund Eligibility
        if tool_name == "check_refund_eligibility":
            if not result.get("eligible"):
                return {
                    "type": "final_answer",
                    "content": (
                        "Your refund request cannot be submitted. "
                        + result.get("reason", "Eligibility check failed.")
                    ),
                }

            amount = extract_refund_amount(original_message)
            reason = extract_refund_reason(original_message)
            order_number = extract_order_number(original_message)

            if not all([amount, reason, order_number]):
                return {
                    "type": "final_answer",
                    "content": (
                        "I could not collect all refund request details. "
                        "Please try again."
                    ),
                }

            return {
                "type": "tool_call",
                "tool_name": "create_refund_request",
                "arguments": {
                    "order_number": order_number,
                    "amount": amount,
                    "reason": reason,
                },
            }

        # 6. Refund Request Creation
        if tool_name == "create_refund_request":
            return {
                "type": "final_answer",
                "content": (
                    "Your refund request was successfully created.\n"
                    "Order: " + result["order_number"] + "\n"
                    "Amount: " + str(result["amount"]) + " "
                    + result["currency"] + "\n"
                    "Status: " + result["status"] + "\n"
                    "Your request requires human support approval. "
                    "No payment has been processed."
                ),
            }

        # 7. Human Handoff
        if tool_name == "create_support_ticket":
            return {
                "type": "final_answer",
                "content": (
                    "Your request has been forwarded to our support team.\n"
                    "Ticket ID: " + result["id"] + "\n"
                    "Subject: " + result["subject"] + "\n"
                    "Status: " + result["status"] + "\n"
                    "Priority: " + result["priority"]
                ),
            }

        # 8. Order Status
        if tool_name == "get_order_status":
            if result["status"] != "delivered":
                return {
                    "type": "final_answer",
                    "content": (
                        "Your order "
                        + result["order_number"]
                        + " is currently "
                        + result["status"]
                        + "."
                    ),
                }

            return {
                "type": "tool_call",
                "tool_name": "search_knowledge_base",
                "arguments": {
                    "query": "return refund policy",
                },
            }

        # 9. Knowledge Base Result
        if tool_name == "search_knowledge_base":
            if not result:
                return {
                    "type": "final_answer",
                    "content": (
                        "I could not find relevant information "
                        "in our knowledge base. Please contact "
                        "our support team for further assistance."
                    ),
                }

            best_match = result[0]

            return {
                "type": "final_answer",
                "content": (
                    best_match.get("title", "Information")
                    + "\n"
                    + best_match["content"]
                ),
            }

    return {
        "type": "final_answer",
        "content": "I could not process your request.",
    }
