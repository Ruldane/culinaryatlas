"""Try the reading of photos: `python -m app.manage evaluate-photos <folder>`.

Each photo has a text file with the same name, that lists its foods, one a line. The photos stay
out of the repository: they show the kitchens of real people.
"""

from pathlib import Path

from app.ai.orchestration.meter import Meter
from app.ai.photos.service import read_photo
from app.ai.providers.base import ModelError
from app.modules.catalog.foods import words_of

SUFFIXES = {".jpg", ".jpeg", ".png", ".webp"}


def evaluate_photos(meter: Meter, folder: Path) -> str:
    """Return what was found, missed and invented, photo by photo."""
    lines, found, expected, wrong = [], 0, 0, 0
    for path in sorted(folder.iterdir()):
        if path.suffix.lower() not in SUFFIXES:
            continue
        foods = _names(path.with_suffix(".txt").read_text(encoding="utf-8").splitlines())
        try:
            answer = read_photo(meter, path.read_bytes())
        except ModelError as error:
            lines.append(f"- {path.name}: no answer ({error.code})")
            expected += len(foods)
            continue
        seen = _names([food["name"] for food in answer])
        ticked = _names([food["name"] for food in answer if food["sure"]])
        found, expected = found + len(foods & seen), expected + len(foods)
        # Only a wrong food that is ticked in advance can enter a pantry by mistake.
        wrong += len(ticked - foods)
        lines.append(f"- {path.name}: missed {sorted(foods - seen)}, added {sorted(seen - foods)}")
    header = f"{found} of {expected} foods found, {wrong} wrong foods ticked in advance"
    return "\n".join([header, *lines])


def _names(names: list[str]) -> set[str]:
    return {" ".join(words_of(name)) for name in names if name.strip()}
