"""What the calls cost, in millionths of a dollar."""

from dataclasses import dataclass

from app.ai.providers.base import Usage


@dataclass(frozen=True)
class Price:
    """Dollars for a million tokens, which is also micro-dollars for one."""

    input: float
    output: float
    cache_read: float
    cache_write: float


# Prices of December 2026. Writing to the cache costs a quarter more than reading the text.
PRICES = {
    "claude-opus-5-6": Price(4, 20, 0.2, 5),
    "claude-sonnet-5-6": Price(2, 10, 0.1, 2.5),
}
# Another model may answer when the first one declines. The highest price is then assumed.
UNKNOWN = Price(8, 40, 0.8, 10)
FREE = Price(0, 0, 0, 0)
# Ten dollars for a thousand searches, whatever the model.
WEB_SEARCH = 10_000


def cost_micros(usage: Usage) -> int:
    """Return the price of a call, rounded up."""
    price = FREE if usage.model == "fake" else PRICES.get(usage.model, UNKNOWN)
    total = (
        usage.input_tokens * price.input
        + usage.output_tokens * price.output
        + usage.cache_read_tokens * price.cache_read
        + usage.cache_write_tokens * price.cache_write
        + usage.web_searches * WEB_SEARCH
    )
    return -int(-total // 1)
