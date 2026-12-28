"""Import every model, so that relationships and checks know the whole schema."""

from app.modules.accounts import models as accounts
from app.modules.catalog import models as catalog
from app.modules.library import models as library
from app.modules.media import models as media
from app.modules.outbox import models as outbox
from app.modules.studio import models as studio

__all__ = ["accounts", "catalog", "library", "media", "outbox", "studio"]
