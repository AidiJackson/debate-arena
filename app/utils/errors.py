"""
Custom exception classes for the application.
"""


class DebateArenaException(Exception):
    """Base exception for all Debate Arena errors."""

    pass


class LLMProviderError(DebateArenaException):
    """Raised when LLM provider encounters an error."""

    pass


class LLMResponseParsingError(DebateArenaException):
    """Raised when LLM response cannot be parsed."""

    pass


class DebateEngineError(DebateArenaException):
    """Raised when debate engine encounters an error."""

    pass


class DebateNotFoundError(DebateArenaException):
    """Raised when a debate session is not found."""

    pass
