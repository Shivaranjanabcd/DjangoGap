class AIServiceError(Exception):
    """Base exception for AI operations."""


class AIConfigurationError(AIServiceError):
    """Invalid AI provider or configuration."""


class AIProviderError(AIServiceError):
    """LLM provider failed to generate a response."""


class AIContextLimitError(AIServiceError):
    """Input exceeds the configured context budget."""


class AIInvalidResponseError(AIServiceError):
    """LLM returned an invalid or empty response."""
    
class AIStructuredOutputError(AIInvalidResponseError):
    """AI returned invalid structured information."""