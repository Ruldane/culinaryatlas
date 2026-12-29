"""Find the long waits in the words of a recipe, in English and in French. No AI."""

import math
import re
from dataclasses import dataclass
from enum import StrEnum

# Shorter than this, it can start on the day itself.
LONG_HOURS = 6
DAY = 24


class EarlyKind(StrEnum):
    """What to do before."""

    THAW = "thaw"
    SOAK = "soak"
    MARINATE = "marinate"
    CHILL = "chill"
    REST = "rest"


@dataclass(frozen=True)
class Early:
    """Something to do some days before."""

    kind: EarlyKind
    days: int
    must: bool
    text: str


def _any(*words: str) -> re.Pattern[str]:
    return re.compile(rf"\b(?:{'|'.join(words)})", re.IGNORECASE)


_NIGHT = _any(
    "overnight",
    "(?:the )?(?:day|night|evening) before",
    "a day ahead",
    "toute (?:la|une) nuit",
    "une nuit",
    "la veille",
)
# The order counts: beans that soak in the fridge soak.
_KINDS = (
    (EarlyKind.THAW, _any("thaw", "defrost", "décongel")),
    (EarlyKind.SOAK, _any(r"soak(?:ing)?\b", "tremp")),
    (EarlyKind.MARINATE, _any("marinat", "marine", "brine", "marin")),
    (EarlyKind.CHILL, _any("chill", "fridge", "refrigerat", "réfrigér", "frigo", "au frais")),
    (
        EarlyKind.REST,
        _any("rest", "sit", "rise", "rising", "ferment", "leave", "set aside", "stand", "repos"),
    ),
)
_COOKING = _any("bake", "simmer", "boil", "cook", "roast", "braise", "smoke", "cuire", "mijot")
# It is already done, or it speaks of what is left.
_NOT_NOW = _any(
    r"in the morning",
    r"(?:the )?next (?:day|morning)",
    r"le lendemain",
    r"left ?overs?",
    r"keeps\b",
    r"will keep",
    r"can (?:be )?(?:kept?|stored?|made)",
    r"up to",
    r"se conserve",
)
_MAY = _any(
    r"better",
    "ideally",
    "prefer",
    "if (?:possible|you|preparing)",
    "for best",
    "some ",
    "de préférence",
)
_HOURS = re.compile(r"(\d+)(?:\s*(?:-|\u2013|to|à|or)\s*\d+)?\s*(?:hours?|hrs?|heures?|h)\b", re.I)
_READY = _any("soaked", "thawed", "defrosted", "trempés?", "trempées?", "décongelée?s?")
_CHOICE = _any(r"if\b", r"or\b", r"fresh\b", r"ou\b")
_SENTENCE = re.compile(r"(?<=[.!?;])\s+")


def read_step(instruction: str, seconds: int | None) -> Early | None:
    """Return what a step asks for some days before, or nothing."""
    for sentence in _SENTENCE.split(instruction.strip()):
        found = _read_sentence(sentence)
        if found:
            return found
    hours = (seconds or 0) // 3600
    kind = _kind_of(instruction)
    if hours < LONG_HOURS or kind is None or _COOKING.search(instruction):
        return None
    return Early(kind, _days(hours), must=True, text=instruction.strip())


def read_line(line: str) -> Early | None:
    """Return what a line of the ingredients says is done: soaked overnight, thawed."""
    if not _READY.search(line):
        return None
    if re.search(r"thawed|defrosted|décongel", line, re.I):
        # "Thawed if frozen", or a fresh one: the shop decides.
        return Early(EarlyKind.THAW, 1, must=not _CHOICE.search(line), text=line)
    hours = _hours(line)
    if not _NIGHT.search(line) and (hours or 0) < LONG_HOURS:
        return None
    return Early(EarlyKind.SOAK, _days(hours or 0), must=True, text=line)


def _read_sentence(sentence: str) -> Early | None:
    if _NOT_NOW.search(sentence):
        return None
    night, hours, kind = _NIGHT.search(sentence), _hours(sentence), _kind_of(sentence)
    if night:
        # "2 hours, or overnight" and "better overnight" leave the choice.
        must = not _MAY.search(sentence) and (hours is None or hours >= LONG_HOURS)
        days = _days(hours or 0)
        return Early(kind or EarlyKind.REST, days, must=must, text=sentence)
    if (hours or 0) < LONG_HOURS or kind is None or _COOKING.search(sentence):
        return None
    return Early(kind, _days(hours or 0), must=not _MAY.search(sentence), text=sentence)


def _kind_of(words: str) -> EarlyKind | None:
    return next((kind for kind, pattern in _KINDS if pattern.search(words)), None)


def _hours(words: str) -> int | None:
    # Of "24 to 36 hours", the first is enough.
    found = [int(match[1]) for match in _HOURS.finditer(words)]
    return max(found, default=None)


def _days(hours: int) -> int:
    return max(1, math.ceil(hours / DAY))
