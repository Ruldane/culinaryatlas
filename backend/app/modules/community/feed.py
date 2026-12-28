"""New recipes of the cooks that a person follows."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.accounts.models import Profile, User
from app.modules.catalog.models import Recipe
from app.modules.catalog.schemas import AuthorName
from app.modules.catalog.search import RecipeFilters, search_recipes
from app.modules.community.models import Follow
from app.modules.community.schemas import Feed, FeedItem


def read_feed(db: Session, user: User, cursor: str | None) -> Feed:
    """Return one page. The date alone decides the order."""
    followed = (
        select(Follow.followed_id)
        .join(User, User.id == Follow.followed_id)
        .where(Follow.follower_id == user.id, User.status == "active")
    )
    page = search_recipes(db, RecipeFilters(cursor=cursor), Recipe.owner_id.in_(followed))
    authors = db.execute(
        select(Recipe.slug, Profile)
        .join(Profile, Profile.user_id == Recipe.owner_id)
        .where(Recipe.slug.in_([item.slug for item in page.items]))
    )
    names = {slug: AuthorName.model_validate(profile) for slug, profile in authors}
    return Feed(
        items=[FeedItem(recipe=item, author=names[item.slug]) for item in page.items],
        next_cursor=page.next_cursor,
    )
