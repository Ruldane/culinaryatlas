"""F06: who can see a photo, and when its files disappear."""

from collections.abc import Callable
from typing import Any
from uuid import UUID

import pytest
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import Settings
from app.infrastructure.storage import FileStore
from app.modules.accounts.models import Role
from app.modules.catalog.publication import retract
from app.modules.media.service import purge_unused
from tests.features.browser import Browser
from tests.features.catalog.recipes import AddRecipe
from tests.features.mailbox import Mailbox
from tests.features.people import Join
from tests.features.pictures import picture

Upload = Callable[[Browser], str]


@pytest.fixture
def upload(mailbox: Mailbox) -> Upload:
    def run(browser: Browser) -> str:
        media_id = browser.request("POST", "/media", content=picture()).json()["id"]
        mailbox.deliver()
        return str(media_id)

    return run


def photo_of(media_id: str, **changes: object) -> dict[str, object]:
    return {"media_id": media_id, "alt_text": "A round clay pot", "rights": "own"} | changes


def test_only_its_owner_and_an_administrator_see_an_unused_photo(
    join: Join, browser: Browser, upload: Upload
) -> None:
    ada, bob, chief = join("ada"), join("bob"), join("chief", Role.ADMINISTRATOR)
    address = f"/media/{upload(ada)}/small"

    codes = [person.get(address).status_code for person in (ada, bob, chief, browser)]

    assert codes == [200, 404, 200, 404]


def test_the_photo_of_a_published_recipe_is_public_until_the_recipe_is_withdrawn(
    db: Session, join: Join, browser: Browser, upload: Upload, add_recipe: AddRecipe
) -> None:
    media_id = upload(join())
    add_recipe(title="Waiting", published=False, photo=photo_of(media_id))
    assert browser.get(f"/media/{media_id}/small").status_code == 404
    recipe = add_recipe(photo=photo_of(media_id))

    first = browser.get(f"/media/{media_id}/small")
    again = browser.get(
        f"/media/{media_id}/small", headers={"If-None-Match": first.headers["etag"]}
    )

    assert first.status_code == 200
    assert first.headers["cache-control"] == "private, no-cache"
    assert (again.status_code, again.content) == (304, b"")
    retract(db, recipe)
    db.commit()
    assert browser.get(f"/media/{media_id}/small").status_code == 404


def test_a_recipe_shows_its_photo_with_the_credits(
    join: Join, browser: Browser, upload: Upload, add_recipe: AddRecipe
) -> None:
    credits = {
        "rights": "licensed",
        "attribution": "Someone",
        "license": "CC BY-SA 4.0",
        "license_url": "https://creativecommons.org/licenses/by-sa/4.0/",
        "source_url": "https://commons.wikimedia.org/wiki/File:Tagine.jpg",
    }
    photo = photo_of(upload(join()), **credits)
    recipe = add_recipe(photo=photo)
    add_recipe(title="Plain rice")

    detail = browser.get(f"/recipes/{recipe.slug}").json()
    shown = {item["title"]: item["photo"] for item in browser.get("/recipes").json()["items"]}

    assert detail["photo"] == photo
    assert shown == {
        "Chicken tagine": {"media_id": photo["media_id"], "alt_text": "A round clay pot"},
        "Plain rice": None,
    }


def test_unused_photos_disappear_with_their_files(
    db: Session,
    factory: sessionmaker[Session],
    feature_settings: Settings,
    scalar: Callable[..., Any],
    join: Join,
    mailbox: Mailbox,
    upload: Upload,
    add_recipe: AddRecipe,
) -> None:
    ada = join()
    used, unused, recent = upload(ada), upload(ada), upload(ada)
    add_recipe(photo=photo_of(used))
    store = FileStore(feature_settings)
    folder = scalar("SELECT folder FROM media_assets WHERE id = :id", id=UUID(unused))
    assert store.get(f"photos/{folder}/small.webp")
    assert store.get(f"incoming/{folder}") is None
    scalar(
        "WITH old AS (UPDATE media_assets SET created_at = now() - interval '8 days' "
        "WHERE id <> :recent RETURNING 1) SELECT count(*) FROM old",
        recent=UUID(recent),
    )
    db.commit()

    with factory.begin() as session:
        purge_unused(session)
    mailbox.deliver()

    codes = [ada.get(f"/media/{item}").status_code for item in (used, unused, recent)]
    assert codes == [200, 404, 200]
    assert store.get(f"photos/{folder}/small.webp") is None
