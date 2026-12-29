"""What the endpoints of the reminders return."""

from datetime import date
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

from app.modules.planning.schemas import Meal
from app.modules.reminders.rules import EarlyKind


class Today(BaseModel):
    """The day where the person is."""

    model_config = ConfigDict(extra="forbid")

    today: date


class CalendarOf(Today):
    """The language of the calendar."""

    language: Annotated[Literal["en", "fr"], Field()] = "en"


class Reminder(BaseModel):
    """Something to do before the day of a meal."""

    due: date
    kind: EarlyKind
    must: bool = Field(description="False: the recipe says that it is better, not needed.")
    late: bool = Field(description="Its day is over: the meal should wait, or be another one.")
    text: str = Field(description="The words of the recipe, or the name of what is frozen.")
    step: int | None = Field(description="The step of the recipe. Null: it is an ingredient.")
    meal: Meal


class Reminders(BaseModel):
    """What to do for the meals of the next days, the most urgent first."""

    items: list[Reminder]
