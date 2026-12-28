"""What the endpoints of the moderation receive and return."""

from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, StringConstraints

from app.modules.catalog.schemas import AuthorName
from app.modules.community.schemas import words
from app.modules.moderation.models import Action, Reason, Target


class NewReport(BaseModel):
    """What to look at. The name is an address: a recipe or a person; else an identifier."""

    model_config = ConfigDict(extra="forbid")

    target: Target
    name: Annotated[str, words(200)]
    reason: Reason
    note: Annotated[
        str, StringConstraints(strip_whitespace=True, max_length=1000, pattern=r"^[^\x00]*$")
    ] = ""


class Decision(BaseModel):
    """What to do about a report. The author reads the note, unless nothing changes."""

    model_config = ConfigDict(extra="forbid")

    action: Literal["dismissed", "hidden", "suspended"]
    note: Annotated[str, words(1000)]


class Note(BaseModel):
    """Why a decision is undone."""

    model_config = ConfigDict(extra="forbid")

    note: Annotated[str, words(1000)]


class AppealAnswer(Note):
    """Whether the author was right."""

    accepted: bool


class AppealText(BaseModel):
    """What the author answers."""

    model_config = ConfigDict(extra="forbid")

    body: Annotated[str, words(2000)]


class ReportItem(BaseModel):
    """A report that waits."""

    id: UUID
    target: Target
    excerpt: str
    # Where to read it on the site, when it is still public.
    recipe_slug: str | None
    person: AuthorName | None
    reporter: AuthorName | None
    reason: Reason
    note: str
    created_at: datetime


class OwnDecision(BaseModel):
    """A decision, as the author sees it. Who decided is not said."""

    id: UUID
    action: Action
    target: Target
    excerpt: str
    note: str
    created_at: datetime
    appeal: str | None
    may_appeal: bool


class OwnDecisions(BaseModel):
    """The decisions about what the person wrote, the latest first."""

    items: list[OwnDecision]


class ActionItem(BaseModel):
    """A line of the record of decisions."""

    id: UUID
    action: Action
    target: Target
    excerpt: str
    note: str
    person: AuthorName | None
    moderator: AuthorName | None
    created_at: datetime
    # False once it was undone, or when there is nothing to undo.
    in_force: bool


class AppealItem(BaseModel):
    """An appeal that waits, with the decision in question."""

    decision: ActionItem
    body: str
    created_at: datetime


class ModerationDesk(BaseModel):
    """What waits for an administrator, the oldest first, and the latest decisions."""

    reports: list[ReportItem]
    appeals: list[AppealItem]
    actions: list[ActionItem]
