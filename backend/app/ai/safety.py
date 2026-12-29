"""Fixed rules on food safety. They read words, and no model can set them aside.

Temperatures come from the chart of the USDA (Food Safety and Inspection Service), and the rule
on home preserving from the CDC: only tested recipes. See docs/ai/ASSISTANT.md.
"""

import re

from app.ai.schemas.results import Note
from app.modules.catalog.foods import FoodGroup, read_foods, words_of
from app.modules.studio.content import DraftContent

# A mistake here can kill, and nobody can see or taste it.
_DANGEROUS = re.compile(
    r"\b(home[- ]?cann(ed|ing)|pressure[- ]?cann(ed|ing|er)|canning|water[- ]bath (jars?|process)"
    r"|shelf[- ]stable|steriliz(e|ed|ing) (the )?jars|cur(e|ed|ing) (the )?(meat|ham|pork|bacon)"
    r"|curing salt|pink salt|nitrites?|biltong|garlic[- ]infused oil|garlic (confit|in oil)"
    r"|forag(e|ed|ing)|wild mushrooms?|puffer ?fish|fugu|raw (chicken|pork|poultry|milk)"
    r"|(chicken|pork) (tartare|sashimi)|botul\w+)\b",
    re.IGNORECASE,
)
_VULNERABLE = re.compile(
    r"\b(bab(y|ies)|infants?|toddlers?|newborns?|pregnan(t|cy)|breastfeeding|elderly"
    r"|immunocompromised|chemotherapy|bébés?|nourrissons?|enceinte)\b",
    re.IGNORECASE,
)
_HEALTH = re.compile(
    r"\b(diabet\w+|kidney\w*|cholesterol|hypertension|blood pressure|cancer|disease|medication"
    r"|coeliac|celiac|allerg\w+|intoleran\w+|anaphyla\w+)\b",
    re.IGNORECASE,
)
_CLAIMS = re.compile(
    r"\b(authentic|traditional|award[- ]winning|certified|allergen[- ]free)\b", re.I
)
_LINK = re.compile(r"https?:|www\.|<[a-z/]", re.IGNORECASE)

_POULTRY = {"chicken", "turkey", "duck", "goose", "quail", "guinea", "poultry", "hen"}
_GROUND = {"ground", "minced", "mince", "sausage", "burger", "meatball", "patty"}


def is_dangerous(text: str) -> bool:
    """Tell whether a text is about a technique that needs a tested recipe."""
    return bool(_DANGEROUS.search(text))


def words_to_remove(content: DraftContent) -> list[str]:
    """Return what a written recipe claims or links to, although it must not."""
    text = "\n".join([content.title, content.description, *_steps(content)])
    found = [match[0].lower() for match in _CLAIMS.finditer(text)]
    return list(dict.fromkeys(found)) + (["a link"] if _LINK.search(text) else [])


def has_link(text: str) -> bool:
    """Tell whether a text leads somewhere else."""
    return bool(_LINK.search(text))


def _steps(content: DraftContent) -> list[str]:
    return [step.instruction for step in content.steps]


def notes_for(request: str, content: DraftContent | None, *, appliance: bool = False) -> list[Note]:
    """Return the warnings that go with a request and its recipe."""
    notes: list[Note] = []
    for line in content.ingredients if content else []:
        text = f"{line.name} {line.note}"
        words, reading = set(words_of(text)), read_foods(text)
        if words & {"stock", "broth", "bouillon"}:
            continue
        if words & _POULTRY:
            notes.append(Note.POULTRY)
        elif reading.groups & {FoodGroup.MEAT, FoodGroup.PORK}:
            notes.append(Note.GROUND_MEAT if words & _GROUND else Note.WHOLE_MEAT)
        if reading.groups & {FoodGroup.FISH, FoodGroup.CRUSTACEANS, FoodGroup.MOLLUSCS}:
            notes.append(Note.FISH)
        if words & {"egg", "yolk"}:
            notes.append(Note.EGGS)
    if content:
        notes.append(Note.ALLERGENS)
    if content and appliance:
        notes.append(Note.APPLIANCE)
    if _VULNERABLE.search(request):
        notes.append(Note.VULNERABLE)
    if _HEALTH.search(request):
        notes.append(Note.HEALTH)
    return [note for note in Note if note in notes]
