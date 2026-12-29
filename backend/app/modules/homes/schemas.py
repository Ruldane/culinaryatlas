"""What the endpoints of a home receive and return."""

from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints


class NewHome(BaseModel):
    """The name on the door."""

    model_config = ConfigDict(extra="forbid")

    name: Annotated[
        str,
        StringConstraints(
            strip_whitespace=True, min_length=1, max_length=60, pattern=r"^[^\x00]*$"
        ),
    ]


class Mate(BaseModel):
    """Someone of the home."""

    handle: str
    display_name: str
    you: bool
    joined_at: datetime


class HomeView(BaseModel):
    """A home, as its people see it. The first one can take someone out."""

    name: str
    members: list[Mate] = Field(description="The first one came first.")
    link_until: datetime | None = Field(description="A link waits for someone until then.")


class MyHome(BaseModel):
    """The home of the person, or nothing."""

    home: HomeView | None


class HomeLink(BaseModel):
    """The secret of the link. It is shown once."""

    secret: str
    until: datetime


class Door(BaseModel):
    """What someone reads before they come in."""

    name: str
    members: list[str]
