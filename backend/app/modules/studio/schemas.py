"""What the studio endpoints receive and return."""

from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, Field, StringConstraints

from app.modules.catalog.schemas import AuthorName, RecipeDetail, RecipeSummary
from app.modules.studio.content import DraftContent

Status = Literal["editing", "submitted", "returned", "published"]
Reason = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=1000)]


class OwnRecipe(BaseModel):
    """A recipe in the list of its cook."""

    id: UUID
    title: str
    status: Status
    # Address of the public page, when readers can see the recipe.
    slug: str | None
    withdrawn: bool = Field(description="An administrator has hidden it from the readers.")
    updated_at: datetime


class OwnRecipeList(BaseModel):
    """Recipes of the signed-in cook."""

    items: list[OwnRecipe]


class Draft(OwnRecipe):
    """Everything the editor needs. Send `revision` back with the next save."""

    revision: int
    note: str | None = Field(description="Why the administrator sent it back.")
    origin: Literal["user", "imported", "ai"]
    content: DraftContent


class NewDraft(BaseModel):
    """Start an empty recipe, or change the published one that has this address."""

    slug: str | None = None


class DraftSave(BaseModel):
    """New words of a draft."""

    revision: int
    content: DraftContent


class Submission(BaseModel):
    """The cook declares that they may publish the text."""

    rights_confirmed: Literal[True]


class WaitingRecipe(BaseModel):
    """A recipe in the queue of the administrators."""

    id: UUID
    version_id: UUID
    title: str
    origin: Literal["user", "imported", "ai"]
    author: AuthorName | None
    first_time: bool = Field(description="Readers have never seen this recipe.")
    submitted_at: datetime
    card: RecipeSummary = Field(description="The recipe as a list would show it.")


class WaitingCountry(BaseModel):
    """How many recipes of a country wait."""

    code: str
    name: str
    count: int


class WaitingList(BaseModel):
    """Recipes that wait for a decision, the oldest first."""

    items: list[WaitingRecipe]
    total: int = Field(description="All that wait, with or without this country.")
    countries: list[WaitingCountry]


class HiddenRecipe(BaseModel):
    """A published recipe that readers no longer see."""

    slug: str
    title: str
    hidden_at: datetime


class HiddenList(BaseModel):
    """Recipes that can be shown again."""

    items: list[HiddenRecipe]


class ReviewPage(WaitingRecipe):
    """A waiting recipe as readers would see it."""

    recipe: RecipeDetail


class Approval(BaseModel):
    """The version that the administrator has read."""

    version_id: UUID


class SeenRecipe(Approval):
    """One recipe that the administrator has seen."""

    id: UUID


class ManyApprovals(BaseModel):
    """Every recipe is named: nothing that arrived since is approved with them."""

    recipes: Annotated[list[SeenRecipe], Field(min_length=1, max_length=200)]


class ManyApproved(BaseModel):
    """What was published. The others changed or left the queue in between."""

    approved: int
    left: list[UUID]


class Return(Approval):
    """The version that the administrator has read, and what to change."""

    note: Reason


class Visibility(BaseModel):
    """Hide a published recipe, or show it again."""

    visible: bool
    note: Reason
