"""The price of a basket, in one sentence for the printed list."""

from app.infrastructure.paper import Language
from app.modules.shops.schemas import Estimate

WORDS: dict[Language, tuple[str, str]] = {
    "en": (
        "{shop}: about {total} {currency}, an estimate and not the price at the till.",
        "Not counted, because their price is not known: {names}.",
    ),
    "fr": (
        "{shop} : environ {total} {currency}, une estimation et non le prix en caisse.",
        "Non compté, car le prix n'est pas connu : {names}.",
    ),
}


def write_estimate(estimate: Estimate | None, language: Language) -> str | None:
    """Return the sentence, or nothing when no price is known."""
    if estimate is None or not estimate.foods:
        return None
    price, missing = WORDS[language]
    total = f"{estimate.total:.2f}"
    text = price.format(
        shop=estimate.shop.name,
        total=total.replace(".", ",") if language == "fr" else total,
        currency=estimate.shop.currency,
    )
    names = ", ".join(food.name for food in estimate.missing)
    return f"{text} {missing.format(names=names)}" if names else text
