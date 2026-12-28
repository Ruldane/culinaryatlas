"""Import every model, so that relationships and checks know the whole schema."""

from app.modules.accounts import models as accounts
from app.modules.outbox import models as outbox

__all__ = ["accounts", "outbox"]
