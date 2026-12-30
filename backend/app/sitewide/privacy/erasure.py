"""Delete an account and everything that belongs to it."""

import logging
from uuid import UUID

from sqlalchemy import delete, select, update
from sqlalchemy.orm import Session

from app.core.errors import ApiError
from app.modules.accounts.emails import DELETED
from app.modules.accounts.models import Role, User
from app.modules.capsules.service import delete_all as delete_capsules
from app.modules.catalog.models import Recipe
from app.modules.media.models import MediaAsset
from app.modules.media.service import remove_assets
from app.modules.moderation.models import Appeal, ModerationAction, Report
from app.modules.outbox.service import enqueue
from app.modules.studio.models import RecipeDraft
from app.modules.studio.service import delete_recipe
from app.sitewide.privacy.models import ErasedAccount

logger = logging.getLogger(__name__)


def erase_account(db: Session, user: User) -> None:
    """Delete a person, unless nobody could then administer the site."""
    if user.role == Role.ADMINISTRATOR:
        _refuse_last_administrator(db)
    enqueue(db, DELETED, {"email": user.email, "name": user.profile.display_name})
    erase(db, user.id)


def erase(db: Session, user_id: UUID) -> bool:
    """Delete the rows, photos and voices. Also used to repeat a deletion after a restore."""
    own = select(RecipeDraft).join(Recipe, Recipe.id == RecipeDraft.recipe_id)
    for draft in db.scalars(own.where(Recipe.owner_id == user_id)).all():
        delete_recipe(db, draft)
    # What was said, by or about this person, goes. That a decision was taken stays, unnamed.
    db.execute(delete(Report).where(Report.person_id == user_id))
    about = ModerationAction.person_id == user_id
    decided = select(ModerationAction.id).where(about)
    db.execute(delete(Appeal).where(Appeal.action_id.in_(decided)))
    db.execute(update(ModerationAction).where(about).values(excerpt=""))
    remove_assets(db, list(db.scalars(select(MediaAsset).where(MediaAsset.owner_id == user_id))))
    delete_capsules(db, user_id)
    db.flush()
    # The rest follows through the foreign keys.
    found = db.execute(delete(User).where(User.id == user_id).returning(User.id)).first()
    if found is None:
        return False
    # The number alone names nobody once the row is gone.
    db.merge(ErasedAccount(user_id=user_id))
    logger.info("Account %s is erased", user_id)
    return True


def _refuse_last_administrator(db: Session) -> None:
    active = User.role == Role.ADMINISTRATOR, User.status == "active"
    # Locked, so that two administrators cannot leave together.
    held = db.scalars(select(User.id).where(*active).order_by(User.id).with_for_update()).all()
    if len(held) < 2:
        raise ApiError(409, "last_administrator", "Name another administrator first.")
