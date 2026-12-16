import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.dependencies.ai import get_ai_provider
from app.dependencies.assistant_limits import enforce_user_assistant_rate_limit
from app.dependencies.auth import CurrentUser
from app.schemas.part4 import AssistantReply, AssistantReplyEnvelope, ChatRequest
from app.services.ai.provider import (
    AIProviderConfigurationError,
    AIProviderInvalidResponse,
    AIProviderModelNotFound,
    AIProviderNetworkError,
    AIProviderRateLimited,
    AIProviderTimeout,
    AIProviderUnavailable,
    TextGenerationProvider,
)
from app.services.assistant import answer_question

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/assistant", tags=["AI business assistant"])


@router.post(
    "/chat",
    response_model=AssistantReplyEnvelope,
    summary="Ask the business assistant",
    dependencies=[Depends(enforce_user_assistant_rate_limit)],
)
def chat(
    request: ChatRequest,
    user: CurrentUser,
    db: Session = Depends(get_db),
    provider: TextGenerationProvider | None = Depends(get_ai_provider),
) -> dict[str, object]:
    if provider is None:
        raise HTTPException(status_code=503, detail="AI assistant is not configured")
    try:
        language = request.language or user.preferred_language
        reply: AssistantReply = answer_question(request=request, language=language, db=db, provider=provider)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except AIProviderTimeout as exc:
        logger.warning("Assistant request failure category=provider_timeout http_status=%s", exc.status_code or "none")
        raise HTTPException(status_code=504, detail="AI provider timed out; try again shortly") from exc
    except AIProviderConfigurationError as exc:
        raise HTTPException(status_code=503, detail="AI provider credentials are invalid") from exc
    except AIProviderRateLimited as exc:
        raise HTTPException(status_code=429, detail="AI provider rate limit reached; try again shortly") from exc
    except AIProviderModelNotFound as exc:
        raise HTTPException(status_code=503, detail="Configured AI model is unavailable") from exc
    except AIProviderNetworkError as exc:
        raise HTTPException(status_code=503, detail="AI provider could not be reached") from exc
    except AIProviderInvalidResponse as exc:
        raise HTTPException(status_code=502, detail="AI provider returned an invalid response") from exc
    except AIProviderUnavailable as exc:
        raise HTTPException(status_code=503, detail="AI provider is temporarily unavailable") from exc
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=503, detail="Assistant context is temporarily unavailable") from exc
    except Exception as exc:
        logger.error("Assistant request failed: %s", type(exc).__name__)
        raise HTTPException(status_code=502, detail="Assistant could not complete this request") from exc
    return {"success": True, "data": reply}
