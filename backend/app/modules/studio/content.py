"""The words of a draft: any part may be missing until the recipe is sent for approval."""

from typing import Annotated, Any, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, ValidationError

from app.core.errors import ApiError
from app.modules.catalog.content import Course, Difficulty, RecipeContent, Unit
from app.modules.catalog.models import RecipeVersion, TermKind
from app.modules.catalog.quantities import read_quantity, write_quantity


def _text(maximum: int) -> StringConstraints:
    return StringConstraints(strip_whitespace=True, max_length=maximum, pattern=r"^[^\x00]*$")


Line = Annotated[str, _text(200)]
Minutes = Annotated[int, Field(ge=0, le=60 * 24 * 14)]
CountryCode = Annotated[str, StringConstraints(pattern=r"^[A-Z]{2}$")]


class _Part(BaseModel):
    model_config = ConfigDict(extra="forbid")


class DraftIngredient(_Part):
    """One line of the list. The quantity is text, as the cook writes it: "1 1/2"."""

    quantity: Annotated[str, _text(40)] = ""
    unit: Unit | None = None
    name: Line = ""
    note: Line = ""
    section: Line = ""


class DraftStep(_Part):
    """One step of the method."""

    instruction: Annotated[str, _text(2000)] = ""
    duration_seconds: Annotated[int, Field(ge=0, le=60 * 60 * 24)] | None = None


class DraftTerm(_Part):
    """A cuisine, a region or a specialty."""

    kind: TermKind = TermKind.SPECIALTY
    name: Annotated[str, _text(80)] = ""
    country: CountryCode | None = None


class DraftPhoto(_Part):
    """The photo of the dish."""

    media_id: UUID
    alt_text: Line = ""
    rights: Literal["own", "licensed"] = "own"
    attribution: Line = ""
    license: Line = ""
    license_url: Annotated[str, _text(500)] = ""
    source_url: Annotated[str, _text(500)] = ""


class DraftContent(_Part):
    """Everything the editor holds."""

    title: Annotated[str, _text(120)] = ""
    description: Annotated[str, _text(600)] = ""
    servings: Annotated[int, Field(ge=0, le=100)] | None = None
    prep_minutes: Minutes | None = None
    cook_minutes: Minutes | None = None
    total_minutes: Minutes | None = None
    difficulty: Difficulty | None = None
    course: Course | None = None
    countries: Annotated[list[CountryCode], Field(max_length=10)] = []
    terms: Annotated[list[DraftTerm], Field(max_length=10)] = []
    ingredients: Annotated[list[DraftIngredient], Field(max_length=80)] = []
    steps: Annotated[list[DraftStep], Field(max_length=60)] = []
    photo: DraftPhoto | None = None


def _filled(part: BaseModel) -> dict[str, Any]:
    """Leave out what is empty: an empty box means that nothing was said."""
    return {name: value for name, value in part.model_dump().items() if value not in ("", 0, None)}


def complete(draft: DraftContent, source: dict[str, Any] | None) -> RecipeContent:
    """Turn a draft into a recipe, or name every field that prevents it."""
    refused: list[str] = []
    values = _filled(draft)
    values["ingredients"] = []
    for position, line in enumerate(draft.ingredients):
        fields = _filled(line)
        try:
            low, high = read_quantity(line.quantity)
            fields |= {"quantity": low, "quantity_max": high}
        except ValueError:
            refused.append(f"ingredients.{position}.quantity")
            fields.pop("quantity")
        if fields.get("unit") and fields.get("quantity") is None:
            refused.append(f"ingredients.{position}.quantity")
            fields.pop("unit")
        values["ingredients"].append(fields)
    values["steps"] = [_filled(step) for step in draft.steps]
    values["terms"] = [_filled(term) for term in draft.terms]
    if draft.photo:
        values["photo"] = _filled(draft.photo)
        if draft.photo.rights == "licensed":
            needed = ("attribution", "license", "license_url")
            missing = [f"photo.{name}" for name in needed if not getattr(draft.photo, name)]
            refused += missing
    values["source"] = source
    if not values.get("total_minutes"):
        times = (draft.prep_minutes or 0) + (draft.cook_minutes or 0)
        values["total_minutes"] = times or None
    try:
        content = RecipeContent.model_validate(values)
    except ValidationError as error:
        for item in error.errors():
            path = ".".join(str(part) for part in item["loc"])
            refused.append(path or "total_minutes")
    if refused:
        # The photo itself is refused when its credits are: name the empty boxes only.
        paths = [path for path in dict.fromkeys(refused) if path != "photo"] or ["photo"]
        raise ApiError(422, "draft_incomplete", "The recipe is not complete yet.", fields=paths)
    return content


def from_version(version: RecipeVersion) -> DraftContent:
    """Start from what readers see."""
    times = ("prep_minutes", "cook_minutes", "total_minutes")
    kept = ("title", "description", "servings", *times, "difficulty", "course")
    values: dict[str, Any] = {name: getattr(version, name) for name in kept}
    # An estimate is not a word of the recipe: the next version gets its own.
    if "time" in version.estimated:
        values |= dict.fromkeys(times)
    alone = ("servings", "difficulty", "course")
    values |= {name: None for name in alone if name in version.estimated}
    values["countries"] = [country.code for country in version.countries]
    values["terms"] = [
        {"kind": term.kind, "name": term.name, "country": term.country_code}
        for term in version.terms
    ]
    values["ingredients"] = [
        {
            "quantity": write_quantity(line.quantity, line.quantity_max),
            "unit": line.unit,
            "name": line.name,
            "note": line.note or "",
            "section": line.section or "",
        }
        for line in version.ingredients
    ]
    values["steps"] = [
        {"instruction": step.instruction, "duration_seconds": step.duration_seconds}
        for step in version.steps
    ]
    if version.photo:
        photo = version.photo
        values["photo"] = {
            name: getattr(photo, name) or "" for name in DraftPhoto.model_fields if name != "rights"
        } | {"rights": photo.rights}
    return DraftContent.model_validate(values)
