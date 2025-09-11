"""Execption-related type definition for SDK"""
from typing import Any

class EventLoopException(Exception):
    def __init__(self, original_exception: Exception, request_state: Any = None) -> None:
        """
        Args:
            original_exception: The original exception that caused the event loop error.
            request_state: The state of the request when the error occurred.
        """
        self.original_exception = original_exception
        self.request_state = request_state
        super().__init__(f"Event loop error: {original_exception})")

class MaxTokenReachedException(Exception):
    def __init__(self, message: str):
        super().__init__(message)

class ContextWindowOverflowException(Exception):
    """Exception accurs when the combined length of the conversation history and current message is too large for the model to process."""
    pass # Place holder for future implementation

class MCPClientInitializationError(Exception):
    """Raised when the MCP server fails to initialize properly."""
    pass 

class ModelThrottledException(Exception):
    """Raised when the model is throttled by the service.
    Services is throttling requests from the client."""
    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)

    pass # Place holder for future implementation

class SessionException(Exception):
    pass 