"""F50: which steps cannot wait for the day of the meal. The sentences are those of real recipes."""

import pytest

from app.modules.reminders.rules import read_line, read_step


@pytest.mark.parametrize(
    ("words", "kind", "days", "must"),
    [
        ("Soak the beans in plenty of cold water overnight. Drain them.", "soak", 1, True),
        ("Soak the fenugreek seeds in the fridge for 12 hours, then drain.", "soak", 1, True),
        ("Cover the cod and soak it for 24 to 36 hours, changing the water.", "soak", 1, True),
        ("Soak the ham for 48 hours.", "soak", 2, True),
        ("Soak the chickpeas for 8 hours or overnight.", "soak", 1, True),
        ("The night before you plan to cook, wash the beans and soak them.", "soak", 1, True),
        (
            "Rub the paste into the chicken. Cover, leave it in the fridge overnight.",
            "chill",
            1,
            True,
        ),
        ("Let it marinate in the refrigerator for 2 hours, or overnight.", "marinate", 1, False),
        ("Cover and chill, better overnight, until the layers are firm.", "chill", 1, False),
        ("Let the batter sit uncovered overnight (about 12 hours).", "rest", 1, True),
        ("Thaw the shrimp in the fridge overnight.", "thaw", 1, True),
        ("La veille, mettez les pois chiches à tremper dans l'eau froide.", "soak", 1, True),
        ("Laissez mariner toute la nuit au frais.", "marinate", 1, True),
        (
            "Leave the dough to rise for 45-60 minutes. Some let it rise overnight.",
            "rest",
            1,
            False,
        ),
    ],
)
def test_a_long_wait_starts_the_day_before(words: str, kind: str, days: int, must: bool) -> None:
    early = read_step(words, None)

    assert early is not None
    assert (early.kind, early.days, early.must) == (kind, days, must)


@pytest.mark.parametrize(
    "words",
    [
        "Rinse the rice, soak it for 20 minutes and drain.",
        "Cover the beans with cold water and soak them for 4 hours, then drain.",
        "Bake for 6 hours, until the beans are creamy.",
        "Leave to simmer for 8 hours over a very low heat.",
        "In the morning, skim the fat of the stew, which has gelatinized overnight.",
        "It keeps in the fridge for up to 3 days.",
        "Take the veal chops out of the fridge 20 minutes ahead.",
        "Drain the soaked beans and boil them for 2 hours.",
    ],
)
def test_what_can_wait_makes_no_reminder(words: str) -> None:
    assert read_step(words, None) is None


def test_the_sentence_that_matters_is_kept() -> None:
    early = read_step("Chop the onion. Soak the beans overnight. Go to bed.", None)

    assert early is not None
    assert early.text == "Soak the beans overnight."


def test_the_time_of_the_step_counts_too() -> None:
    early = read_step("Cover and leave in the fridge.", 8 * 3600)

    assert early is not None
    assert (early.kind, early.days) == ("chill", 1)
    assert read_step("Roast in a very low oven.", 8 * 3600) is None


@pytest.mark.parametrize(
    ("line", "kind"),
    [
        ("200 g dried chickpeas, soaked overnight", "soak"),
        ("500 g frozen shrimp, thawed", "thaw"),
        ("200 g dried chickpeas", None),
        ("300 g frozen peas", None),
    ],
)
def test_a_line_of_the_ingredients_can_say_it(line: str, kind: str | None) -> None:
    early = read_line(line)

    assert (early.kind if early else None) == kind


def test_a_choice_in_the_line_is_not_an_order() -> None:
    early = read_line("400 g filo pastry, thawed if frozen")

    assert early is not None
    assert not early.must
