"""The texts of the school of gestures, kept beside the code."""

import json
from functools import cache
from pathlib import Path
from typing import Annotated, Literal

from pydantic import BaseModel, Field, TypeAdapter

Language = Literal["en", "fr"]


class Gesture(BaseModel):
    """One gesture of the kitchen."""

    id: str
    name: str
    words: Annotated[list[str], Field(description="How recipes write it.")]
    what: str
    how: Annotated[list[str], Field(description="Three movements, in order.")]
    watch: Annotated[str, Field(description="What goes wrong, or what hurts.")]


class GestureList(BaseModel):
    """All of them."""

    items: list[Gesture]


@cache
def list_gestures(language: Language) -> tuple[Gesture, ...]:
    """Return the gestures in one language, from the knife to the water bath."""
    text = Path(__file__).with_name(f"gestures_{language}.json").read_text(encoding="utf-8")
    return tuple(TypeAdapter(list[Gesture]).validate_python(json.loads(text)))
