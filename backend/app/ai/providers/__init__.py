"""Reach a language model, without tying the rest of the code to one company."""

from app.ai.providers.base import LanguageModel
from app.ai.providers.claude import Claude
from app.ai.providers.fake import FakeModel
from app.core.config import Settings


def create_model(settings: Settings) -> LanguageModel | None:
    """Return the model of the settings, or nothing without a key."""
    key = settings.anthropic_api_key.get_secret_value()
    if not key:
        return None
    return FakeModel() if key == "fake" else Claude(key, settings.ai_model)
