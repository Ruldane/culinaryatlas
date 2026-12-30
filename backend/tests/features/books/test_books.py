"""F57: the family book, from the choice of the recipes to the printed pages."""

from decimal import Decimal
from typing import Any

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai.translation.models import RecipeTranslation
from app.infrastructure.paper import Language
from app.modules.accounts.models import Profile
from app.modules.catalog.models import Origin, Recipe
from app.modules.catalog.publication import retract
from app.modules.catalog.schemas import IngredientItem
from app.sitewide.books.words import write_line
from tests.features.accounts.test_api_tokens import FILL, HOUSEHOLD, call, create
from tests.features.browser import Browser, error_code
from tests.features.catalog.recipes import AddRecipe
from tests.features.homes.test_homes import move_in
from tests.features.mailbox import Mailbox
from tests.features.paper import watch_pages
from tests.features.people import Join
from tests.features.pictures import picture

BOOK, PDF, ADD = "/me/book", "/me/book/pdf", "/me/book/recipes"
SOURCE = {
    "title": "Cookbook:Shakshuka",
    "url": "https://example.org/shakshuka",
    "attribution": "The cooks of Example",
    "license": "CC BY-SA 4.0",
    "license_url": "https://example.org/license",
    "retrieved_at": "2026-12-28T10:00:00Z",
    "changes": "Shorter.",
}


def own(db: Session, recipe: Recipe, handle: str) -> None:
    recipe.owner_id = db.scalar(select(Profile.user_id).where(Profile.handle == handle))
    db.commit()


def slugs(page: dict[str, Any]) -> list[str]:
    return [one["slug"] for one in page["recipes"]]


def test_a_book_keeps_its_words_and_its_order(join: Join, add_recipe: AddRecipe) -> None:
    add_recipe()
    add_recipe(title="Jollof")
    ada, bob = join("ada"), join("bob")
    assert ada.get(BOOK).json()["recipes"] == []
    wanted = {"title": " Ours ", "dedication": "For Mina", "slugs": ["jollof", "chicken-tagine"]}

    page = ada.request("PUT", BOOK, json=wanted).json()

    assert (page["title"], page["dedication"], page["with_notes"]) == ("Ours", "For Mina", True)
    assert slugs(page) == slugs(ada.get(BOOK).json()) == ["jollof", "chicken-tagine"]
    assert bob.get(BOOK).json()["recipes"] == []
    assert slugs(ada.request("PUT", BOOK, json={"slugs": []}).json()) == []


def test_the_recipe_of_another_cook_is_not_printed(
    join: Join, add_recipe: AddRecipe, db: Session
) -> None:
    ada, bob = join("ada"), join("bob")
    own(db, add_recipe(title="Of Bob"), "bob")
    own(db, add_recipe(title="Licensed", source=SOURCE, origin=Origin.IMPORTED), "bob")
    add_recipe(title="Not public", published=False)

    for name in ("of-bob", "not-public", "nothing"):
        refused = ada.request("PUT", BOOK, json={"slugs": [name]})
        assert (refused.status_code, error_code(refused)) == (404, "not_printable")
    assert slugs(ada.request("PUT", BOOK, json={"slugs": ["licensed"]}).json()) == ["licensed"]
    assert bob.get(BOOK).json()["ideas"]["mine"][0]["mine"] is True

    # They now live together.
    move_in(ada, bob)
    assert slugs(ada.request("PUT", BOOK, json={"slugs": ["of-bob"]}).json()) == ["of-bob"]


def test_a_recipe_that_left_the_site_is_counted_and_not_printed(
    join: Join, add_recipe: AddRecipe, db: Session
) -> None:
    ada, recipe = join(), add_recipe()
    ada.request("PUT", BOOK, json={"slugs": ["chicken-tagine"]})
    retract(db, recipe)
    db.commit()

    page = ada.get(BOOK).json()

    assert (page["recipes"], page["gone"]) == ([], 1)
    refused = ada.post(PDF, {})
    assert (refused.status_code, error_code(refused)) == (409, "book_empty")


