"""The fixed rules on what is left."""

from datetime import date

import pytest

from app.modules.catalog.keeping import Dish, Keeping, KeepNote, Kept, place, read_keeping


def read(title: str, *lines: str, steps: tuple[str, ...] = ("Simmer.",)) -> Keeping | None:
    return read_keeping(Dish(title, lines, steps))


@pytest.mark.parametrize(
    "title", ["Beef tartare", "Tiramisu", "Chocolate mousse", "Salmon poke bowl", "Mayonnaise"]
)
def test_raw_dishes_do_not_wait(title: str) -> None:
    assert read(title) is None


def test_a_dish_that_nothing_heats_does_not_wait() -> None:
    assert read("Cucumber bowl", "cucumber", steps=("Slice and dress.",)) is None
    assert read("Bowl", "cucumber", "1 raw egg yolk") is None
    assert read("Gratin", "potatoes", steps=("Faire cuire au four.",)) is not None


@pytest.mark.parametrize(
    ("line", "days", "note"),
    [
        ("200 g basmati rice", 1, KeepNote.RICE),
        ("rice vinegar", 2, None),
        ("rice noodles", 2, None),
        ("500 g cod", 1, KeepNote.FISH),
        ("prawns", 1, KeepNote.FISH),
        ("fish sauce", 2, None),
        ("fish stock", 2, None),
        ("beef", 2, None),
    ],
)
def test_rice_and_fish_wait_one_day(line: str, days: int, note: KeepNote | None) -> None:
    keeping = read("Stew", line)
    assert keeping is not None
    assert keeping.fridge_days == days
    assert keeping.notes == ((note,) if note else ())


def test_texture_is_told() -> None:
    fried = read("Fritters", "carrots", steps=("Deep-fry until crisp.",))
    creamy = read("Gratin", "potatoes", "double cream")
    assert fried
    assert fried.notes == (KeepNote.CRISP,)
    assert creamy
    assert creamy.notes == (KeepNote.FREEZER,)


def test_the_place_depends_on_the_days() -> None:
    keeping = Keeping(2, ())
    places = [place(keeping, date(2027, 1, 3), date(2027, 1, day)) for day in (3, 4, 5, 6)]
    assert places == [None, Kept.FRIDGE, Kept.FRIDGE, Kept.FREEZER]
