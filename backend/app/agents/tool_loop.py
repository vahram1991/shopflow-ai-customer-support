
from typing import Callable, Dict, Any, List

from app.agents.tool_registry import ToolRegistry


def run_agent_loop(
    registry: ToolRegistry,
    agent_step: Callable,
    user_message: str,
    max_iterations: int = 5,
) -> Dict[str, Any]:

    history: List[Dict[str, Any]] = [
        {
            "role": "user",
            "content": user_message,
        }
    ]

    tool_calls_count = 0

    for iteration in range(max_iterations):

        decision = agent_step(history)

        if decision["type"] == "final_answer":
            return {
                "status": "completed",
                "answer": decision["content"],
                "tool_calls_count": tool_calls_count,
                "iterations": iteration + 1,
                "history": history,
            }

        if decision["type"] == "tool_call":
            tool_name = decision["tool_name"]
            arguments = decision["arguments"]

            try:
                result = registry.execute(
                    tool_name,
                    arguments,
                )

                history.append({
                    "role": "tool",
                    "tool_name": tool_name,
                    "result": result,
                })

            except Exception as error:
                history.append({
                    "role": "tool",
                    "tool_name": tool_name,
                    "error": "Tool execution failed.",
                    "error_type": type(error).__name__,
                })

            tool_calls_count += 1
            continue

        raise ValueError("Unknown agent decision type")

    return {
        "status": "max_iterations_reached",
        "answer": "I could not complete the request within the allowed steps.",
        "tool_calls_count": tool_calls_count,
        "iterations": max_iterations,
        "history": history,
    }
