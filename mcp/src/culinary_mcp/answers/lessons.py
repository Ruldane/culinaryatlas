"""What the tools about gestures and children answer."""

from typing import Literal

from pydantic import BaseModel, Field

Age = Literal["3-5", "6-8", "9-12"]


class GestureName(BaseModel):
    """A gesture, in one line."""

    id: str
    name: str
    what: str


class Gesture(GestureName):
    """One gesture of the kitchen, explained."""

    words: list[str] = Field(description="How recipes write it.")
    how: list[str] = Field(description="Three movements, in order.")
    watch: str = Field(description="What goes wrong, or what hurts.")


class GestureList(BaseModel):
    """What the API gives: all of them, explained."""

    items: list[Gesture]


class GestureNames(BaseModel):
    """The gestures that the site can explain."""

    items: list[GestureName]


class ChefStep(BaseModel):
    """One step, and who does it."""

    position: int
    instruction: str
    who: dict[Age, Literal["child", "together", "adult"]]
    dangers: list[str] = Field(description="Why it is not for a child alone.")
    jobs: list[str] = Field(description="What the child can do.")


class LittleChefs(BaseModel):
    """A recipe shared between a child and an adult. Fixed rules, not a promise of safety."""

    slug: str
    title: str
    steps: list[ChefStep]
