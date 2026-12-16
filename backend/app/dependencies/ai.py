from app.core.config import get_settings
from app.services.ai.gemini import GeminiProvider
from app.services.ai.provider import TextGenerationProvider


def get_ai_provider() -> TextGenerationProvider | None:
    settings = get_settings()
    configured_key = settings.gemini_api_key.get_secret_value().strip() if settings.gemini_api_key else ""
    if not configured_key:
        return None
    return GeminiProvider(
        api_key=configured_key,
        model=settings.gemini_model,
        timeout_seconds=settings.gemini_timeout_seconds,
        max_output_tokens=settings.assistant_max_output_tokens,
        thinking_level=settings.gemini_thinking_level,
    )
