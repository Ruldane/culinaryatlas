"""What the community endpoints receive and return."""

from datetime import datetime
from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, ConfigDict, StringConstraints

from app.modules.accounts.schemas import PublicProfile
from app.modules.catalog.schemas import AuthorName, RecipeSummary
from app.modules.community.models import MessagesFrom, ReactionKind
from app.modules.notifications.models import Mutable


def words(most: int) -> StringConstraints:
    """Return the limits of a text that a person writes."""
    return StringConstraints(
        strip_whitespace=True, min_length=1, max_length=most, pattern=r"^[^\x00]*$"
    )


class Cook(PublicProfile):
    """The public page of a person."""

    follower_count: int
    recipe_count: int


class Relation(BaseModel):
    """What the signed-in person decided about someone. The other one never sees it."""

    myself: bool
    following: bool
    blocked: bool
    may_write: bool


class CookList(BaseModel):
    """Some people."""

    items: list[AuthorName]


class CommunityChoices(BaseModel):
    """Who may write to the person, and what they do not want to hear about."""

    messages_from: MessagesFrom
    muted: list[Mutable]


class CommunityChange(BaseModel):
    """The choices to change. Those left out stay as they are."""

    model_config = ConfigDict(extra="forbid")

    messages_from: MessagesFrom | None = None
    muted: set[Mutable] | None = None


class FeedItem(BaseModel):
    """A new recipe of a cook."""

    recipe: RecipeSummary
    author: AuthorName


class Feed(BaseModel):
    """One page of new recipes, the latest first."""

    items: list[FeedItem]
    next_cursor: str | None


class CommentText(BaseModel):
    """What a person wants to say."""

    model_config = ConfigDict(extra="forbid")

    body: Annotated[str, words(2000)]


class CommentItem(BaseModel):
    """A comment."""

    id: UUID
    author: AuthorName
    body: str
    created_at: datetime
    edited_at: datetime | None
    mine: bool


class CommentPage(BaseModel):
    """One page of comments, the latest first."""

    items: list[CommentItem]
    next_cursor: str | None


class Reactions(BaseModel):
    """What readers say of a recipe without words."""

    loved: int
    cooked: int
    mine: list[ReactionKind]
