from typing import Literal
from typing_extensions import Required, TypedDict 

class Usage(TypedDict, total=False):
    inputTokens: Required[int]
    outputTokens: Required[int]
    totalTokens: Required[int]
    cacheReadInputTokens: int
    cacheWriteOutputTokens: int

class Metrics(TypedDict):
    """Performance metrics for model interactions.
    Attributes:
        latencyMs: Latency of interactions in milliseconds.
    """
    latencyMs: int

StopReason = Literal["content_filtered", "end_turn", "guardrail_intervened", "max_tokens", "stop_sequence", "tool_use"]
"""
content_filtered: content was filtered due to the policy reason.
end_turn: normal completion.
guardrail_intervened: Guardrail system intervened.
max_tokens: maximum token limit reached.
stop_sequence: stop sequence encountered.
tool_use: LLM request to use a tool.
"""