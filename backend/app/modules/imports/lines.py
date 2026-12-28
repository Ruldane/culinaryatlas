"""Read the lines of an imported recipe: ingredients, times and servings."""

import re

from app.modules.catalog.quantities import read_unit, split_quantity, write_quantity
from app.modules.studio.content import DraftIngredient

_ENDINGS = re.compile(
    r"[\s,]*((?:\(optional\)|optional|(?:or )?to taste|as needed|as required|if desired)\.?)$", re.I
)
# "1 cup or 240 ml", "1 x 400 g", "1-inch piece": the first number is not the whole quantity.
_GOES_ON = re.compile(r"(?:-|/|\+|\d|(?:or|to|x|plus|and|by)\b|\u00d7)", re.I)
_DURATION = re.compile(r"(\d+)\s*(minutes?|mins?|hours?|hrs?)\b\.?", re.I)
_LABELS = {"prep": "prep_minutes", "cook": "cook_minutes", "bak": "cook_minutes"}


def read_ingredient(text: str, section: str) -> DraftIngredient:
    """Split a line when its shape is clear. Otherwise keep all its words as the name."""
    low, high, rest = split_quantity(re.sub(r"^(?:~|about |approximately )", "", text, flags=re.I))
    rest = " ".join(rest.split())
    unit = None
    if low is not None:
        word, _, after = rest.partition(" ")
        unit = read_unit(word)
        if unit:
            rest = after.strip()
        if _GOES_ON.match(rest) or not rest:
            low = high = unit = None
    if low is None:
        rest = text
    name, note = _split_note(re.sub(r"^of ", "", rest))
    return DraftIngredient(
        quantity=write_quantity(low, high), unit=unit, name=name, note=note, section=section
    )


def _split_note(text: str) -> tuple[str, str]:
    """Separate "chopped", "to taste" and the measures in brackets from the name."""
    notes = []
    aside = re.match(r"\(([^()]*)\)\s*(?=\S)", text)
    if aside:
        if not _is_measure(aside[1]):
            notes.append(aside[1])
        text = re.sub(r"^of ", "", text[aside.end() :])
    ending = _ENDINGS.search(text)
    if ending and ending.start() > 0:
        text = text[: ending.start()]
    # A comma inside brackets belongs to the name.
    name, comma, after = _cut_at_comma(text)
    if comma:
        notes.append(after)
    if ending and ending.start() > 0:
        notes.append(ending[1].strip("()."))
    return name, ", ".join(note.strip() for note in notes if note.strip())


def _is_measure(text: str) -> bool:
    """Tell whether the words only repeat the quantity: "1.4 oz", or "40 g / 1.4 oz".

    They are left out: they would become wrong as soon as a cook changes the servings.
    """
    parts = [split_quantity(part) for part in re.split(r"\s/\s|;", text)]
    return all(low is not None and read_unit(rest.strip()) for low, _, rest in parts)


def _cut_at_comma(text: str) -> tuple[str, str, str]:
    depth = 0
    for position, sign in enumerate(text):
        depth += (sign == "(") - (sign == ")")
        if sign == "," and depth == 0 and position:
            return text[:position].strip(), ",", text[position + 1 :].strip()
    return text.strip(), "", ""


def read_servings(text: str) -> int | None:
    """Read one number. "4 to 12" does not say how many people the quantities feed."""
    match = re.fullmatch(r"(?:serves )?(\d{1,2})(?: (?:servings?|people|persons?))?", text, re.I)
    return int(match[1]) or None if match else None


def _minutes(text: str) -> int | None:
    """Add "1 hour 30 minutes". Return nothing if other words or a range remain."""
    left = re.sub(r"[\s,.]|and", "", _DURATION.sub("", text))
    if left:
        return None
    parts = _DURATION.findall(text)
    return sum(int(n) * (60 if unit.lower().startswith("h") else 1) for n, unit in parts) or None


def read_times(markup: str) -> dict[str, int]:
    """Read "Prep: 5 minutes<br/>Cooking: 1 hour". All of it must be clear, or nothing is kept."""
    times = {}
    for part in filter(str.strip, re.split(r"<br\s*/?>|;|\n", markup)):
        label, colon, value = part.rpartition(":")
        minutes = _minutes(value)
        field = "total_minutes"
        if colon:
            start = label.strip().lower()
            field = next((name for key, name in _LABELS.items() if start.startswith(key)), "")
            field = field or ("total_minutes" if start.startswith("total") else "")
        if not minutes or not field or field in times:
            return {}
        times[field] = minutes
    return times


def read_timer(instruction: str) -> int | None:
    """Return the seconds of a step that names one wait: "simmer for 20 minutes"."""
    waits = re.findall(
        r"\bfor (?:about |at least |another )?(\d+) (minutes?|hours?)\b", instruction
    )
    if len(waits) != 1 or len(_DURATION.findall(instruction)) != 1:
        return None
    number, unit = waits[0]
    seconds = int(number) * (3600 if unit.startswith("hour") else 60)
    return seconds if seconds <= 24 * 3600 else None
