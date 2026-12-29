"""Import every model, so that relationships and checks know the whole schema."""

from app.ai.kitchen import models as kitchen
from app.ai.orchestration import models as assistant
from app.ai.photos import models as photos
from app.ai.retrieval import models as retrieval
from app.ai.translation import models as translation
from app.modules.accounts import models as accounts
from app.modules.books import models as books
from app.modules.capsules import models as capsules
from app.modules.catalog import models as catalog
from app.modules.community import models as community
from app.modules.dinners import models as dinners
from app.modules.duels import models as duels
from app.modules.ghosts import models as ghosts
from app.modules.homes import models as homes
from app.modules.household import models as household
from app.modules.imports import models as imports
from app.modules.journal import models as journal
from app.modules.journeys import models as journeys
from app.modules.library import models as library
from app.modules.media import models as media
from app.modules.messaging import models as messaging
from app.modules.moderation import models as moderation
from app.modules.notifications import models as notifications
from app.modules.outbox import models as outbox
from app.modules.planning import models as planning
from app.modules.postcards import models as postcards
from app.modules.privacy import models as privacy
from app.modules.shops import models as shops
from app.modules.studio import models as studio
from app.modules.suppers import models as suppers
from app.modules.votes import models as votes

__all__ = [
    "accounts",
    "assistant",
    "books",
    "capsules",
    "catalog",
    "community",
    "dinners",
    "duels",
    "ghosts",
    "homes",
    "household",
    "imports",
    "journal",
    "journeys",
    "kitchen",
    "library",
    "media",
    "messaging",
    "moderation",
    "notifications",
    "outbox",
    "photos",
    "planning",
    "postcards",
    "privacy",
    "retrieval",
    "shops",
    "studio",
    "suppers",
    "translation",
    "votes",
]
