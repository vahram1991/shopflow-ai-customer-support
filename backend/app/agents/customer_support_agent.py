
from app.services.knowledge_service import search_knowledge_base


def detect_intent(message: str) -> str:
    text = message.lower()

    if any(word in text for word in [
        "refund", "return", "money back"
    ]):
        return "refund_request"

    if any(word in text for word in [
        "order", "delivery", "shipping", "track"
    ]):
        return "order_tracking"

    if any(word in text for word in [
        "human", "support agent", "representative"
    ]):
        return "human_handoff"

    return "general_question"


def run_agent(message: str) -> dict:
    intent = detect_intent(message)

    if intent == "general_question":
        results = search_knowledge_base(message)

        return {
            "intent": intent,
            "results": results,
            "message": (
                results[0]["content"]
                if results
                else "I could not find relevant information. "
                     "Please contact our support team."
            ),
        }

    return {
        "intent": intent,
        "message": (
            "Your request requires the "
            + intent.replace("_", " ")
            + " workflow."
        ),
    }
