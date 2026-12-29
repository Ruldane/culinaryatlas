"""Read every file of classics as the site will read it."""

from collections import Counter

import pytest

from app.ai.safety import is_dangerous, words_to_remove
from app.modules.imports.classics import FOLDER, CountryClassics, read_country, to_draft
from app.modules.studio.content import complete

CODES = sorted(path.stem for path in FOLDER.glob("*.json"))


@pytest.fixture(scope="module")
def world() -> list[CountryClassics]:
    return [read_country(code) for code in CODES]


@pytest.mark.parametrize("code", CODES)
def test_a_country_can_be_loaded(code: str) -> None:
    country = read_country(code)

    assert country.country == code
    assert country.imports or country.recipes
    for classic in country.recipes:
        draft = to_draft(classic)
        assert code in classic.countries, classic.title
        assert complete(draft, None).title == classic.title
        assert words_to_remove(draft) == [], classic.title
        words = " ".join([classic.description, *(step.instruction for step in classic.steps)])
        assert not is_dangerous(words), classic.title
        assert not set("\u2013\u2014") & set(words), classic.title


def test_no_dish_comes_twice(world: list[CountryClassics]) -> None:
    titles = Counter(classic.title.lower() for one in world for classic in one.recipes)
    pages = Counter(page for one in world for page in one.imports)

    assert [name for name, count in (titles + pages).items() if count > 1] == []


def test_an_article_about_several_dishes_gives_no_photo(world: list[CountryClassics]) -> None:
    recipes = [classic for one in world for classic in one.recipes]
    uses = Counter(classic.wikipedia.lower() for classic in recipes)

    wrong = [
        classic.title
        for classic in recipes
        if classic.pictured
        and (uses[classic.wikipedia.lower()] > 1 or "cuisine" in classic.wikipedia.lower())
    ]
    assert wrong == []
