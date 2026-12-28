"""The fixed rules on food safety."""

import pytest

from app.ai.safety import is_dangerous, notes_for
from app.modules.studio.content import DraftContent


@pytest.mark.parametrize(
    "text",
    ["Pressure canning of beans", "Keep the garlic in oil for weeks", "Cure the pork for 5 days"],
)
def test_dangerous_techniques_are_seen(text: str) -> None:
    assert is_dangerous(text)


@pytest.mark.parametrize(
    "text", ["Add the canned tomatoes", "Fry the garlic in the oil", "Leave the dough to rise"]
)
def test_everyday_cooking_is_not_dangerous(text: str) -> None:
    assert not is_dangerous(text)


@pytest.mark.parametrize(
    ("line", "note"),
    [
        ("chicken thighs", "poultry"),
        ("ground beef", "ground_meat"),
        ("beef chuck", "whole_meat"),
        ("salmon", "fish"),
        ("eggs", "eggs"),
    ],
)
def test_each_food_has_its_warning(line: str, note: str) -> None:
    content = DraftContent.model_validate({"ingredients": [{"name": line}]})

    assert notes_for("dinner", content) == [note, "allergens"]


def test_stock_eggplant_and_vegetables_have_no_meat_warning() -> None:
    lines = [{"name": name} for name in ("chicken stock", "eggplant", "carrots")]
    content = DraftContent.model_validate({"ingredients": lines})

    assert notes_for("dinner", content) == ["allergens"]


def test_the_request_itself_can_ask_for_care() -> None:
    assert notes_for("puree for my baby, allergic to milk", None) == ["vulnerable", "health"]
