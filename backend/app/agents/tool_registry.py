
from typing import Callable, Dict, Any, List


class ToolRegistry:
    def __init__(self):
        self._tools: Dict[str, Callable] = {}
        self._definitions: Dict[str, Dict[str, Any]] = {}

    def register(
        self,
        name: str,
        function: Callable,
        description: str = "",
        input_schema: Dict[str, Any] = None,
    ):
        if name in self._tools:
            raise ValueError("Tool already registered: " + name)

        if input_schema is None:
            input_schema = {
                "type": "object",
                "properties": {},
            }

        self._tools[name] = function

        self._definitions[name] = {
            "name": name,
            "description": description,
            "input_schema": input_schema,
        }

    def execute(
        self,
        name: str,
        arguments: Dict[str, Any],
    ):
        tool = self._tools.get(name)

        if tool is None:
            raise ValueError("Unknown tool: " + name)

        return tool(**arguments)

    def list_tools(self):
        return list(self._tools.keys())

    def get_tool_definitions(self) -> List[Dict[str, Any]]:
        return list(self._definitions.values())


tool_registry = ToolRegistry()
