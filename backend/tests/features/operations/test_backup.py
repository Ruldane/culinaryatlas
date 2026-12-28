"""The parts of a backup that the application makes. The rehearsal script tests the whole."""

import io
import tarfile
from collections.abc import Callable
from typing import Any

import pytest
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import Settings
from app.infrastructure.storage import FileStore
from app.modules.operations.files import read_archive, write_archive
from tests.features.operations.test_status import run
from tests.features.people import PASSWORD, Join


def test_photos_travel_in_one_file(feature_settings: Settings) -> None:
    store = FileStore(feature_settings)
    store.put("photos/backup-1/large.webp", b"first", "image/webp")
    store.put("photos/backup-1/small.webp", b"second", "image/webp")
    store.put("pantry/backup-1", b"a private shelf", "image/jpeg")
    archive = io.BytesIO()

    assert write_archive(store, archive) >= 2
    store.delete("photos/backup-1/large.webp", "photos/backup-1/small.webp", "pantry/backup-1")
    archive.seek(0)
    read_archive(store, archive)

    assert store.get("photos/backup-1/large.webp") == b"first"
    assert store.get("photos/backup-1/small.webp") == b"second"
    assert store.get("pantry/backup-1") is None


def test_another_file_is_refused(feature_settings: Settings) -> None:
    content = io.BytesIO()
    with tarfile.open(fileobj=content, mode="w") as archive:
        archive.addfile(tarfile.TarInfo("somewhere/else"))
    content.seek(0)

    with pytest.raises(ValueError, match="not a backup"):
        read_archive(FileStore(feature_settings), content)


def test_the_numbers_of_deleted_accounts_are_known_while_backups_hold_them(
    join: Join,
    feature_settings: Settings,
    factory: sessionmaker[Session],
    scalar: Callable[..., Any],
    capsys: pytest.CaptureFixture[str],
) -> None:
    ada = join("ada")
    number = str(scalar("SELECT id FROM users"))
    assert ada.post("/me/delete", {"password": PASSWORD}).status_code == 204

    run(feature_settings, "list-erased")

    assert capsys.readouterr().out.split() == [number]
