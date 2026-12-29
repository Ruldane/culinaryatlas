"""Who reads and changes what. The only place that opens the things of someone to another."""

from uuid import UUID

from sqlalchemy import ColumnElement, or_, select
from sqlalchemy.orm import InstrumentedAttribute, Session, aliased

from app.modules.homes.models import Home, HomeMember


def is_ours(owner: InstrumentedAttribute[UUID], user_id: UUID) -> ColumnElement[bool]:
    """Tell which rows belong to this person or to someone of the same home."""
    mine, mate = aliased(HomeMember), aliased(HomeMember)
    mates = (
        select(mate.user_id).join(mine, mine.home_id == mate.home_id).where(mine.user_id == user_id)
    )
    return or_(owner == user_id, owner.in_(mates))


def people_of(db: Session, user_id: UUID) -> list[UUID]:
    """Return everyone of the home of this person, or this person alone."""
    homes = select(HomeMember.home_id).where(HomeMember.user_id == user_id)
    people = db.scalars(select(HomeMember.user_id).where(HomeMember.home_id.in_(homes))).all()
    return list(people) or [user_id]


def live_together(db: Session, one: UUID, other: UUID) -> bool:
    """Tell whether two people share a home. Everyone lives with themself."""
    if one == other:
        return True
    homes = select(HomeMember.home_id).where(HomeMember.user_id == other)
    query = select(HomeMember.user_id).where(
        HomeMember.user_id == one, HomeMember.home_id.in_(homes)
    )
    return db.scalar(query) is not None


def lock_home(db: Session, user_id: UUID) -> None:
    """Let the people of one home write one after the other."""
    homes = select(HomeMember.home_id).where(HomeMember.user_id == user_id)
    db.execute(select(Home.id).where(Home.id.in_(homes)).with_for_update())
