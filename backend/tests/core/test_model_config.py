
import pytest

from app.core.model_config import (
    DEFAULT_MODELS,
    SUPPORTED_PROVIDERS,
    get_default_model,
)


@pytest.mark.parametrize(
    "provider",
    ["openai", "gemini", "anthropic", "groq"],
)
def test_default_model_exists(provider):
    model = get_default_model(provider)

    assert isinstance(model, str)
    assert model.strip()


def test_supported_providers():
    assert set(SUPPORTED_PROVIDERS) == {
        "openai",
        "gemini",
        "anthropic",
        "groq",
    }


def test_unsupported_provider():
    with pytest.raises(ValueError):
        get_default_model("unknown")


def test_provider_names_are_case_insensitive():
    assert (
        get_default_model("GEMINI")
        == get_default_model("gemini")
    )
