"""Comments and reactions under a public recipe."""

from datetime import datetime
from uuid import UUID

from sqlalchemy import delete, func, literal, select, tuple_
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.core.errors import ApiError
from app.modules.accounts.models import Profile, User
from app.modules.catalog.cursor import decode_cursor, encode_cursor
from app.modules.catalog.models import Recipe
from app.modules.catalog.reading import is_public
from app.modules.catalog.schemas import AuthorName
from app.modules.community.models import Comment, Reaction, ReactionKind
from app.modules.community.people import are_apart, check_together
from app.modules.community.schemas import CommentItem, CommentPage, Reactions
from app.modules.notifications.models import Kind
from app.modules.notifications.service import notify

PAGE = 20


def _find_recipe(db: Session, slug: str) -> Recipe:
    recipe = db.scalar(select(Recipe).where(Recipe.slug == slug, is_public()))
    if recipe is None:
        raise ApiError(404, "not_found", "This recipe does not exist.")
    return recipe


def _check_welcome(db: Session, user: User, recipe: Recipe) -> None:
    if recipe.owner_id:
        check_together(db, user.id, recipe.owner_id)


def _describe(comment: Comment, author: Profile, visitor: User | None) -> CommentItem:
    return CommentItem(
        id=comment.id,
        author=AuthorName.model_validate(author),
        body=comment.body,
        created_at=comment.created_at,
        edited_at=comment.edited_at,
        mine=visitor is not None and visitor.id == comment.author_id,
    )


def list_comments(db: Session, visitor: User | None, slug: str, cursor: str | None) -> CommentPage:
    """Return one page. People that a block keeps apart do not read each other."""
    recipe = _find_recipe(db, slug)
    query = (
        select(Comment, Profile)
        .join(Profile, Profile.user_id == Comment.author_id)
        .join(User, User.id == Comment.author_id)
        .where(Comment.recipe_id == recipe.id, Comment.hidden_at.is_(None), User.status == "active")
    )
    if visitor:
        query = query.where(~are_apart(Comment.author_id, visitor.id))
    if cursor is not None:
        place, last_id = decode_cursor(cursor, datetime)
        query = query.where(
            tuple_(Comment.created_at, Comment.id) < tuple_(literal(place), literal(last_id))
        )
    rows = db.execute(
        query.order_by(Comment.created_at.desc(), Comment.id.desc()).limit(PAGE + 1)
    ).all()
    shown = rows[:PAGE]
    last = shown[-1][0] if len(rows) > PAGE else None
    return CommentPage(
        items=[_describe(comment, author, visitor) for comment, author in shown],
        next_cursor=encode_cursor(last.created_at, last.id) if last else None,
    )


def add_comment(db: Session, user: User, slug: str, body: str) -> CommentItem:
    """Say something under a recipe, and tell its cook."""
    recipe = _find_recipe(db, slug)
    _check_welcome(db, user, recipe)
    comment = Comment(recipe_id=recipe.id, author_id=user.id, body=body)
    db.add(comment)
    db.flush()
    db.refresh(comment)
    if recipe.owner_id:
        notify(db, recipe.owner_id, Kind.COMMENT, actor_id=user.id, recipe_id=recipe.id)
    return _describe(comment, user.profile, user)


def _find_own(db: Session, user: User, comment_id: UUID) -> Comment:
    comment = db.get(Comment, comment_id)
    if comment is None or comment.author_id != user.id or comment.hidden_at is not None:
        raise ApiError(404, "not_found", "This comment does not exist.")
    return comment


def edit_comment(db: Session, user: User, comment_id: UUID, body: str) -> CommentItem:
    """Change the own words. Readers see that they changed."""
    comment = _find_own(db, user, comment_id)
    if comment.body != body:
        comment.body = body
        comment.edited_at = func.now()
        db.flush()
        db.refresh(comment)
    return _describe(comment, user.profile, user)


def delete_comment(db: Session, user: User, comment_id: UUID) -> None:
    """Take the own words back."""
    db.delete(_find_own(db, user, comment_id))


def read_reactions(db: Session, visitor: User | None, slug: str) -> Reactions:
    """Count the reactions, and tell which ones are those of the person."""
    recipe = _find_recipe(db, slug)
    rows = db.execute(
        select(Reaction.kind, func.count())
        .where(Reaction.recipe_id == recipe.id)
        .group_by(Reaction.kind)
    )
    counts = {kind: count for kind, count in rows}  # noqa: C416
    mine = (
        db.scalars(
            select(Reaction.kind).where(
                Reaction.recipe_id == recipe.id, Reaction.user_id == visitor.id
            )
        ).all()
        if visitor
        else []
    )
    return Reactions(
        loved=counts.get(ReactionKind.LOVED, 0),
        cooked=counts.get(ReactionKind.COOKED, 0),
        mine=[ReactionKind(kind) for kind in sorted(mine)],
    )


def react(db: Session, user: User, slug: str, kind: ReactionKind) -> None:
    """Add a reaction. Doing it twice changes nothing."""
    recipe = _find_recipe(db, slug)
    _check_welcome(db, user, recipe)
    values = {"recipe_id": recipe.id, "user_id": user.id, "kind": kind}
    db.execute(insert(Reaction).values(values).on_conflict_do_nothing())


def take_back(db: Session, user: User, slug: str, kind: ReactionKind) -> None:
    """Remove a reaction."""
    recipe = _find_recipe(db, slug)
    db.execute(
        delete(Reaction).where(
            Reaction.recipe_id == recipe.id, Reaction.user_id == user.id, Reaction.kind == kind
        )
    )
