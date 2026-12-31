from abc import ABC, abstractmethod

from app.schemas.llm_response import LLMResponse

class BaseLLMProvider(ABC):
    provider_name: str = "unknown"
    def __init__(self, api_key: str, model: str):
        if not api_key or not api_key.strip():
            raise ValueError(
               f"API key is missing for {self.provider_name}."
            )

        if not model or not model.strip():
           raise ValueError(
             f"Model name is missing for {self.provider_name}."
            )

        self.api_key = api_key
        self.model = model


    @abstractmethod
    def generate(
       self,
       prompt: str,
       temperature: float = 0.7,
       max_output_tokens: int = 1000,
    ) -> LLMResponse:
        pass