"""The words of the printed book, and lines of ingredients as people read them."""

from decimal import Decimal

from app.infrastructure.paper import Language
from app.modules.catalog.schemas import IngredientItem, RecipeDetail

WORDS: dict[Language, dict[str, str]] = {
    "en": {
        "title": "Our family book", "count": "{n} recipes", "one": "1 recipe",
        "contents": "In this book", "people": "For {n}", "hours": "{h} h {m:02d}",
        "minutes": "{m} min", "ingredients": "What you need", "steps": "What you do",
        "notes": "From our kitchen", "next": "(continued)",
        "source": "From \u201c{title}\u201d, by {who}. License: {license}.",
        "changes": "Changed: {changes}.", "photo": "Photo: {who}. License: {license}.",
        "translated": "Translated by a machine.", "credits": "Thanks",
        "credits.text": "These recipes and photos come from people who let others share them. "
        "Their licenses still hold on paper: keep this page with the book.",
    },
    "fr": {
        "title": "Notre livre de famille", "count": "{n} recettes", "one": "1 recette",
        "contents": "Dans ce livre", "people": "Pour {n}", "hours": "{h} h {m:02d}",
        "minutes": "{m} min", "ingredients": "Ce qu\u2019il faut", "steps": "Ce qu\u2019on fait",
        "notes": "Dans notre cuisine", "next": "(suite)",
        "source": "D\u2019après « {title} », par {who}. Licence : {license}.",
        "changes": "Modifié : {changes}.", "photo": "Photo : {who}. Licence : {license}.",
        "translated": "Traduit par une machine.", "credits": "Merci",
        "credits.text": "Ces recettes et ces photos viennent de personnes qui en autorisent le "
        "partage. Leurs licences valent aussi sur le papier : gardez cette page avec le livre.",
    },
}  # fmt: skip

# One, and more than one. A unit that is not here never changes.
_UNITS: dict[Language, dict[str, tuple[str, str]]] = {
    "en": {
        "cup": ("cup", "cups"), "clove": ("clove", "cloves"), "slice": ("slice", "slices"),
        "sprig": ("sprig", "sprigs"), "bunch": ("bunch", "bunches"), "can": ("can", "cans"),
    },
    "fr": {
        "tbsp": ("c. à soupe", "c. à soupe"), "tsp": ("c. à café", "c. à café"),
        "cup": ("tasse", "tasses"), "clove": ("gousse", "gousses"),
        "slice": ("tranche", "tranches"), "sprig": ("brin", "brins"),
        "bunch": ("botte", "bottes"), "can": ("boîte", "boîtes"),
    },
}  # fmt: skip
_FRACTIONS = {"0.25": "¼", "0.5": "½", "0.75": "¾", "0.333": "⅓", "0.667": "⅔"}


def _write_number(value: Decimal, language: Language) -> str:
    whole, part = divmod(value, 1)
    sign = _FRACTIONS.get(f"{part.normalize():f}")
    if sign:
        return f"{whole or ''}{sign}"
    text = f"{value.normalize():f}"
    return text.replace(".", ",") if language == "fr" else text


def write_line(line: IngredientItem, language: Language) -> str:
    """Return one line of the list."""
    if line.quantity is None:
        return line.text
    amount = _write_number(line.quantity, language)
    if line.quantity_max is not None:
        joiner = " à " if language == "fr" else " to "
        amount += joiner + _write_number(line.quantity_max, language)
    unit = line.unit or ""
    # In French, one and a half is still singular.
    most = line.quantity_max or line.quantity
    many = most >= 2 if language == "fr" else most > 1
    unit = _UNITS[language].get(unit, (unit, unit))[many]
    text = " ".join(filter(None, [amount, unit, line.name]))
    return f"{text}, {line.note}" if line.note else text


def write_facts(recipe: RecipeDetail, words: dict[str, str]) -> str:
    """Return the people and the time, in one line."""
    facts = [country.name for country in recipe.countries]
    if recipe.servings:
        facts.append(words["people"].format(n=recipe.servings))
    if recipe.total_minutes:
        hours, minutes = divmod(recipe.total_minutes, 60)
        facts.append(words["hours" if hours else "minutes"].format(h=hours, m=minutes))
    return "  ·  ".join(facts)


def write_credits(recipe: RecipeDetail, translated: bool, words: dict[str, str]) -> list[str]:
    """Return who must be named, for the words and for the photo."""
    lines = []
    if recipe.source:
        source = recipe.source
        text = words["source"].format(
            title=source.title, who=source.attribution, license=source.license
        )
        changes = (
            words["changes"].format(changes=source.changes.rstrip(".")) if source.changes else ""
        )
        lines.append(" ".join(filter(None, [text, changes, source.url, source.license_url])))
    if translated:
        lines.append(words["translated"])
    photo = recipe.photo
    if photo and photo.rights == "licensed":
        text = words["photo"].format(who=photo.attribution, license=photo.license)
        lines.append(" ".join(filter(None, [text, photo.source_url, photo.license_url])))
    return lines
