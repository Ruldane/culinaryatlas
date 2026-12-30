"""An account leaves nothing that names its owner."""

from collections.abc import Callable
from typing import Any

from sqlalchemy import text
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import Settings
from app.infrastructure.storage import FileStore
from app.modules.accounts.models import Role
from app.sitewide.privacy.retention import forget_old
from tests.features.browser import Browser, error_code
from tests.features.community.conftest import Published, accept_followers, send
from tests.features.mailbox import Mailbox
from tests.features.people import PASSWORD, Join
from tests.features.pictures import picture
from tests.features.privacy.conftest import hide_advert

Scalar = Callable[..., Any]


def leave(person: Browser) -> None:
    answer = person.post("/me/delete", {"password": PASSWORD})
    assert answer.status_code == 204, answer.text


def test_the_account_and_its_words_are_gone(
    join: Join,
    published: Published,
    mailbox: Mailbox,
    scalar: Scalar,
    new_browser: Callable[[], Browser],
) -> None:
    ada, bob = join("ada"), join("bob")
    slug = published(ada)
    bob.put("/profiles/ada/follow")
    accept_followers(ada)
    send(bob, "ada", "Hello")
    ada.post("/me/pantry/items", {"items": [{"name": "rice"}]})
    mailbox.deliver()

    leave(ada)

    assert ada.get("/auth/session").json()["user"] is None
    assert error_code(new_browser().sign_in("ada@example.com", PASSWORD)) == "credentials_invalid"
    assert bob.get("/profiles/ada").status_code == 404
    assert bob.get(f"/recipes/{slug}").status_code == 404
    assert bob.get("/recipes").json()["items"] == []
    assert bob.get("/conversations").json()["items"] == []
    (goodbye,) = mailbox.deliver()
    assert goodbye["To"] == "ada@example.com"
    assert goodbye["Subject"] == "Your account is deleted"
    for table in ("messages", "pantry_items", "recipe_drafts", "outbox"):
        assert scalar(f"SELECT count(*) FROM {table}") == 0  # noqa: S608
    # The address can be used again.
    join("ada")


def test_the_photos_leave_the_store(
    join: Join, mailbox: Mailbox, feature_settings: Settings, scalar: Scalar
) -> None:
    ada = join("ada")
    upload = ada.post("/media", content=picture(), headers={"Content-Type": "image/jpeg"})
    assert upload.status_code == 202, upload.text
    mailbox.deliver()
    folder = scalar("SELECT folder FROM media_assets")
    store = FileStore(feature_settings)
    assert store.get(f"photos/{folder}/large.webp")

    leave(ada)
    mailbox.deliver()

    assert store.get(f"photos/{folder}/large.webp") is None
    assert scalar("SELECT count(*) FROM media_assets") == 0


def test_a_photo_of_the_pantry_that_nobody_read_yet_goes_too(
    join: Join, mailbox: Mailbox, feature_settings: Settings, scalar: Scalar
) -> None:
    ada = join("ada")
    ada.request("POST", "/assistant/ingredient-images", content=picture())
    number = scalar("SELECT id FROM pantry_photos")
    key = f"pantry/{number}"
    store = FileStore(feature_settings)
    assert store.get(key)

    leave(ada)
    mailbox.deliver()

    assert store.get(key) is None


def test_a_decision_stays_without_a_name(
    join: Join, chief: Browser, published: Published, scalar: Scalar
) -> None:
    ada, bob = join("ada"), join("bob")
    slug = published(ada)
    hide_advert(bob, slug, reporter=ada, chief=chief)

    leave(bob)

    assert scalar("SELECT excerpt FROM moderation_actions WHERE person_id IS NULL") == ""
    assert chief.get("/admin/moderation").status_code == 200


def test_the_last_administrator_cannot_leave(join: Join) -> None:
    first = join("chief", Role.ADMINISTRATOR)
    assert error_code(first.post("/me/delete", {"password": PASSWORD})) == "last_administrator"

    join("second", Role.ADMINISTRATOR)
    leave(first)


def test_old_things_are_forgotten_and_recent_ones_stay(
    join: Join, factory: sessionmaker[Session], scalar: Scalar
) -> None:
    join("ada")
    with factory.begin() as db:
        db.execute(
            text("""
                INSERT INTO assistant_threads (user_id, title, updated_at)
                SELECT id, days || ' days', now() - days * interval '1 day'
                FROM users, unnest(ARRAY[179, 181]) AS days
            """)
        )
        db.execute(
            text("""
                INSERT INTO notifications (user_id, kind, created_at, read_at)
                SELECT id, 'moderation', now() - days * interval '1 day', now()
                FROM users, unnest(ARRAY[89, 91]) AS days
            """)
        )
        db.execute(
            text("""
                INSERT INTO reports
                    (target, target_id, excerpt, reason, note, created_at, closed_at)
                SELECT 'comment', uuidv7(), 'words', 'spam', '', now() - interval '3 years',
                    now() - days * interval '1 day'
                FROM unnest(ARRAY[364, 366, NULL]) AS days
            """)
        )
        db.execute(
            text("""
                INSERT INTO outbox (kind, payload, failed_at)
                SELECT 'x', '{"email": "ada@example.com"}', now() - days * interval '1 day'
                FROM unnest(ARRAY[29, 31]) AS days
            """)
        )

    with factory.begin() as db:
        forget_old(db)

    assert scalar("SELECT string_agg(title, ',') FROM assistant_threads") == "179 days"
    assert scalar("SELECT count(*) FROM notifications") == 1
    # A report that nobody has read yet waits, whatever its age.
    assert scalar("SELECT count(*) FROM reports") == 2
    assert scalar("SELECT count(*) FROM outbox WHERE failed_at IS NOT NULL") == 1
