"""The reminders as a calendar file (RFC 5545), for the alarm of a phone."""

from collections.abc import Sequence
from datetime import UTC, datetime
from uuid import NAMESPACE_URL, uuid5

from app.modules.reminders.rules import EarlyKind
from app.modules.reminders.schemas import Reminder

NAMES = {
    "en": {
        EarlyKind.THAW: "Take out of the freezer",
        EarlyKind.SOAK: "Soak",
        EarlyKind.MARINATE: "Marinate",
        EarlyKind.CHILL: "Prepare and chill",
        EarlyKind.REST: "Prepare and leave to rest",
    },
    "fr": {
        EarlyKind.THAW: "Sortir du congélateur",
        EarlyKind.SOAK: "Faire tremper",
        EarlyKind.MARINATE: "Faire mariner",
        EarlyKind.CHILL: "Préparer et mettre au frais",
        EarlyKind.REST: "Préparer et laisser reposer",
    },
}
LONGEST_LINE = 75


def write_calendar(reminders: Sequence[Reminder], language: str) -> str:
    """Write one event of a quarter of an hour, at seven in the evening, for each reminder."""
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Culinary Atlas//Reminders//EN"]
    for one in reminders:
        if one.late or one.meal.recipe is None:
            continue
        # The hour has no zone: it is seven where the phone is.
        day = one.due.strftime("%Y%m%d")
        summary = f"{NAMES[language][one.kind]}: {one.meal.recipe.title}"
        lines += [
            "BEGIN:VEVENT",
            f"UID:{uuid5(NAMESPACE_URL, f'{one.meal.id}/{one.kind}/{one.step}/{one.text}')}",
            f"DTSTAMP:{stamp}",
            f"DTSTART:{day}T190000",
            "DURATION:PT15M",
            f"SUMMARY:{_escape(summary)}",
            f"DESCRIPTION:{_escape(one.text)}",
            "BEGIN:VALARM",
            "ACTION:DISPLAY",
            "TRIGGER:PT0M",
            f"DESCRIPTION:{_escape(summary)}",
            "END:VALARM",
            "END:VEVENT",
        ]
    lines.append("END:VCALENDAR")
    return "".join(f"{_fold(line)}\r\n" for line in lines)


def _escape(text: str) -> str:
    for mark in ("\\", ";", ","):
        text = text.replace(mark, f"\\{mark}")
    return " ".join(text.split())


def _fold(line: str) -> str:
    """Cut a line at 75 bytes, never inside a letter."""
    parts, size = [""], 0
    for letter in line:
        weight = len(letter.encode())
        if size + weight > LONGEST_LINE:
            parts.append(" ")
            size = 1
        parts[-1] += letter
        size += weight
    return "\r\n".join(parts)
