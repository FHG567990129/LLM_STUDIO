from app.core.config import settings

def test_app_name():
    assert settings.app_name == "LLM Studio"

def test_environment():
    assert settings.environment == "development"

def test_provider_settings_can_be_empty():
        assert settings.openai_api_key is None or isinstance(
        settings.openai_api_key, str
    )