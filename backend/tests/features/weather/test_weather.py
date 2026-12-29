"""F43: what people eat elsewhere under the same sky."""

import pytest

from tests.features.browser import Browser
from tests.features.catalog.recipes import AddRecipe

PATH = "/weather"


def ask(browser: Browser, **weather: object) -> dict[str, object]:
    query = "&".join(f"{name}={value}" for name, value in weather.items())
    response = browser.get(f"{PATH}?{query}")
    assert response.status_code == 200, response.text
    found: dict[str, object] = response.json()
    return found


def test_dishes_come_from_the_country_that_knows_this_weather(
    browser: Browser, add_recipe: AddRecipe
) -> None:
    add_recipe(title="Farikal", countries=["NO"], terms=[])
    add_recipe(title="Laksa", countries=["SG"], terms=[])

    cold = ask(browser, temperature=-4, sky="snow", month=1)["countries"]
    warm = ask(browser, temperature=28, sky="rain", month=1)["countries"]

    assert isinstance(cold, list)
    assert isinstance(warm, list)
    assert (cold[0]["code"], cold[0]["recipes"][0]["slug"]) == ("NO", "farikal")
    assert (warm[0]["code"], warm[0]["recipes"][0]["slug"]) == ("SG", "laksa")
    assert cold[0]["temperature"] < 0


def test_the_source_is_always_there(browser: Browser) -> None:
    empty = ask(browser, temperature=10, sky="clouds", month=4)

    assert empty["countries"] == []
    assert empty["credit"] == "Climatic Research Unit, University of East Anglia"


@pytest.mark.parametrize(
    "query", ["temperature=99&sky=sun&month=1", "temperature=9&sky=fog&month=1", "sky=sun&month=1"]
)
def test_a_weather_that_does_not_exist_is_refused(browser: Browser, query: str) -> None:
    assert browser.get(f"{PATH}?{query}").status_code == 422
