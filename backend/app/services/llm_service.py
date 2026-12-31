from app.schemas.llm_request import LLMRequest
from app.core.request_validator import validate_llm_request
from app.providers.factory import ProviderFactory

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