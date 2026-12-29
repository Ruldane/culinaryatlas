"""F45: a recipe without its name."""

import pytest
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.modules.ghosts.clues import hide, judge, roots_of, write_clues
from tests.features.browser import error_code
from tests.features.catalog.recipes import AddRecipe
from tests.features.people import Join

PATH = "/me/ghost"


@pytest.mark.parametrize(
    ("guess", "title", "answer"),
    [
        ("chicken tagine", "Chicken tagine", "found"),
        ("Tagines of chicken", "Chicken tagine", "found"),
        ("creme brulee", "Crème brûlée", "found"),
        ("Cacio e pepe", "Cacio e pepe (pasta with cheese)", "found"),
        ("chiken tagine", "Chicken tagine", "found"),
        ("Tagine", "Chicken tagine", "close"),
        ("Lemon tart", "Chicken tagine", "no"),
    ],
)
def test_a_typing_error_is_forgiven_but_half_a_name_is_not(
    guess: str, title: str, answer: str
) -> None:
    assert judge(guess, title) == answer


def test_no_clue_says_the_name() -> None:
    secret = roots_of("Crème brûlée")

    assert hide("Whisk the cream, then the CREMES, until brulee.", secret) == (
        "Whisk the cream, then the …, until …."
    )


def test_the_clues_go_from_the_vaguest_to_the_clearest() -> None:
    clues = write_clues(
        "Chicken tagine", ["salt", "chicken thighs"], ["Morocco"], ["Brown the chicken."]
    )

    assert [(clue.kind, clue.text) for clue in clues] == [
        ("ingredient", "salt"),
        ("ingredient", "… thighs"),
        ("country", "Morocco"),
        ("step", "Brown the …."),
    ]


def test_a_ghost_speaks_little_by_little_then_is_named(join: Join, add_recipe: AddRecipe) -> None:
    add_recipe(title="Milk tagine", ingredients=[{"name": n} for n in ("salt", "milk", "saffron")])
    ada = join()

    met = ada.post(PATH)
    more = ada.post(f"{PATH}/clue").json()
    close = ada.post(f"{PATH}/guess", {"title": "tagine"}).json()
    read = ada.get(PATH)

    assert met.status_code == 201, met.text
    assert (len(met.json()["clues"]), len(more["clues"])) == (1, 2)
    assert met.json()["contains"] == ["milk"]
    assert (close["answer"], close["ghost"]["recipe"]) == ("close", None)
    # Nothing that the browser receives holds the name.
    assert "tagine" not in (met.text + read.text).lower()

    found = ada.post(f"{PATH}/guess", {"title": "Milk tagine"}).json()

    assert (found["answer"], found["ghost"]["recipe"]["slug"]) == ("found", "milk-tagine")
    page = ada.get(PATH).json()
    assert (page["ghost"], page["found"], page["escaped"]) == (None, 1, 0)


def test_the_clues_come_to_an_end(join: Join, add_recipe: AddRecipe) -> None:
    add_recipe()
    ada = join()
    ghost = ada.post(PATH).json()
    for _ in range(ghost["clues_left"]):
        ghost = ada.post(f"{PATH}/clue").json()

    refused = ada.post(f"{PATH}/clue")

    assert (ghost["clues_left"], error_code(refused)) == (0, "no_more_clues")


def test_a_person_who_gives_up_reads_the_name(join: Join, add_recipe: AddRecipe) -> None:
    add_recipe()
    ada = join()
    ada.post(PATH)

    told = ada.post(f"{PATH}/give-up").json()

    assert (told["status"], told["recipe"]["title"]) == ("escaped", "Chicken tagine")
    # The same recipe does not come back.
    assert error_code(ada.post(PATH)) == "no_ghost"


def test_one_ghost_at_a_time(join: Join, add_recipe: AddRecipe) -> None:
    add_recipe()
    add_recipe(title="Harira")
    ada = join()
    ada.post(PATH)

    assert error_code(ada.post(PATH)) == "ghost_waiting"
    assert join("eve").get(PATH).json()["ghost"] is None


def test_what_a_person_leaves_out_stays_out(join: Join, add_recipe: AddRecipe) -> None:
    add_recipe(title="Milk soup", ingredients=[{"name": n} for n in ("salt", "milk", "leek")])
    ada = join()
    assert ada.patch("/me/preferences", {"excluded_groups": ["milk"]}).status_code == 200

    assert error_code(ada.post(PATH)) == "no_ghost"


def test_a_ghost_whose_recipe_left_makes_room(
    join: Join, add_recipe: AddRecipe, db: Session
) -> None:
    add_recipe()
    ada = join()
    ada.post(PATH)
    db.execute(text("UPDATE recipes SET retracted_at = now()"))
    db.commit()
    add_recipe(title="Harira")

    assert ada.get(PATH).json()["ghost"] is None
    assert ada.post(f"{PATH}/clue").status_code == 404
    assert ada.post(PATH).status_code == 201
