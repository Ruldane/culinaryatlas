"""Write a card, open it, throw it away."""

from datetime import timedelta
from uuid import UUID

from sqlalchemy import Row, Select, func, select
from sqlalchemy.orm import Session

from app.core.errors import ApiError
from app.modules.accounts.models import User
from app.modules.accounts.secrets import hash_token, new_token
from app.modules.catalog.models import Country, Recipe, RecipeCountry, RecipeVersion
from app.modules.catalog.reading import find_public, summarize
from app.modules.catalog.schemas import CountryName
from app.modules.notifications.models import Kind
from app.modules.notifications.service import notify
from app.modules.postcards.models import Postcard
from app.modules.postcards.schemas import (
    NewPostcard,
    OpenPostcard,
    PostcardCreated,
    PostcardItem,
)

MOST_CARDS = 100
LIFETIME = timedelta(days=90)

type _Row = Row[Postcard, str, RecipeVersion, bool, Country | None]


def write_postcard(db: Session, user: User, wanted: NewPostcard) -> PostcardCreated:
    """Keep the card and return its link."""
    # Locked, so that two requests together cannot pass the limit.
    db.get_one(User, user.id, with_for_update={"of": User})
    count = select(func.count()).where(Postcard.user_id == user.id)
    if (db.scalar(count) or 0) >= MOST_CARDS:
        raise ApiError(409, "too_many_postcards", "Delete an old card first.")
    recipe, _ = find_public(db, wanted.slug)
    secret = new_token()
    card = Postcard(
        user_id=user.id,
        recipe_id=recipe.id,
        link_hash=hash_token(secret),
        recipient=wanted.to,
        words=wanted.words,
        signature=wanted.signature or user.profile.display_name[:40],
    )
    db.add(card)
    db.flush()
    return PostcardCreated(
        postcard=_item(db.execute(_cards().where(Postcard.id == card.id)).one()), secret=secret
    )


def list_postcards(db: Session, user_id: UUID) -> list[PostcardItem]:
    """Return the cards that a person wrote."""
    query = _cards().where(Postcard.user_id == user_id).order_by(Postcard.id.desc())
    return [_item(row) for row in db.execute(query)]


def find_postcard(db: Session, user_id: UUID, card_id: UUID) -> Postcard:
    """Return a card of its sender."""
    card = db.get(Postcard, card_id)
    if card is None or card.user_id != user_id:
        raise ApiError(404, "not_found", "This card does not exist.")
    return card


def open_postcard(db: Session, secret: str) -> OpenPostcard:
    """Return the card. The first time, the sender learns that it arrived."""
    card = find_by_link(db, secret)
    if card.opened_at is None:
        card.opened_at = db.scalar(select(func.now()))
        notify(db, card.user_id, Kind.POSTCARD, recipe_id=card.recipe_id)
        db.flush()
    item = _item(db.execute(_cards().where(Postcard.id == card.id)).one())
    return OpenPostcard.model_validate(item.model_dump())


def find_by_link(db: Session, secret: str) -> Postcard:
    """Return the card that a link opens."""
    card = db.scalar(
        select(Postcard)
        .join(User, User.id == Postcard.user_id)
        .where(
            Postcard.link_hash == hash_token(secret),
            Postcard.created_at > func.now() - LIFETIME,
            User.status == "active",
        )
        .with_for_update(of=Postcard)
    )
    if card is None:
        raise ApiError(404, "not_found", "This link does not open a card.")
    return card


def _cards() -> Select[Postcard, str, RecipeVersion, bool, Country | None]:
    # The stamp is the first country of the dish.
    stamp = (
        select(RecipeCountry.country_code)
        .where(RecipeCountry.version_id == RecipeVersion.id)
        .order_by(RecipeCountry.country_code)
        .limit(1)
        .scalar_subquery()
    )
    return (
        select(
            Postcard,
            Recipe.slug,
            RecipeVersion,
            Recipe.retracted_at.is_(None).label("public"),
            Country,
        )
        .join(Recipe, Recipe.id == Postcard.recipe_id)
        .join(RecipeVersion, RecipeVersion.id == Recipe.published_version_id)
        .outerjoin(Country, Country.code == stamp)
    )


def _item(row: _Row) -> PostcardItem:
    card, slug, version, public, country = row
    return PostcardItem(
        id=card.id,
        to=card.recipient,
        words=card.words,
        signature=card.signature,
        country=CountryName.model_validate(country) if country else None,
        recipe=summarize(slug, version) if public else None,
        written_at=card.created_at,
        opened_at=card.opened_at,
    )
