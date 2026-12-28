"""The common name behind the words of a recipe."""

import pytest

from app.modules.catalog.ingredient_names import common_name, ingredient_key


@pytest.mark.parametrize(
    ("name", "key"),
    [
        ("Fresh tomatoes, chopped", "tomato"),
        ("tomato", "tomato"),
        ("chicken thighs", "chicken"),
        ("cloves of garlic", "garlic"),
        ("Cloves", "clove"),
        ("bay leaves", "bay-leaf"),
        ("basil leaves", "basil"),
        ("cherries", "cherry"),
        ("hummus", "hummus"),
        ("swiss cheese (grated)", "swiss-cheese"),
    ],
)
def test_finds_the_ingredient(name: str, key: str) -> None:
    assert ingredient_key(name) == key


@pytest.mark.parametrize("name", ["coconut milk", "chicken stock", "peanut butter", "ground beef"])
def test_never_turns_an_ingredient_into_another_one(name: str) -> None:
    assert ingredient_key(name) == name.replace(" ", "-")


def test_writes_a_tidy_name() -> None:
    assert common_name("fresh sweet potatoes") == "Sweet potato"