def test_the_book_is_printed_with_its_photo_its_notes_and_its_credits(
    join: Join, add_recipe: AddRecipe, mailbox: Mailbox, monkeypatch: pytest.MonkeyPatch
) -> None:
    ada = join()
    media_id = ada.request("POST", "/media", content=picture()).json()["id"]
    mailbox.deliver()
    photo = {"media_id": media_id, "alt_text": "A pot", "rights": "own"}
    add_recipe(photo=photo)
    add_recipe(title="Shakshuka", source=SOURCE, origin=Origin.IMPORTED, countries=["TN"])
    note = {"cooked_on": "2026-12-24", "rating": 5, "note": "Mina took the bowl."}
    kept = ada.post("/me/journal", {"slug": "shakshuka"} | note)
    assert kept.status_code == 201, kept.text
    book = {"title": "Ours", "dedication": "For Mina", "slugs": ["chicken-tagine", "shakshuka"]}
    ada.request("PUT", BOOK, json=book)
    pages = watch_pages(monkeypatch)

    answer = ada.post(PDF, {})

    assert answer.headers["content-type"] == "application/pdf"
    assert answer.headers["cache-control"] == "no-store"
    assert answer.content.startswith(b"%PDF")
    assert b"DCTDecode" in answer.content
    # Drawn twice: the second time, the numbers of the contents are known.
    pages[:] = pages[len(pages) // 2 :]
    text = ["\n".join(lines) for lines in pages]
    contents = next(page for page in text if "In this book" in page)
    tagine = next(n for n, page in enumerate(text) if "1.2 kg chicken thighs" in page)
    assert f"Chicken tagine\n{tagine + 1}" in contents
    whole = "\n".join(text)
    for words in (
        "Ours",
        "For Mina",
        "Mina took the bowl.",
        "The cooks of Example",
        "CC BY-SA 4.0",
    ):
        assert words in whole

    ada.request("PUT", BOOK, json=book | {"with_notes": False})
    pages[:] = [[]]
    ada.post(PDF, {})
    assert "Mina took" not in "\n".join(line for page in pages for line in page)


def test_a_long_recipe_goes_on_and_a_known_translation_is_used(
    join: Join, add_recipe: AddRecipe, db: Session, monkeypatch: pytest.MonkeyPatch
) -> None:
    steps = [{"instruction": f"Step {n}. " + "Stir it slowly. " * 12} for n in range(30)]
    recipe = add_recipe(steps=steps)
    db.add(
        RecipeTranslation(
            version_id=recipe.published_version_id,
            language="fr",
            status="succeeded",
            content={
                "title": "Tajine de poulet",
                "description": "Longuement mijoté.",
                "ingredients": [
                    {"name": "hauts de cuisse de poulet", "note": "", "section": ""},
                    {"name": "citron confit", "note": "", "section": ""},
                    {"name": "Sel, à volonté", "note": "", "section": ""},
                ],
                "steps": [f"Étape {n}." + " Remuez doucement." * 12 for n in range(30)],
            },
        )
    )
    db.commit()
    ada = join()
    ada.request("PUT", BOOK, json={"slugs": ["chicken-tagine"]})
    pages = watch_pages(monkeypatch)

    assert ada.post(PDF, {"language": "fr"}).status_code == 200

    lines = [line for page in pages for line in page]
    assert "1,2 kg hauts de cuisse de poulet" in lines
    assert "½ citron confit" in lines
    assert "Sel, à volonté" in lines
    assert "Notre livre de" in lines
    assert "Tajine de poulet (suite)" in lines
    assert "Traduit par une machine." in lines


def test_a_draft_is_printed_by_its_cook_only(join: Join) -> None:
    ada, bob = join("ada"), join("bob")
    draft = ada.post("/studio/recipes", {}).json()
    content = {
        "title": "Granny's soup",
        "ingredients": [{"name": "leeks", "quantity": "2"}],
        "steps": [{"instruction": "Cook."}],
    }
    address = f"/studio/recipes/{draft['id']}"
    ada.patch(address, {"revision": 1, "content": {"title": "Granny's soup"}})
    # A title alone is not a recipe yet.
    assert ada.get(BOOK).json()["ideas"]["mine"] == []
    assert ada.patch(address, {"revision": 2, "content": content}).status_code == 200
    [idea] = ada.get(BOOK).json()["ideas"]["mine"]

    assert (idea["title"], idea["mine"]) == ("Granny's soup", True)
    ada.request("PUT", BOOK, json={"slugs": [idea["slug"]]})
    assert ada.post(PDF, {}).status_code == 200
    assert bob.request("PUT", BOOK, json={"slugs": [idea["slug"]]}).status_code == 404


def test_a_program_adds_and_never_replaces(
    join: Join, add_recipe: AddRecipe, browser: Browser
) -> None:
    add_recipe()
    add_recipe(title="Jollof")
    ada = join()
    ada.request("PUT", BOOK, json={"title": "Ours", "slugs": ["chicken-tagine"]})
    token = create(ada, HOUSEHOLD, FILL)
    more = {"slugs": ["jollof", "chicken-tagine"], "title": "Theirs", "dedication": "Hello"}

    page = call(browser, token, ADD, more).json()

    assert (page["title"], page["dedication"]) == ("Ours", "Hello")
    assert slugs(page) == slugs(call(browser, token, BOOK).json()) == ["chicken-tagine", "jollof"]
    # The printed file holds private notes: it is only for the person.
    assert call(browser, token, PDF, {"language": "en"}).status_code == 401
    assert call(browser, create(ada, HOUSEHOLD), ADD, more).status_code == 403


def test_the_book_is_in_the_copy_of_the_data(join: Join, add_recipe: AddRecipe) -> None:
    add_recipe()
    ada = join()
    ada.request("PUT", BOOK, json={"title": "Ours", "slugs": ["chicken-tagine"]})

    copy = ada.get("/me/export").json()

    assert copy["family_book"][0]["title"] == "Ours"
    assert copy["family_book_recipes"] == [{"slug": "chicken-tagine", "position": 0}]


@pytest.mark.parametrize(
    ("quantity", "unit", "language", "written"),
    [
        ("1", "cup", "en", "1 cup rice"),
        ("2", "cup", "en", "2 cups rice"),
        ("1.5", "cup", "fr", "1½ tasse rice"),
        ("2", "tbsp", "fr", "2 c. à soupe rice"),
        ("0.2", "l", "fr", "0,2 l rice"),
        ("3", None, "en", "3 rice"),
    ],
)
def test_a_quantity_reads_as_people_write_it(
    quantity: str, unit: str | None, language: Language, written: str
) -> None:
    line = IngredientItem(
        section=None,
        quantity=Decimal(quantity),
        quantity_max=None,
        unit=unit,
        name="rice",
        note=None,
        text="",
    )
    assert write_line(line, language) == written
