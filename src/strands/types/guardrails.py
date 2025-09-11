from typing import Dict, List, Optional, Literal

from typing_extensions import TypedDict 

class GuardrailConfig(TypedDict, total=False):
    guardrailIdentifier: str
    guardrailVersion: str
    streamProcessingMode: Optional[Literal["async", "sync"]]
    trace: Literal["enabled", "disabled"]

class Topic(TypedDict):
    action: Literal["BLOCKED"]
    name: str
    type: Literal["DENY"]

class TopicPolicy(TypedDict):
    topics: List[Topic]

 
class ContentFilter(TypedDict):
    action: Literal["BLOCKED"]
    confidence: Literal["NONE", "LOW", "MEDIUM", "HIGH"]
    type: Literal["INSULTS", "HATE", "SEXUAL", "VIOLENCE", "MISCONDUCT", "PROMPT_ATTACK"]

class ContentPolicy(TypedDict):
    filters: List[ContentFilter]


class GuardrailAssessment(TypedDict):
    contentPolicy: ContentPolicy
    topicPolicy: TopicPolicy

class GuardrailTrace(TypedDict):
    inputAssessment: Dict[str, GuardrailAssessment]
    outputAssessment: Dict[str, List[GuardrailAssessment]]
    modelOutput: List[str]

class Trace(TypedDict):
    """Trace information from guardrail processing."""
    guardrail: GuardrailTrace
