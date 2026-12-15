
from app.agents.tool_registry import ToolRegistry
from app.agents.tool_loop import run_agent_loop


registry = ToolRegistry()


def infinite_tool_agent(history):
    return {
        "type": "tool_call",
        "tool_name": "non_existing_tool",
        "arguments": {},
    }


result = run_agent_loop(
    registry=registry,
    agent_step=infinite_tool_agent,
    user_message="Keep executing tools",
    max_iterations=3,
)

assert result["status"] == "max_iterations_reached"
assert result["tool_calls_count"] == 3
assert result["iterations"] == 3
assert len(result["history"]) == 4

tool_errors = [
    item for item in result["history"]
    if item["role"] == "tool" and item.get("error")
]

assert len(tool_errors) == 3

print("PASS: Unknown tool errors handled safely.")
print("PASS: Agent loop stopped after 3 iterations.")
print("PASS: Infinite tool calls prevented.")
print("ALL AGENT LOOP TESTS PASSED!")
