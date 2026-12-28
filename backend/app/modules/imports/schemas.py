"""What the import endpoints receive and return."""

from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, Field, StringConstraints

PageName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=300)]


class ImportRequest(BaseModel):
    """Pages to import, by title or by address, and the country that they belong to."""

    pages: Annotated[list[PageName], Field(min_length=1, max_length=50)]
    country: Annotated[str, StringConstraints(pattern=r"^[A-Z]{2}$")]


class ImportedPage(BaseModel):
    """Where a page is."""

    id: UUID
    page: str
    country_code: str
    status: Literal["waiting", "staged", "refused", "removed"]
    reason: str | None = Field(description="Why the page was refused, as a stable code.")
    recipe_id: UUID | None
    in_review: bool = Field(description="The recipe waits for a decision.")
    updated_at: datetime


class ImportList(BaseModel):
    """The latest pages first."""

    items: list[ImportedPage]
