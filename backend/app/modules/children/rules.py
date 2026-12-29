"""Fixed rules on the steps of a recipe. No model, and a word that they do not know is never a yes.

The ages follow the advice of public extension services. See docs/delivery/CHOICES-4.md.
"""

from collections.abc import Iterable
from dataclasses import dataclass
from enum import IntEnum, StrEnum

from app.modules.catalog.foods import FoodGroup, read_foods
from app.modules.children import words


class Age(StrEnum):
    """Groups of ages. Under three years, a child looks on."""

    SMALL = "3-5"
    MIDDLE = "6-8"
    BIG = "9-12"


class Who(StrEnum):
    """Who does it. Even alone at it, a child always has an adult in the room."""

    CHILD = "child"
    TOGETHER = "together"
    ADULT = "adult"


class Danger(StrEnum):
    """Why a step is not for a child alone, the worst first."""

    BURNING = "burning"
    OVEN = "oven"
    HEAT = "heat"
    STILL_HOT = "still_hot"
    CHILI = "chili"
    KNIFE = "knife"
    MACHINE = "machine"
    RAW = "raw"
    WARM_DISH = "warm_dish"
    EGG = "egg"


class Job(StrEnum):
    """What a child can do."""

    WASH = "wash"
    TEAR = "tear"
    MIX = "mix"
    POUR = "pour"
    SPRINKLE = "sprinkle"
    MASH = "mash"
    KNEAD = "knead"
    SHAPE = "shape"
    SPREAD = "spread"
    COVER = "cover"
    MEASURE = "measure"
    SIFT = "sift"
    WHISK = "whisk"
    EGG = "egg"
    FOLD = "fold"
    FILL = "fill"


class _Level(IntEnum):
    CHILD = 0
    TOGETHER = 1
    ADULT = 2


_ADULT = (_Level.ADULT, _Level.ADULT, _Level.ADULT)
_HOT = (_Level.ADULT, _Level.ADULT, _Level.TOGETHER)
_SHARP = (_Level.ADULT, _Level.TOGETHER, _Level.TOGETHER)
_CLOSE = (_Level.TOGETHER, _Level.TOGETHER, _Level.TOGETHER)

_LEVELS = {
    Danger.BURNING: _ADULT,
    Danger.OVEN: _HOT,
    Danger.HEAT: _HOT,
    Danger.STILL_HOT: _HOT,
    Danger.CHILI: _HOT,
    Danger.KNIFE: _SHARP,
    Danger.MACHINE: _SHARP,
    Danger.RAW: _SHARP,
    Danger.WARM_DISH: _CLOSE,
    Danger.EGG: (_Level.TOGETHER, _Level.CHILD, _Level.CHILD),
}
_FIRE = {Danger.BURNING, Danger.OVEN, Danger.HEAT}
_FROM_THE_SEA = {FoodGroup.FISH, FoodGroup.CRUSTACEANS, FoodGroup.MOLLUSCS}
# Before that age, together.
_FROM_SIX = {Job.MEASURE, Job.SIFT, Job.WHISK, Job.EGG, Job.FOLD, Job.FILL}
_WHO = {_Level.CHILD: Who.CHILD, _Level.TOGETHER: Who.TOGETHER, _Level.ADULT: Who.ADULT}


@dataclass(frozen=True)
class Reading:
    """What the rules say of one step."""

    who: dict[Age, Who]
    dangers: tuple[Danger, ...]
    jobs: tuple[Job, ...]


def read_steps(steps: Iterable[str]) -> list[Reading]:
    """Read the steps in their order.

    A pan stays hot, and meat stays raw, after the words have changed.
    """
    readings = []
    hot = raw = False
    for step in steps:
        text = words.HARMLESS.sub(" ", step)
        dangers = _find_dangers(text)
        heats = bool(dangers & _FIRE)
        raw = not heats and (raw or Danger.RAW in dangers)
        # Another bowl never saw the fire, nor the meat.
        apart = words.APART.search(text) and not words.MOVED.search(text)
        if raw and not apart:
            dangers.add(Danger.RAW)
        if hot and not heats and not apart:
            calm = words.COLD.search(text) or words.TABLE.search(text)
            dangers.add(Danger.WARM_DISH if calm else Danger.STILL_HOT)
        readings.append(_judge(step, dangers))
        hot = heats or (hot and not words.COLD.search(text))
    return readings


def _find_dangers(text: str) -> set[Danger]:
    found = {Danger(name) for name, pattern in words.DANGERS.items() if pattern.search(text)}
    if read_foods(text).groups & _FROM_THE_SEA:
        found.add(Danger.RAW)
    return found


def _judge(step: str, dangers: set[Danger]) -> Reading:
    gentle = dangers <= {Danger.EGG}
    jobs = tuple(job for job in Job if gentle and words.JOBS[job].search(step))
    who = {}
    for place, age in enumerate(Age):
        level = max((_LEVELS[danger][place] for danger in dangers), default=_Level.CHILD)
        if gentle and (not jobs or (age is Age.SMALL and set(jobs) & _FROM_SIX)):
            level = _Level.TOGETHER
        who[age] = _WHO[level]
    return Reading(who, tuple(danger for danger in Danger if danger in dangers), jobs)
