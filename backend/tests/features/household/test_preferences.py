"""F20, first part: what a household leaves out."""

import pytest

from tests.features.browser import Browser
from tests.features.people import Join

NOTHING = {
    "household_size": None,
    "excluded_groups": [],
    "excluded_foods": [],
    "appliances": [],
    "personal_suggestions": False,
}


def test_preferences_are_empty_until_they_are_saved(join: Join) -> None:
    ada = join()
    assert ada.get("/me/preferences").json() == NOTHING

    saved = ada.patch(
        "/me/preferences",
        {"excluded_groups": ["nuts", "milk", "nuts"], "excluded_foods": [" Coriander "]},
    )
    ada.patch("/me/preferences", {"household_size": 3, "appliances": ["oven"]})

    assert saved.status_code == 200
    assert ada.get("/me/preferences").json() == {
        "household_size": 3,
        "excluded_groups": ["nuts", "milk"],
        "excluded_foods": ["Coriander"],
        "appliances": ["oven"],
        "personal_suggestions": False,
    }
    ada.patch("/me/preferences", {"excluded_groups": [], "household_size": None})
    assert ada.get("/me/preferences").json()["excluded_groups"] == []


def test_preferences_are_private(join: Join, browser: Browser) -> None:
    join("ada").patch("/me/preferences", {"excluded_groups": ["fish"]})

    assert join("bob").get("/me/preferences").json() == NOTHING
    assert browser.get("/me/preferences").status_code == 401
    assert browser.patch("/me/preferences", {}).status_code == 401


@pytest.mark.parametrize(
    "change",
    [
        {"excluded_groups": ["poison"]},
        {"appliances": ["forge"]},
        {"household_size": 0},
        {"household_size": 21},
        {"excluded_foods": [""]},
        {"excluded_foods": ["x" * 61]},
        {"user_id": "someone"},
    ],
)
def test_wrong_values_are_refused(join: Join, change: dict[str, object]) -> None:
    assert join().patch("/me/preferences", change).status_code == 422
