"""F55: what a child can do in each step, and what stays with the adult."""

import pytest

from app.modules.children.rules import Age, Danger, Job, Who, read_steps
from tests.features.browser import Browser
from tests.features.catalog.recipes import AddRecipe

SMALL, MIDDLE, BIG = Age.SMALL, Age.MIDDLE, Age.BIG
A, T, C = Who.ADULT, Who.TOGETHER, Who.CHILD


def who(*steps: str) -> list[tuple[Who, Who, Who]]:
    return [(one.who[SMALL], one.who[MIDDLE], one.who[BIG]) for one in read_steps(steps)]


@pytest.mark.parametrize(
    ("step", "expected"),
    [
        ("Wash the lettuce and tear the leaves.", (C, C, C)),
        ("Mix the flour and the sugar in a bowl.", (C, C, C)),
        ("Whisk the eggs with the milk.", (T, C, C)),
        ("Mélanger la farine et le sucre.", (C, C, C)),
        ("Chop the onions finely.", (A, T, T)),
        ("Hacher les oignons.", (A, T, T)),
        ("Grate the cheese.", (A, T, T)),
        ("Blend until smooth.", (A, T, T)),
        ("Cut the raw chicken into cubes.", (A, T, T)),
        # From the real recipes: no word of danger, and still not for small hands.
        ("Mix the pork with the soy sauce.", (A, T, T)),
        ("Wash the chicken and pat it dry.", (A, T, T)),
        ("Cover the clams with cold water.", (A, T, T)),
        ("Mélanger la viande et les épices.", (A, T, T)),
        ("Stir in the chicken stock and the fish sauce.", (C, C, C)),
        ("Soften the onion in half of the butter.", (A, A, T)),
        ("Cover the chilies with the vinegar.", (A, A, T)),
        ("Press the chile flakes on the cheese.", (C, C, C)),
        ("Rub the snapper with the lime juice.", (A, T, T)),
        ("Pulse until the dough holds together.", (A, T, T)),
        ("Stir in the egg.", (T, C, C)),
        ("Chop the fresh chilies.", (A, A, T)),
        ("Simmer for 20 minutes.", (A, A, T)),
        ("Faire mijoter 20 minutes.", (A, A, T)),
        ("Bake until golden.", (A, A, T)),
        ("Heat the oven to 200 C.", (A, A, T)),
        ("Deep-fry the fritters in hot oil.", (A, A, A)),
        ("Flambé with the rum.", (A, A, A)),
        ("Boil the sugar to a dark caramel.", (A, A, A)),
        # A word that the rules do not know is never a yes.
        ("Do as your grandmother did.", (T, T, T)),
    ],
)
def test_who_does_a_step(step: str, expected: tuple[Who, Who, Who]) -> None:
    assert who(step) == [expected]


def test_words_that_only_look_hot() -> None:
    assert who("Mix the baking powder, the brown sugar and the flour.") == [(C, C, C)]
    assert who("Spread the cookie dough on a baking sheet.") == [(C, C, C)]


def test_a_pan_stays_hot_after_the_words_have_changed() -> None:
    seen = who(
        "Heat the oil in a pan.",
        "Stir in the tomatoes.",
        "In another bowl, mix the yogurt and the herbs.",
        "Sprinkle with parsley and serve.",
        "Let it cool completely.",
        "Spread the cream on top.",
    )

    assert seen == [(A, A, T), (A, A, T), (C, C, C), (T, T, T), (T, T, T), (C, C, C)]


def test_raw_meat_stays_raw_when_it_is_no_longer_named() -> None:
    seen = who(
        "Mix the beef with the ginger.",
        "Shape 6 large balls.",
        "In another bowl, mix the flour and the salt.",
        "Fry the balls.",
        "Serve with the salad.",
    )

    assert seen == [(A, T, T), (A, T, T), (C, C, C), (A, A, T), (T, T, T)]


def test_the_reason_and_the_job_are_said() -> None:
    first, second = read_steps(["Chop the onions and fry them.", "Pour the milk and stir."])

    assert first.dangers == (Danger.HEAT, Danger.KNIFE)
    assert first.jobs == ()
    assert second.dangers == (Danger.STILL_HOT,)
    egg = read_steps(["Beat the eggs."])[0]
    assert (egg.dangers, egg.jobs) == ((Danger.EGG,), (Job.WHISK,))
    assert read_steps(["Wash the rice, then stir."])[0].jobs == (Job.WASH, Job.MIX)


def test_a_reader_asks_for_a_recipe(browser: Browser, add_recipe: AddRecipe) -> None:
    add_recipe(steps=[{"instruction": "Mix all in a bowl."}, {"instruction": "Bake it."}])

    answer = browser.get("/recipes/chicken-tagine/little-chefs")

    assert answer.status_code == 200, answer.text
    first, second = answer.json()["steps"]
    assert first == {
        "position": 1,
        "instruction": "Mix all in a bowl.",
        "who": {"3-5": "child", "6-8": "child", "9-12": "child"},
        "dangers": [],
        "jobs": ["mix"],
    }
    assert second["who"] == {"3-5": "adult", "6-8": "adult", "9-12": "together"}
    assert browser.get("/recipes/nothing/little-chefs").status_code == 404
