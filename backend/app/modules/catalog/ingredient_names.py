"""Find the common name of an ingredient behind the words of a recipe."""

import re

from app.modules.catalog.names import slugify

# These words say how the ingredient is cut or bought. They never make it another one:
# "smoked", "ground" or "milk" are not here, because they do.
_HARMLESS = frozenset(
    re.findall(
        r"\w+",
        "a an the of fresh freshly large medium small big whole chopped finely roughly coarsely "
        "thinly sliced diced minced grated peeled crushed ripe raw organic boneless skinless "
        "thigh breast fillet wing drumstick leaf clove stalk stick sprig bunch head piece "
        "cooked washed rinsed trimmed halved quartered cubed torn picked",
    )
)
# Here the leaf is the ingredient.
_LEAVES = {(plant, "leaf") for plant in ("bay", "curry", "lime", "vine", "banana")}
_PLURALS = {
    "leaves": "leaf",
    "loaves": "loaf",
    "halves": "half",
    "chilies": "chili",
    "chillies": "chilli",
}


def singular(word: str) -> str:
    """Return the singular of an English word, well enough for a kitchen."""
    if word in _PLURALS:
        return _PLURALS[word]
    if word.endswith("ies") and len(word) > 4:
        return f"{word[:-3]}y"
    if word.endswith(("oes", "ches", "shes", "sses", "xes")):
        return word[:-2]
    if len(word) > 2 and word.endswith("s") and not word.endswith(("ss", "us", "is")):
        return word[:-1]
    return word


def ingredient_key(name: str) -> str:
    """Return the same key for "Fresh tomatoes, chopped" and for "tomato".

    Of "butter or oil", the first one counts.
    """
    first = re.split(r",|\(|\s(?:and/)?or\s", name)[0]
    words = [singular(word) for word in slugify(first).split("-")]
    if tuple(words[-2:]) in _LEAVES:
        return "-".join(words[-2:])
    kept = [word for word in words if word not in _HARMLESS]
    return "-".join(kept or words)


def common_name(name: str) -> str:
    """Return a tidy name for the filter and the search."""
    return ingredient_key(name).replace("-", " ").capitalize() or name
