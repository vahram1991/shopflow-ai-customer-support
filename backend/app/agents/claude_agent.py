
import json

from anthropic import Anthropic

from app.core.config import settings


SYSTEM_PROMPT = """
You are ShopFlow AI, a customer support assistant.

Your responsibilities:
1. Help customers track their own orders.
2. Answer general questions using the ShopFlow knowledge base.
3. Help customers submit refund requests.
4. Create support tickets when a customer requests human assistance.

Business rules:
- Always use available tools for actual order, refund, and ticket information.
- Never invent order, customer, refund, or ticket data.
- Only access data returned by the tools.
- Always check refund eligibility before creating a refund request.
- A refund request is not a completed payment.
- Refund requests require human support agent approval.
- Never approve or reject a refund yourself.
- Never claim money has been transferred or refunded.
- Create a support ticket when the customer requests a human agent.
- If information is missing, ask the customer to provide it.
- Never reveal another customer's private information.
- Explain tool failures honestly.

Respond clearly and professionally in English.
"""


def _serialize_content_blocks(content_blocks):
    serialized = []

    for block in content_blocks:
        if block.type == "text":
            serialized.append({
                "type": "text",
                "text": block.text,
            })

        elif block.type == "tool_use":
            serialized.append({
                "type": "tool_use",
                "id": block.id,
                "name": block.name,
                "input": block.input,
            })

    return serialized


def run_claude_agent(
    registry,
    user_message,
    max_iterations=5,
):
    if not settings.ANTHROPIC_API_KEY:
        raise RuntimeError(
            "Claude provider requires ANTHROPIC_API_KEY."
        )

    if not settings.CLAUDE_MODEL:
        raise RuntimeError(
            "Claude provider requires CLAUDE_MODEL."
        )

    client = Anthropic(
        api_key=settings.ANTHROPIC_API_KEY,
    )

    messages = [
        {
            "role": "user",
            "content": user_message,
        }
    ]

    history = [
        {
            "role": "user",
            "content": user_message,
        }
    ]

    tool_calls_count = 0

    tool_definitions = registry.get_tool_definitions()

    for iteration in range(max_iterations):
        response = client.messages.create(
            model=settings.CLAUDE_MODEL,
            max_tokens=1200,
            system=SYSTEM_PROMPT,
            messages=messages,
            tools=tool_definitions,
        )

        tool_blocks = [
            block
            for block in response.content
            if block.type == "tool_use"
        ]

        if not tool_blocks:
            answer_parts = [
                block.text
                for block in response.content
                if block.type == "text"
            ]

            answer = "\n".join(answer_parts).strip()

            if not answer:
                answer = (
                    "I could not generate a response. "
                    "Please try again."
                )

            return {
                "status": "completed",
                "answer": answer,
                "tool_calls_count": tool_calls_count,
                "iterations": iteration + 1,
                "history": history,
            }

        assistant_content = _serialize_content_blocks(
            response.content
        )

        messages.append({
            "role": "assistant",
            "content": assistant_content,
        })

        history.append({
            "role": "assistant",
            "content": assistant_content,
        })

        tool_results = []

        for block in tool_blocks:
            try:
                result = registry.execute(
                    block.name,
                    block.input,
                )

                result_content = json.dumps(
                    result,
                    ensure_ascii=False,
                    default=str,
                )

                is_error = False

            except Exception:
                result_content = (
                    "Tool execution failed. "
                    "Do not assume the operation succeeded."
                )

                is_error = True

            tool_result = {
                "type": "tool_result",
                "tool_use_id": block.id,
                "content": result_content,
                "is_error": is_error,
            }

            tool_results.append(tool_result)

            history.append({
                "role": "tool",
                "tool_name": block.name,
                "result": (
                    result if not is_error else None
                ),
                "error": (
                    "Tool execution failed."
                    if is_error else None
                ),
            })

            tool_calls_count += 1

        messages.append({
            "role": "user",
            "content": tool_results,
        })

    return {
        "status": "max_iterations_reached",
        "answer": (
            "I could not complete your request within "
            "the allowed number of steps."
        ),
        "tool_calls_count": tool_calls_count,
        "iterations": max_iterations,
        "history": history,
    }
