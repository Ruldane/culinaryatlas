"""Lines of the imported pages, as people really write them."""

import pytest

from app.modules.imports.lines import read_ingredient, read_servings, read_timer, read_times
from app.modules.imports.wikitext import PageRefusedError, split_template, to_text


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("4 avocados", ("4", None, "avocados", "")),
        ("1 ½ tablespoons minced jalapeño", ("1.5", "tbsp", "minced jalapeño", "")),
        ("2\N{EN DASH}3 cloves of garlic, minced", ("2 - 3", "clove", "garlic", "minced")),
        ("500 grams (1.1 lbs) beef, cut", ("500", "g", "beef", "cut")),
        ("½ cup (40 g / 1.4 oz) breadcrumbs", ("0.5", "cup", "breadcrumbs", "")),
        ("2 tablespoons (packed) sugar", ("2", "tbsp", "sugar", "packed")),
        ("1 can (6 ounces) tomato paste", ("1", "can", "tomato paste", "")),
        ("Pepper, to taste", ("", None, "Pepper", "to taste")),
        ("1 serrano chile (optional)", ("1", None, "serrano chile", "optional")),
        ("About 10 peppers", ("10", None, "peppers", "")),
        # Not a clear quantity: all the words stay.
        ("1-inch piece of ginger", ("", None, "1-inch piece of ginger", "")),
        ("1 cup or 240 ml flour", ("", None, "1 cup or 240 ml flour", "")),
        ("1 x 400 g tin of tomatoes", ("", None, "1 x 400 g tin of tomatoes", "")),
        ("3 cloves", ("", None, "3 cloves", "")),
    ],
)
def test_an_ingredient_is_split_only_when_it_is_clear(
    text: str, expected: tuple[str, str | None, str, str]
) -> None:
    line = read_ingredient(text, "")
    assert (line.quantity, line.unit, line.name, line.note) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("30 minutes", {"total_minutes": 30}),
        ("Prep: 5 minutes<br/>Cooking: 1 hour 10 min", {"prep_minutes": 5, "cook_minutes": 70}),
        ("40\N{EN DASH}60 minutes", {}),
        ("Prep: 5 minutes<br>Rest: overnight", {}),
        ("", {}),
    ],
)
def test_times_are_kept_only_when_all_is_clear(text: str, expected: dict[str, int]) -> None:
    assert read_times(text) == expected


def test_a_range_of_servings_is_unknown() -> None:
    assert [read_servings(text) for text in ("4", "6 people", "4\N{EN DASH}12", "")] == [
        4,
        6,
        None,
        None,
    ]


@pytest.mark.parametrize(
    ("text", "seconds"),
    [
        ("Simmer for 20 minutes.", 1200),
        ("Rest for about 2 hours.", 7200),
        ("Fry for 2 minutes, then bake for 20 minutes.", None),
        ("Cook for 20\N{EN DASH}30 minutes.", None),
        ("Stir.", None),
    ],
)
def test_a_timer_needs_a_single_clear_wait(text: str, seconds: int | None) -> None:
    assert read_timer(text) == seconds


def test_markup_becomes_words() -> None:
    markup = "[[Cookbook:Onion]], ''fried'' at {{convert|180|C|F}} &amp; [https://a.b hot] <br> now"
    assert to_text(markup) == "Onion, fried at 180 C & hot now"
    assert to_text("[[File:a.jpg|thumb|An [[Cookbook:Egg|egg]]]] Eat") == "Eat"
    with pytest.raises(PageRefusedError, match="template"):
        to_text("{{mystery}}")


def test_a_template_keeps_the_bars_of_its_links() -> None:
    values, rest = split_template("a{{ box | Image = [[File:x.jpg|3px]] | N = 4 }}b", "box")
    assert (values, rest) == ({"image": "[[File:x.jpg|3px]]", "n": "4"}, "ab")
