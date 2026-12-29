"""F32: the steps of several dishes, for one pair of hands."""

from itertools import pairwise

from app.modules.catalog.models import RecipeStep, RecipeVersion
from app.modules.ideas.timeline import TimedStep, Work, measure, place


def hands(seconds: int) -> Work:
    return Work("Do", seconds, hands=True, estimated=True)


def alone(seconds: int) -> Work:
    return Work("Wait", seconds, hands=False, estimated=False)


def _show(steps: list[TimedStep]) -> list[tuple[int, int, int]]:
    return [(one.dish, one.step, one.starts_before) for one in steps]


def test_one_dish_ends_with_the_meal() -> None:
    assert _show(place([[hands(300), alone(1200)]])) == [(0, 1, 1500), (0, 2, 1200)]


def test_two_dishes_end_together_and_the_long_one_starts_first() -> None:
    steps = place([[hands(300), alone(600)], [hands(300), alone(3600)]])

    assert _show(steps) == [(1, 1, 3900), (1, 2, 3600), (0, 1, 900), (0, 2, 600)]


def test_the_hands_never_do_two_things_at_once() -> None:
    dishes = [[hands(200), alone(500), hands(100)], [hands(400), hands(100)], [hands(60)]]

    steps = [one for one in place(dishes) if one.hands]

    for first, second in pairwise(steps):
        assert first.starts_before - first.seconds >= second.starts_before
    for dish in range(3):
        numbers = [one.step for one in place(dishes) if one.dish == dish]
        assert numbers == sorted(numbers)


def test_the_times_of_the_recipe_are_kept_and_the_others_are_shared() -> None:
    version = RecipeVersion(prep_minutes=20, cook_minutes=60)
    version.steps = [
        RecipeStep(position=1, instruction="Cut."),
        RecipeStep(position=2, instruction="Brown."),
        RecipeStep(position=3, instruction="Simmer.", duration_seconds=3600),
    ]

    works = measure(version)

    assert [work.seconds for work in works] == [600, 600, 3600]
    assert [work.estimated for work in works] == [True, True, False]


def test_a_recipe_without_any_time_still_has_an_order() -> None:
    version = RecipeVersion()
    version.steps = [RecipeStep(position=1, instruction="Mix.")]

    assert [work.seconds for work in measure(version)] == [240]
