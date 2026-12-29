"""What the endpoints of the capsules receive and return."""

from datetime import date
from typing import Annotated
from uuid import UUID

from pydantic import (
    AfterValidator,
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
)

from app.modules.catalog.schemas import RecipeSummary
from app.modules.postcards.schemas import FirstName, refuse_link

CapsuleWords = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=4000, pattern=r"^[^\x00]*$"),
    AfterValidator(refuse_link),
]


class NewCapsule(BaseModel):
    """What the person closes in the jar."""

    model_config = ConfigDict(extra="forbid")

    to: FirstName
    words: CapsuleWords
    opens_on: date
    slug: Annotated[str | None, Field(max_length=200)] = None


class HeldCapsule(BaseModel):
    """A capsule. Before its day, the server gives neither the words nor the dish."""

    to: str
    sender: str
    opens_on: date
    sealed_at: AwareDatetime
    open: bool
    has_voice: bool
    words: str | None
    recipe: RecipeSummary | None


class CapsuleItem(HeldCapsule):
    """A capsule in the list of its author. They wait for the day too."""

    id: UUID


class Capsules(BaseModel):
    """The next one to open first."""

    items: list[CapsuleItem]


class CapsuleSealed(BaseModel):
    """The capsule, and the secret of its link. It is shown once."""

    capsule: CapsuleItem
    secret: str
