"""The privacy page promises the delays that the server keeps."""

import re
import sys
from datetime import timedelta
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "backend"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.ai.kitchen.service import KEPT_FOR as KITCHEN
from app.ai.photos.service import KEPT_FOR as SHELF
from app.sitewide.privacy import retention

import backup

ROOT = Path(__file__).resolve().parents[2]
PROMISES = [
    ("shelf", SHELF, timedelta(days=1), ("one day", "un jour")),
    ("kitchen", KITCHEN, timedelta(days=7), ("7 days", "7 jours")),
    ("assistant", retention.ASSISTANT, timedelta(days=180), ("180 days", "180 jours")),
    ("news", retention.NEWS, timedelta(days=90), ("90 days", "90 jours")),
    ("reports", retention.CLOSED_REPORTS, timedelta(days=365), ("one year", "un an")),
    ("reports", retention.DECISIONS, timedelta(days=730), ("two years", "deux ans")),
    ("backups", backup.KEPT_FOR, timedelta(days=30), ("30 days", "30 jours")),
]


def text(language: str, subject: str) -> str:
    """Read one sentence of the page."""
    page = (ROOT / f"frontend/src/i18n/{language}/legal.ts").read_text(encoding="utf-8")
    found = re.search(rf"'privacy\.time\.{subject}':\s*'(.+)'", page)
    assert found, subject
    return found[1]


@pytest.mark.parametrize(("subject", "kept", "promised", "words"), PROMISES)
def test_the_page_says_what_the_server_does(
    subject: str, kept: timedelta, promised: timedelta, words: tuple[str, str]
) -> None:
    assert kept == promised
    assert words[0] in text("en", subject)
    assert words[1] in text("fr", subject)


def test_deleted_accounts_are_known_for_longer_than_any_backup() -> None:
    assert retention.ERASED_ACCOUNTS > backup.KEPT_FOR
