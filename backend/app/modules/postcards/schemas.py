"""What the endpoints of the postcards receive and return."""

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

from app.core.links import has_link
from app.modules.catalog.schemas import CountryName, RecipeSummary


def refuse_link(text: str) -> str:
    """A card that opens without an account must not carry someone to another site."""
    if has_link(text):
        raise ValueError("no link and no code")
    return text


FirstName = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True, min_length=1, max_length=40, pattern=r"^[^\x00-\x1f]*$"
    ),
    AfterValidator(refuse_link),
]
CardWords = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=600, pattern=r"^[^\x00]*$"),
    AfterValidator(refuse_link),
]


class NewPostcard(BaseModel):
    """What the person writes. Without a signature, it is their public name."""

    model_config = ConfigDict(extra="forbid")

    slug: Annotated[str, Field(max_length=200)]
    to: FirstName
    words: CardWords
    signature: FirstName | None = None


class OpenPostcard(BaseModel):
    """The card, for whoever holds the link."""

    to: str
    words: str
    signature: str
    country: CountryName | None = Field(description="The country of the stamp.")
    recipe: RecipeSummary | None = Field(description="Null when it is no longer public.")
    written_at: AwareDatetime


class PostcardItem(OpenPostcard):
    """A card in the list of its sender."""

    id: UUID
    opened_at: AwareDatetime | None


class Postcards(BaseModel):
    """The cards of a person, the latest first."""

    items: list[PostcardItem]


class PostcardCreated(BaseModel):
    """The card, and the secret of its link. It is shown once."""

    postcard: PostcardItem
    secret: str
