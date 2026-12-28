"""Import every model, so that relationships and checks know the whole schema."""

from app.ai.orchestration import models as assistant
from app.ai.retrieval import models as retrieval
from app.modules.accounts import models as accounts
from app.modules.catalog import models as catalog
from app.modules.household import models as household
from app.modules.imports import models as imports
from app.modules.library import models as library
from app.modules.media import models as media
from app.modules.outbox import models as outbox
from app.modules.studio import models as studio

__all__ = [
    "accounts",
    "assistant",
    "catalog",
    "household",
    "imports",
    "library",
    "media",
    "outbox",
    "retrieval",
    "studio",
]
