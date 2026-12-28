"""Follows, blocks, the feed, comments and reactions."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Query

from app.api.v1.dependencies import CurrentUser, Db, Limiter, Visitor
from app.modules.catalog.schemas import AuthorName
from app.modules.community import comments, feed, people
from app.modules.community.models import ReactionKind
from app.modules.community.schemas import (
    CommentItem,
    CommentPage,
    CommentText,
    CommunityChange,
    CommunityChoices,
    CookList,
    Feed,
    Reactions,
    Relation,
)
from app.modules.notifications import service as notifications

router = APIRouter(tags=["community"])

Cursor = Annotated[str | None, Query(max_length=300)]


@router.get("/profiles/{handle}/relation", operation_id="getRelation")
def get_relation(handle: str, user: CurrentUser, db: Db) -> Relation:
    """Tell what the person decided about someone."""
    return people.describe_relation(db, user, handle)


@router.put("/profiles/{handle}/follow", operation_id="follow", status_code=204)
def follow(handle: str, user: CurrentUser, db: Db, limiter: Limiter) -> None:
    """See the new recipes of a cook."""
    limiter.hit("follow", str(user.id), limit=60, seconds=3600)
    people.follow(db, user, handle)


@router.delete("/profiles/{handle}/follow", operation_id="unfollow", status_code=204)
def unfollow(handle: str, user: CurrentUser, db: Db) -> None:
    """Stop following."""
    people.unfollow(db, user, handle)


@router.get("/me/following", operation_id="listFollowing")
def list_following(user: CurrentUser, db: Db) -> CookList:
    """List the cooks that the person follows."""
    names = people.list_following(db, user)
    return CookList(items=[AuthorName.model_validate(name) for name in names])


@router.get("/me/feed", operation_id="getFeed")
def get_feed(user: CurrentUser, db: Db, cursor: Cursor = None) -> Feed:
    """List the new recipes of the cooks that the person follows."""
    return feed.read_feed(db, user, cursor)


@router.get("/me/blocks", operation_id="listBlocks")
def list_blocks(user: CurrentUser, db: Db) -> CookList:
    """List the people that the person keeps away."""
    names = people.list_blocked(db, user)
    return CookList(items=[AuthorName.model_validate(name) for name in names])


@router.put("/me/blocks/{handle}", operation_id="block", status_code=204)
def block(handle: str, user: CurrentUser, db: Db) -> None:
    """Keep someone away."""
    people.block(db, user, handle)


@router.delete("/me/blocks/{handle}", operation_id="unblock", status_code=204)
def unblock(handle: str, user: CurrentUser, db: Db) -> None:
    """Allow someone again."""
    people.unblock(db, user, handle)


@router.get("/me/community", operation_id="getCommunityChoices")
def get_choices(user: CurrentUser, db: Db) -> CommunityChoices:
    """Return who may write to the person, and what they do not want to hear about."""
    return CommunityChoices(
        messages_from=people.read_messages_from(db, user.id),
        muted=notifications.read_muted(db, user.id),
    )


@router.patch("/me/community", operation_id="changeCommunityChoices")
def change_choices(change: CommunityChange, user: CurrentUser, db: Db) -> CommunityChoices:
    """Change the choices that are sent."""
    if change.messages_from is not None:
        people.set_messages_from(db, user.id, change.messages_from)
    if change.muted is not None:
        notifications.set_muted(db, user.id, change.muted)
    return get_choices(user, db)


@router.get("/recipes/{slug}/comments", operation_id="listComments")
def list_comments(slug: str, visitor: Visitor, db: Db, cursor: Cursor = None) -> CommentPage:
    """List the comments under a recipe."""
    return comments.list_comments(db, visitor, slug, cursor)


@router.post("/recipes/{slug}/comments", operation_id="addComment", status_code=201)
def add_comment(
    slug: str, body: CommentText, user: CurrentUser, db: Db, limiter: Limiter
) -> CommentItem:
    """Say something under a recipe."""
    limiter.hit("comment", str(user.id), limit=20, seconds=3600)
    return comments.add_comment(db, user, slug, body.body)


@router.patch("/comments/{comment_id}", operation_id="editComment")
def edit_comment(comment_id: UUID, body: CommentText, user: CurrentUser, db: Db) -> CommentItem:
    """Change the own words."""
    return comments.edit_comment(db, user, comment_id, body.body)


@router.delete("/comments/{comment_id}", operation_id="deleteComment", status_code=204)
def delete_comment(comment_id: UUID, user: CurrentUser, db: Db) -> None:
    """Take the own words back."""
    comments.delete_comment(db, user, comment_id)


@router.get("/recipes/{slug}/reactions", operation_id="getReactions")
def get_reactions(slug: str, visitor: Visitor, db: Db) -> Reactions:
    """Count the reactions to a recipe."""
    return comments.read_reactions(db, visitor, slug)


@router.put("/recipes/{slug}/reactions/{kind}", operation_id="react", status_code=204)
def react(slug: str, kind: ReactionKind, user: CurrentUser, db: Db) -> None:
    """Add a reaction."""
    comments.react(db, user, slug, kind)


@router.delete("/recipes/{slug}/reactions/{kind}", operation_id="takeReactionBack", status_code=204)
def take_reaction_back(slug: str, kind: ReactionKind, user: CurrentUser, db: Db) -> None:
    """Remove a reaction."""
    comments.take_back(db, user, slug, kind)
