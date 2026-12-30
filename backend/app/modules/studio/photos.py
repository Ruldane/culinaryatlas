"""Who may see a photo, and which photos nobody needs. Recipes and drafts decide both."""

from datetime import timedelta
from uuid import UUID

from sqlalchemy import exists, func, select
from sqlalchemy.orm import Session

from app.core.errors import ApiError
from app.modules.accounts.models import User
from app.modules.catalog.models import Recipe, RecipePhoto
from app.modules.catalog.reading import is_public
from app.modules.media.models import MediaAsset
from app.modules.media.service import remove_assets
from app.modules.studio.models import RecipeDraft

# A photo that no recipe uses is forgotten after this delay.
UNUSED_AFTER = timedelta(days=7)


def find_asset(db: Session, media_id: UUID, visitor: User | None) -> MediaAsset:
    """Return a photo that this person may see. Any other one looks as if it did not exist."""
    asset = db.get(MediaAsset, media_id)
    if asset and (_is_own(asset, visitor) or _is_published(db, media_id)):
        return asset
    raise ApiError(404, "not_found", "This photo does not exist.")


def _is_own(asset: MediaAsset, visitor: User | None) -> bool:
    return visitor is not None and (asset.owner_id == visitor.id or visitor.is_administrator)


def _is_published(db: Session, media_id: UUID) -> bool:
    shown = (
        select(RecipePhoto.version_id)
        .join(Recipe, Recipe.published_version_id == RecipePhoto.version_id)
        .where(RecipePhoto.media_id == media_id, is_public())
    )
    return bool(db.scalar(select(shown.exists())))


def purge_unused(db: Session) -> None:
    """Forget the photos that were uploaded and never used."""
    unused = select(MediaAsset).where(
        MediaAsset.created_at < func.now() - UNUSED_AFTER,
        ~exists().where(RecipePhoto.media_id == MediaAsset.id),
        ~exists().where(RecipeDraft.media_id == MediaAsset.id),
    )
    remove_assets(db, list(db.scalars(unused.with_for_update(skip_locked=True))))
