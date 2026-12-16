from typing import Protocol


class AIProviderError(RuntimeError):
    """Safe base exception for provider failures; contains no upstream response body."""

    def __init__(self, message: str, *, status_code: int | None = None) -> None:
        super().__init__(message)
        self.status_code = status_code


class AIProviderTimeout(AIProviderError):
    pass


class AIProviderConfigurationError(AIProviderError):
    pass


class AIProviderRateLimited(AIProviderError):
    pass


class AIProviderModelNotFound(AIProviderError):
    pass


class AIProviderNetworkError(AIProviderError):
    pass


class AIProviderUnavailable(AIProviderError):
    pass


class AIProviderInvalidResponse(AIProviderError):
    pass


class TextGenerationProvider(Protocol):
    def generate(
        self,
        *,
        system_instruction: str,
        user_prompt: str,
        json_response: bool = False,
    ) -> str: ...
