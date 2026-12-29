"""Words for a later day."""

from datetime import date
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field, ValidationInfo, model_validator

from culinary_mcp.answers.links import LINK, write_link


class Capsule(BaseModel):
    """A capsule. What it says is read on the site, on its day."""

    id: UUID
    to: str
    opens_on: date
    open: bool = Field(description="Its day has come. The person reads it on the site.")
    has_voice: bool


class Capsules(BaseModel):
    """The next one to open first."""

    items: list[Capsule]


class CapsuleSealed(BaseModel):
    """The capsule, and its link."""

    capsule: Capsule
    link: str = Field(description=LINK)

    @model_validator(mode="before")
    @classmethod
    def add_link(cls, data: Any, info: ValidationInfo) -> Any:  # noqa: ANN401
        """Build the address where the capsule waits."""
        return write_link(data, info, "/capsule")
