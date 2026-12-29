"""The usual climate of each country, and which ones look like the sky of today."""

import json
from functools import cache
from pathlib import Path
from typing import Literal, NamedTuple

Sky = Literal["sun", "clouds", "rain", "snow"]

# Millimeters in a month, as the sky of a whole month: what separates dry, mild and wet.
_RAIN: dict[Sky, tuple[int, int]] = {
    "sun": (0, 50),
    "clouds": (30, 100),
    "rain": (100, 2000),
    "snow": (25, 2000),
}
# It snows when a month stays about this cold.
FREEZING = 2


class Month(NamedTuple):
    """The mean of a month over thirty years."""

    temperature: int
    rain: int


class Climate(NamedTuple):
    """The table, and where it comes from."""

    source: str
    credit: str
    license: str
    countries: dict[str, list[Month]]


@cache
def load_climate() -> Climate:
    """Read the table once."""
    text = Path(__file__).with_name("climate.json").read_text(encoding="utf-8")
    data = json.loads(text)
    return Climate(
        data["source"],
        data["credit"],
        data["license"],
        {
            code: [Month(*month) for month in zip(*columns, strict=True)]
            for code, columns in data["countries"].items()
        },
    )


def _distance(month: Month, temperature: int, sky: Sky) -> float:
    """Count degrees apart. A sky that does not fit weighs like many degrees."""
    low, high = _RAIN[sky]
    away = max(low - month.rain, month.rain - high, 0)
    cold = max(month.temperature - FREEZING, 0) * 2 if sky == "snow" else 0
    return abs(month.temperature - temperature) + min(away / 10, 15) + cold


def find_same_sky(
    temperature: int, sky: Sky, month: int, among: set[str]
) -> list[tuple[str, Month]]:
    """Return the countries whose usual month is the closest, the best first."""
    found = [
        (_distance(months[month - 1], temperature, sky), code, months[month - 1])
        for code, months in load_climate().countries.items()
        if code in among
    ]
    return [(code, usual) for _, code, usual in sorted(found)]
