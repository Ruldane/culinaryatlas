"""Write the clues of a recipe without its name, and compare a guess with the name. No AI."""

import re
from collections.abc import Iterable
from difflib import SequenceMatcher
from typing import Literal

from app.modules.catalog.ingredient_names import singular
from app.modules.catalog.names import slugify
from app.modules.ghosts.schemas import Clue

MOST_FOODS = 10
MOST_STEPS = 4
# Words that name no dish.
SMALL = frozenset(
    """
    a an and the of with in on or from for to style le la les l de du des d au aux et en
    el los las y con al e i il di del della alla da
    """.split()  # noqa: SIM905
)
SAME, NEAR = 0.86, 0.6
WORD = re.compile(r"[^\W_]+")


def roots_of(text: str) -> set[str]:
    """Return the words that count, without accents and in the singular."""
    return {singular(word) for word in slugify(text).split("-") if word and word not in SMALL}


def hide(text: str, secret: set[str]) -> str:
    """Replace the words that would give the name away."""
    return WORD.sub(lambda word: "…" if roots_of(word[0]) & secret else word[0], text)


def write_clues(
    title: str, foods: Iterable[str], countries: Iterable[str], steps: Iterable[str]
) -> list[Clue]:
    """Return the clues, the vaguest first. The foods come with the most common ones first."""
    secret = roots_of(title)
    clues = [
        Clue(kind="ingredient", text=hide(food, secret))
        for food in list(dict.fromkeys(foods))[-MOST_FOODS:]
    ]
    if where := ", ".join(countries):
        clues.append(Clue(kind="country", text=where))
    clues += [Clue(kind="step", text=hide(step, secret)) for step in list(steps)[:MOST_STEPS]]
    return clues


def judge(guess: str, title: str) -> Literal["found", "close", "no"]:
    """Compare a guess with the name. An accent, a plural or a typing error is forgiven."""
    # "Cacio e pepe (pasta with cheese)": the first name is enough.
    short = re.sub(r"\([^)]*\)", "", title)
    best = 0.0
    for name in {title, short}:
        if roots_of(guess) == roots_of(name):
            return "found"
        best = max(best, SequenceMatcher(None, slugify(guess), slugify(name)).ratio())
    if best >= SAME:
        return "found"
    return "close" if best >= NEAR or roots_of(guess) & roots_of(title) else "no"
