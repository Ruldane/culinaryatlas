"""Instructions of the model, one file per task. The first line of a file is its version."""

from dataclasses import dataclass
from functools import cache
from pathlib import Path


@dataclass(frozen=True)
class Prompt:
    """The instructions of one task."""

    version: str
    text: str


@cache
def read_prompt(name: str) -> Prompt:
    """Return the instructions of a task, after the rules that all tasks share."""
    folder = Path(__file__).parent
    first, _, text = (folder / f"{name}.md").read_text(encoding="utf-8").partition("\n")
    shared, _, rules = (folder / "shared.md").read_text(encoding="utf-8").partition("\n")
    return Prompt(f"{name}-{first.strip()}.{shared.strip()}", f"{rules.strip()}\n\n{text.strip()}")
