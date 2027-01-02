
import logging
import time

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import User
from app.dependencies.auth import get_current_user
from app.schemas.llm_request import LLMRequest
from app.schemas.llm_response import LLMResponse
from app.services.llm_service import generate_user_llm_response
from app.services.usage_service import record_usage

from app.providers.exceptions import (
    ProviderError,
    ProviderAuthenticationError,
    ProviderRateLimitError,
    ProviderQuotaError,
    ProviderTimeoutError,
    ProviderModelError,
    ProviderUnavailableError,
    ProviderRequestError,
)

logger = logging.getLogger(__name__)

router = APIRouter()


PROVIDER_ERROR_STATUS_CODES = {
    ProviderAuthenticationError: status.HTTP_502_BAD_GATEWAY,
    ProviderRateLimitError: status.HTTP_429_TOO_MANY_REQUESTS,
    ProviderQuotaError: status.HTTP_402_PAYMENT_REQUIRED,
    ProviderTimeoutError: status.HTTP_504_GATEWAY_TIMEOUT,
    ProviderModelError: status.HTTP_400_BAD_REQUEST,
    ProviderUnavailableError: status.HTTP_503_SERVICE_UNAVAILABLE,
    ProviderRequestError: status.HTTP_400_BAD_REQUEST,
}

PROVIDER_PUBLIC_MESSAGES = {
    ProviderAuthenticationError:
        "Provider authentication failed. Check your API key and permissions.",
    ProviderRateLimitError:
        "Provider rate limit exceeded. Please try again later.",
    ProviderQuotaError:
        "Provider usage quota or billing limit reached.",
    ProviderTimeoutError:
        "The AI provider request timed out.",
    ProviderModelError:
        "The selected model is unavailable or unsupported.",
    ProviderUnavailableError:
        "The AI provider is temporarily unavailable.",
    ProviderRequestError:
        "The provider rejected the request.",
}


def save_usage_safely(db: Session, **usage_data):
    """
    Save usage without allowing a database logging failure
    to hide the original LLM result or provider error.
    """
    try:
        record_usage(db=db, **usage_data)

    except Exception:
        db.rollback()

        logger.exception(
            "Failed to save LLM usage information."
        )


@router.post("/generate", response_model=LLMResponse)
def generate_llm(
    request: LLMRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    start_time = time.perf_counter()

    try:
        response = generate_user_llm_response(
            db=db,
            user_id=current_user.id,
            request=request,
        )

        latency_ms = (
            time.perf_counter() - start_time
        ) * 1000

        save_usage_safely(
            db,
            user_id=current_user.id,
            provider=response.provider,
            model=response.model,
            input_tokens=response.input_tokens,
            output_tokens=response.output_tokens,
            total_tokens=response.total_tokens,
            latency_ms=latency_ms,
            status="success",
        )

        return response

    except ProviderError as exc:
        latency_ms = (
            time.perf_counter() - start_time
        ) * 1000

        logger.warning(
            "LLM provider request failed. Provider=%s ErrorType=%s",
            exc.provider,
            type(exc).__name__,
        )

        save_usage_safely(
            db,
            user_id=current_user.id,
            provider=request.provider,
            model=request.model or "unknown",
            latency_ms=latency_ms,
            status="failure",
            error_type=type(exc).__name__,
        )

        error_status = PROVIDER_ERROR_STATUS_CODES.get(
            type(exc),
            status.HTTP_502_BAD_GATEWAY,
        )

        raise HTTPException(
            status_code=error_status,
            detail=PROVIDER_PUBLIC_MESSAGES.get(
                type(exc),
                "An error occurred while communicating with the AI provider.",
            ),
        ) from None

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from None
