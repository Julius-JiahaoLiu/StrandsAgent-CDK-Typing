from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, AsyncGenerator, Awaitable, Callable, Literal, Protocol, Union

from typing_extensions import TypedDict

from .media import DocumentContent, ImageContent

if TYPE_CHECKING:
    from .. import Agent

JSONSchema = dict

class ToolSpec(TypedDict):
    description: str
    inputSchema: JSONSchema
    name: str

class Tool(TypedDict):
    toolSpec: ToolSpec

class ToolUse(TypedDict):
    input: Any
    name: str
    toolUseId: str

class ToolResultContent(TypedDict, total=False):
    document: DocumentContent
    image: ImageContent
    json: Any
    text: str

# Status of tool execution result
ToolResultStatus = Literal["success", "error"]

class ToolResult(TypedDict):
    content: list[ToolResultContent]
    status: ToolResultStatus
    toolUseId: str

class ToolChoiceAuto(TypedDict):
    pass

class ToolChoiceAny(TypedDict):
    pass

class ToolChoiceTool(TypedDict):
    name: str

ToolChoice = Union[dict[Literal["auto"], ToolChoiceAuto],
                   dict[Literal["any"], ToolChoiceAny],
                   dict[Literal["tool"], ToolChoiceTool]]

# Async interator that yields Any but doesn't return anything on completion.
ToolGenerator = AsyncGenerator[Any, None]

""" Async function or method with signature that 
takes one argument of type ToolUse, return an AsyncGenerator yielding dict[str, Any].
Example: async def run_my_tool(u: ToolUse) -> AsyncGenerator[dict[str, Any], None]:
    yield {"result": "success", "tool_use_id": u.toolUseId}
Then: async for result in run_my_tool(tool_use_instance):
    print(result)
"""
RunToolHandler = Callable[[ToolUse], AsyncGenerator[dict[str, Any], None]]

@dataclass
class ToolContext:
    """Context object containing framework-specific data for decorated tools.
    Provide access to framework-level information that may be useful for tool implementation."""
    tool_use: ToolUse
    agent: "Agent"
    invocation_state: dict[str, Any]

class ToolConfig(TypedDict):
    tools: list[Tool]
    toolChoice: ToolChoice

class ToolFunc(Protocol):
    __name__: str
    def __call__(self, *args: Any, **kwargs: Any) -> Union[ToolResult, Awaitable[ToolResult]]:
        ...

