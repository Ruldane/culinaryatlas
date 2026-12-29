"""Read a page of the Wikibooks Cookbook. It becomes a whole recipe, or it is refused."""

import re
from dataclasses import dataclass

from app.modules.imports.lines import read_ingredient, read_servings, read_timer, read_times
from app.modules.imports.wikitext import (
    PageRefusedError,
    remove_hidden,
    split_sections,
    split_template,
    to_text,
)
from app.modules.studio.content import DraftContent, DraftIngredient, DraftStep

_METHODS = ("procedure", "preparation", "method", "directions", "instructions")
# The site counts from 1, very easy, to 5, very hard.
_DIFFICULTY = {"1": "easy", "2": "easy", "3": "medium", "4": "hard", "5": "hard"}
# The first words that fit. A category such as "Beef recipes" says nothing about the course.
_COURSES = {
    "breakfast": "breakfast",
    "appetizer|snack|salad": "starter",
    "soup": "soup",
    "main course|curry|stew|casserole": "main",
    "side dish": "side",
    "dessert|cake|cookie|candy|confection|pastry|ice cream": "dessert",
    "bread": "bread",
    "sauce|dip|condiment|salsa|chutney|spice mix": "sauce",
    "beverage|drink|cocktail": "drink",
}
_LONGEST_DESCRIPTION = 600


@dataclass(frozen=True)
class ReadPage:
    """What a page holds."""

    content: DraftContent
    photo_name: str | None


def read_page(title: str, markup: str, country: str) -> ReadPage:
    """Read the markup of a page, or say why it is refused."""
    summary, body = split_template(remove_hidden(markup), "recipe ?summary")
    body = re.sub(
        r"\{\{\s*(?:recipe|reflist|incomplete recipe)\s*\}\}|__[A-Z]+__", "", body, flags=re.I
    )
    if re.search(r"^\s*\{\||<table", body, re.M):
        raise PageRefusedError("table")
    ingredients: list[DraftIngredient] = []
    steps: list[DraftStep] = []
    (_, opening), *sections = split_sections(body)
    for heading, text in sections:
        name = heading.lower()
        if name.startswith("ingredient"):
            ingredients += _read_ingredients(text)
        elif name.startswith(_METHODS):
            steps += _read_steps(text)
    if not ingredients:
        raise PageRefusedError("no_ingredients")
    if not steps:
        raise PageRefusedError("no_method")
    photo = re.search(r"(?:File|Image)\s*:\s*([^|\]]+)", summary.get("image", ""), re.I)
    values = {
        "title": title.removeprefix("Cookbook:").strip(),
        "description": _describe(opening),
        "servings": read_servings(to_text(summary.get("servings", ""))),
        "difficulty": _DIFFICULTY.get(summary.get("difficulty", "")),
        "course": _read_course(to_text(summary.get("category", ""))),
        "countries": [country],
        "ingredients": ingredients,
        "steps": steps,
    } | read_times(summary.get("time", ""))
    try:
        content = DraftContent.model_validate(values)
    except ValueError as error:
        raise PageRefusedError("too_long") from error
    return ReadPage(content=content, photo_name=photo[1].strip() if photo else None)


def _read_course(category: str) -> str | None:
    """Return the kind of dish, when the category of the page says it."""
    found = (kind for words, kind in _COURSES.items() if re.search(words, category, re.I))
    return next(found, None)


def _read_lines(markup: str) -> list[tuple[str, str]]:
    """Return each line with its bullet: "#", "*", "=" for a heading, or nothing."""
    lines = []
    for raw in markup.splitlines():
        heading = re.fullmatch(r"\s*={3,}(.*?)={3,}\s*|;(.*)", raw)
        if heading:
            lines.append(("=", to_text(heading[1] or heading[2] or "").rstrip(":")))
            continue
        bullet, words = re.fullmatch(r"([#*:]*)(.*)", raw.strip(), re.S).groups()  # type: ignore[union-attr]
        text = to_text(words)
        if text:
            lines.append((bullet, text))
    return lines


def _read_ingredients(markup: str) -> list[DraftIngredient]:
    found = []
    section = ""
    for bullet, text in _read_lines(markup):
        if bullet == "=":
            section = text
        elif text.endswith(":"):
            section = text.rstrip(":")
        elif bullet:
            found.append(_check(text, section))
        else:
            # Words between the lines can change what they mean.
            raise PageRefusedError("free_text")
    return found


def _check(text: str, section: str) -> DraftIngredient:
    try:
        return read_ingredient(text, section)
    except ValueError as error:
        raise PageRefusedError("too_long") from error


def _read_steps(markup: str) -> list[DraftStep]:
    texts: list[str] = []
    part = ""
    for bullet, text in _read_lines(markup):
        if bullet == "=":
            part = text
        elif len(bullet) > 1 and texts:
            # A detail of the step above.
            texts[-1] = f"{texts[-1]} {text}"
        else:
            texts.append(f"{part}: {text}" if part else text)
            part = ""
    try:
        return [DraftStep(instruction=text, duration_seconds=read_timer(text)) for text in texts]
    except ValueError as error:
        raise PageRefusedError("too_long") from error


def _describe(markup: str) -> str:
    """Return the opening words, cut after a whole sentence."""
    lines = (raw.strip() for raw in re.split(r"\n\s*\n", markup))
    # A line that starts with "|" is a row of links to other pages.
    words = [to_text(line) for line in lines if line and not line.startswith(("|", "*", "{{"))]
    text = " ".join(words)
    if len(text) <= _LONGEST_DESCRIPTION:
        return text
    return text[: _LONGEST_DESCRIPTION + 1].rpartition(". ")[0] + "."
