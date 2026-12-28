"""What the lists say about an ingredient line, and above all what they refuse to say."""

import pytest

from app.modules.catalog.foods import FoodGroup, is_staple, read_foods, same_food


@pytest.mark.parametrize(
    ("line", "groups"),
    [
        ("200 g all-purpose flour, sifted", {"gluten"}),
        ("coconut milk", set()),
        ("milk", {"milk"}),
        ("peanut butter", {"peanuts"}),
        ("2 eggplants", set()),
        ("3 eggs, beaten", {"eggs"}),
        ("ground nutmeg", set()),
        ("rice flour", set()),
        ("buckwheat flour", set()),
        ("light soy sauce", {"soy", "gluten"}),
        ("dried shrimp", {"crustaceans"}),
        ("smoked bacon", {"meat", "pork"}),
        ("red wine", {"sulphites", "alcohol"}),
        ("red wine vinegar", {"sulphites"}),
        ("almond milk", {"nuts"}),
        ("butternut squash", set()),
        ("Crème fraîche", {"milk"}),
        ("butter beans", set()),
        ("fish sauce", {"fish"}),
        ("freshly grated Pecorino Romano", {"milk"}),
    ],
)
def test_the_groups_of_a_known_food(line: str, groups: set[str]) -> None:
    reading = read_foods(line)

    assert reading.groups == {FoodGroup(group) for group in groups}
    assert reading.checked


def test_the_whole_line_counts_when_it_offers_a_choice() -> None:
    reading = read_foods("olive oil or melted butter")

    assert reading.groups == {FoodGroup.MILK}
    assert reading.foods == ("oil", "butter")


@pytest.mark.parametrize(
    "line", ["curry powder", "vegetable stock", "grandma's secret mix", "", "2"]
)
def test_what_is_not_known_is_never_called_free_of_anything(line: str) -> None:
    assert not read_foods(line).checked


def test_a_prepared_food_still_tells_the_groups_that_it_always_has() -> None:
    reading = read_foods("smoked sausage")

    assert (reading.groups, reading.checked) == ({FoodGroup.MEAT}, False)


@pytest.mark.parametrize(
    ("wanted", "offered", "same"),
    [
        ("aubergine", "2 large eggplants, diced", True),
        ("chicken", "boneless chicken thighs", True),
        ("butter", "butter or oil", True),
        ("cheddar", "grated cheddar cheese", True),
        ("garam masala", "curry powder", False),
        ("cloves", "2 cloves of garlic", False),
        ("tomatoes", "tomato paste", False),
        ("bell pepper", "freshly ground black pepper", False),
        ("milk", "coconut milk", False),
        ("egg", "eggplant", False),
        ("", "salt", False),
    ],
)
def test_two_names_of_the_same_food(wanted: str, offered: str, same: bool) -> None:
    assert same_food(read_foods(wanted).foods, read_foods(offered).foods) is same


def test_staples_are_in_every_kitchen() -> None:
    assert is_staple(read_foods("salt and black pepper").foods)
    assert not is_staple(read_foods("salt or soy sauce").foods)
    assert not is_staple(())
