"""F22: read the foods of a photo, for the person to confirm."""

from collections.abc import Callable
from decimal import Decimal
from io import BytesIO
from pathlib import Path
from typing import Any

import pytest
from PIL import Image
from sqlalchemy import text
from sqlalchemy.orm import Session, sessionmaker

from app.ai.evaluation.photo_quality import evaluate_photos
from app.ai.orchestration.meter import Meter
from app.ai.photos.service import purge_photos
from app.ai.providers.base import ModelError
from app.ai.providers.fake import FakeModel
from app.core.config import Settings
from app.infrastructure.storage import FileStore
from tests.features.ai.conversation import Scripted
from tests.features.browser import Browser, error_code
from tests.features.mailbox import Mailbox
from tests.features.people import Join
from tests.features.pictures import picture

PHOTOS = "/assistant/ingredient-images"


def send(cook: Browser, content: bytes | None = None) -> Any:  # noqa: ANN401
    return cook.request("POST", PHOTOS, content=content or picture())


def food(name: str, **changes: Any) -> dict[str, Any]:  # noqa: ANN401
    return {"name": name, "quantity": None, "unit": None, "sure": True} | changes


def test_foods_are_proposed_and_nothing_enters_the_pantry(join: Join, mailbox: Mailbox) -> None:
    ada = join()
    photo = send(ada)
    assert (photo.status_code, photo.json()["status"]) == (202, "queued")

    mailbox.model = Scripted(
        {
            "foods": [
                food("egg", quantity=6),
                food("Eggs", quantity=6),
                food("flour", quantity=1.5, unit="kg"),
                food("cream", unit="ml", sure=False),
                food("bleach"),
            ]
        }
    )
    mailbox.deliver()

    read = ada.get(f"{PHOTOS}/{photo.json()['id']}")
    assert read.headers["cache-control"] == "no-store"
    assert read.json()["status"] == "succeeded"
    assert read.json()["foods"] == [
        food("Eggs", quantity="6"),
        food("flour", quantity="1.5", unit="kg"),
        food("cream", sure=False),
        # The site knows no such food: the person must look.
        food("bleach", sure=False),
    ]
    assert ada.get("/me/pantry/items").json() == {"items": [], "reads_photos": True}


def test_only_the_pixels_leave_and_the_file_goes(
    join: Join, mailbox: Mailbox, feature_settings: Settings
) -> None:
    ada = join()
    exif = Image.Exif()
    exif[0x010F] = "Secret camera"
    photo = send(ada, picture(size=(3000, 2000), exif=exif)).json()
    store = FileStore(feature_settings)
    assert store.get(f"pantry/{photo['id']}")
    model = mailbox.model = Scripted({"foods": []})

    mailbox.deliver()

    (image,) = model.images
    assert image
    assert b"Secret" not in image
    assert Image.open(BytesIO(image)).size == (1600, 1067)
    assert model.asked == [("see", {})]
    assert store.get(f"pantry/{photo['id']}") is None


@pytest.mark.parametrize("code", ["model_unavailable", "model_refused", "model_invalid"])
def test_a_failure_is_told_and_counted(
    join: Join, mailbox: Mailbox, scalar: Callable[..., Any], code: str
) -> None:
    ada = join()
    photo = send(ada).json()
    mailbox.model = Scripted(ModelError(code))

    mailbox.deliver()

    read = ada.get(f"{PHOTOS}/{photo['id']}").json()
    assert (read["status"], read["error"], read["foods"]) == ("failed", code, [])
    assert scalar("SELECT outcome FROM ai_calls WHERE task = 'see'") == code


def test_an_interrupted_reading_is_never_paid_twice(
    join: Join, mailbox: Mailbox, db: Session
) -> None:
    ada = join()
    photo = send(ada).json()
    db.execute(text("UPDATE pantry_photos SET status = 'running'"))
    db.commit()
    model = mailbox.model = Scripted()

    mailbox.deliver()

    assert ada.get(f"{PHOTOS}/{photo['id']}").json()["error"] == "interrupted"
    assert model.asked == []


def test_a_photo_is_private_and_must_be_a_photo(join: Join, browser: Browser) -> None:
    ada, bob = join(), join("bob")
    photo = send(ada).json()

    assert bob.get(f"{PHOTOS}/{photo['id']}").status_code == 404
    assert error_code(send(ada, b"not a photo")) == "image_type"
    assert send(browser).status_code == 401


def test_photos_are_forgotten_after_a_day(
    join: Join,
    db: Session,
    factory: sessionmaker[Session],
    feature_settings: Settings,
    scalar: Callable[..., Any],
) -> None:
    ada, store = join(), FileStore(feature_settings)
    old, new = send(ada).json(), send(ada).json()
    db.execute(
        text("UPDATE pantry_photos SET created_at = now() - interval '25 hours' WHERE id = :id"),
        {"id": old["id"]},
    )
    db.commit()

    with factory.begin() as session:
        purge_photos(session, store)

    assert store.get(f"pantry/{old['id']}") is None
    assert str(scalar("SELECT id FROM pantry_photos")) == new["id"]


def test_the_reading_can_be_measured(factory: sessionmaker[Session], tmp_path: Path) -> None:
    (tmp_path / "shelf.jpg").write_bytes(picture())
    (tmp_path / "shelf.txt").write_text("Eggs\nbutter\n", encoding="utf-8")

    report = evaluate_photos(Meter(factory, FakeModel(), Decimal(1)), tmp_path)

    assert report.splitlines() == [
        "1 of 2 foods found, 1 wrong foods ticked in advance",
        "- shelf.jpg: missed ['butter'], added ['cream', 'potato']",
    ]
