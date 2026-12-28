"""Fixed checks on a translation. A wrong number can spoil a dish, or hurt someone."""

import re
from collections import Counter

from app.ai.schemas.outputs import TranslatedRecipe
from app.modules.catalog.models import RecipeVersion

_NUMBER = re.compile(r"\d+(?:[.,]\d+)?|[¼½¾⅓⅔⅛⅜⅝⅞]")
_LINK = re.compile(r"https?:|www\.|<[a-z/]", re.IGNORECASE)


def _numbers(text: str) -> Counter[str]:
    return Counter(number.replace(",", ".") for number in _NUMBER.findall(text))


def describe(version: RecipeVersion) -> dict[str, object]:
    """Write the text to translate. Quantities that are fields stay out: they do not change."""
    return {
        "title": version.title,
        "description": version.description,
        "ingredients": [
            {
                # Without a quantity, the whole line is what people read.
                "name": line.name if line.quantity else line.text,
                "note": (line.note or "") if line.quantity else "",
                "section": line.section or "",
            }
            for line in version.ingredients
        ],
        "steps": [step.instruction for step in version.steps],
    }


def is_faithful(version: RecipeVersion, written: TranslatedRecipe) -> bool:
    """Tell whether every line is there, with the same numbers and without a new link."""
    source = TranslatedRecipe.model_validate(describe(version))
    pairs = [(source.title, written.title), (source.description, written.description)]
    if len(source.ingredients) != len(written.ingredients) or len(source.steps) != len(
        written.steps
    ):
        return False
    for old, new in zip(source.ingredients, written.ingredients, strict=True):
        pairs += [(old.name, new.name), (old.note, new.note), (old.section, new.section)]
    pairs += zip(source.steps, written.steps, strict=True)
    return all(_same(old, new) for old, new in pairs)


def _same(old: str, new: str) -> bool:
    return (
        bool(old.strip()) == bool(new.strip())
        and _numbers(old) == _numbers(new)
        and len(new) <= 3 * len(old) + 40
        and bool(_LINK.search(new)) <= bool(_LINK.search(old))
    )
