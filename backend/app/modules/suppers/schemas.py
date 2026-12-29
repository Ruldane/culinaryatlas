"""What the endpoints of the restaurants receive and return."""

from typing import Annotated, Literal
from uuid import UUID

from pydantic import (
    AfterValidator,
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
)

from app.infrastructure.paper import Language
from app.modules.catalog.schemas import RecipeSummary
from app.modules.postcards.schemas import FirstName, refuse_link

# Never real money: nobody can take the bill for a true one.
Coin = Literal["smiles", "songs", "hugs", "stories"]
Price = Annotated[int, Field(ge=0, le=99)]
Avoids = Annotated[
    str,
    StringConstraints(strip_whitespace=True, max_length=200, pattern=r"^[^\x00-\x1f]*$"),
    AfterValidator(refuse_link),
]


class _Input(BaseModel):
    model_config = ConfigDict(extra="forbid")


class MenuDish(_Input):
    """A dish and its price in play money."""

    slug: Annotated[str, Field(max_length=200)]
    price: Price


class NewSupper(_Input):
    """A restaurant that opens for one evening."""

    name: FirstName
    opens_at: AwareDatetime
    seats: Annotated[int, Field(ge=1, le=30)]
    coin: Coin = "smiles"
    dishes: Annotated[list[MenuDish], Field(min_length=1, max_length=8)]


class NewBooking(_Input):
    """A table, without an account."""

    name: FirstName
    guests: Annotated[int, Field(ge=1, le=8)]
    avoids: Avoids = ""


class PrintOrder(_Input):
    """The language of the page."""

    language: Language = "en"
    # The hour of the evening where the person lives, from their browser.
    timezone: Annotated[str, Field(max_length=64)] = "UTC"


class MenuLine(BaseModel):
    """A dish of the menu that is still public."""

    recipe: RecipeSummary
    price: int


class Menu(BaseModel):
    """What the holder of the link reads."""

    name: str
    host: str
    opens_at: AwareDatetime
    coin: Coin
    dishes: list[MenuLine]
    seats_left: int
    can_book: bool


class Booking(BaseModel):
    """A table, for the host."""

    id: UUID
    name: str
    guests: int
    avoids: str


class SupperItem(Menu):
    """A restaurant in the list of its host."""

    id: UUID
    seats: int
    bookings: list[Booking]


class Suppers(BaseModel):
    """The restaurants of a person, the latest evening first."""

    items: list[SupperItem]


class SupperCreated(BaseModel):
    """The restaurant, and the secret of its link. It is shown once."""

    supper: SupperItem
    secret: str
