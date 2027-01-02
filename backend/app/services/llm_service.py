
from sqlalchemy.orm import Session

from app.schemas.llm_request import LLMRequest
from app.core.request_validator import validate_llm_request
from app.providers.factory import ProviderFactory
from app.services.api_key_services import get_decrypted_api_key


def generate_llm_response(
    request: LLMRequest,
    api_key: str,
):

    validated_request = validate_llm_request(request)

    provider = ProviderFactory.create_provider(
        provider=validated_request.provider,
        api_key=api_key,
        model=validated_request.model,
    )

    response = provider.generate(
        prompt=validated_request.prompt,
        temperature=validated_request.temperature,
        max_output_tokens=validated_request.max_output_tokens,
    )

    return response


def generate_user_llm_response(
    db: Session,
    user_id: int,
    request: LLMRequest,
):

    api_key = get_decrypted_api_key(
        db=db,
        user_id=user_id,
        provider=request.provider,
    )

    if api_key is None:
        raise ValueError(
            f"No API key configured for provider '{request.provider}'."
        )

    return generate_llm_response(
        request=request,
        api_key=api_key,
    )
