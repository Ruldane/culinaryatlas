"""Read and change what a person confirmed about the household."""

from uuid import UUID

from sqlalchemy import func
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.modules.household.models import UserPreferences
from app.modules.household.schemas import NOTHING_SAID, Preferences, PreferencesChange


def read_preferences(db: Session, user_id: UUID) -> Preferences:
    """Return the preferences, empty when nothing was said."""
    row = db.get(UserPreferences, user_id, populate_existing=True)
    return Preferences.model_validate(row) if row else NOTHING_SAID


def change_preferences(db: Session, user_id: UUID, change: PreferencesChange) -> Preferences:
    """Store the fields that were sent."""
    values = change.model_dump(mode="json", exclude_unset=True) | {"updated_at": func.now()}
    statement = insert(UserPreferences).values(user_id=user_id, **values)
    db.execute(statement.on_conflict_do_update(index_elements=["user_id"], set_=values))
    return read_preferences(db, user_id)
