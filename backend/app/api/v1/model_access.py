"""Who may make a language model work. Each call can cost money."""

from app.core.config import Settings
from app.modules.accounts.models import Role, User


def may_use_model(settings: Settings, user: User | None) -> bool:
    """Tell whether a model may work for this person."""
    if user is None or not settings.anthropic_api_key.get_secret_value():
        return False
    return settings.ai_open_to == "everyone" or user.role == Role.ADMINISTRATOR
