"""Tests of the parts that need no container. The rehearsal does the rest for real."""

import sys
from datetime import UTC, datetime
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backup import DATABASE, PHOTOS, check, outdated, seal

NOW = datetime(2026, 12, 28, 3, 15, tzinfo=UTC)


def folder(root: Path) -> Path:
    (root / DATABASE).write_bytes(b"words")
    (root / PHOTOS).write_bytes(b"pictures")
    return root


def test_accepts_what_it_saved(tmp_path: Path) -> None:
    seal(folder(tmp_path))

    check(tmp_path)


def test_refuses_a_file_that_changed(tmp_path: Path) -> None:
    seal(folder(tmp_path))
    (tmp_path / PHOTOS).write_bytes(b"other")

    with pytest.raises(SystemExit, match="damaged"):
        check(tmp_path)


def test_refuses_a_backup_that_did_not_finish(tmp_path: Path) -> None:
    with pytest.raises(SystemExit, match="not a complete backup"):
        check(folder(tmp_path))


def test_forgets_only_old_backups(tmp_path: Path) -> None:
    names = ["2026-10-01-031500", "2026-11-27-031500", "2026-11-29-031500", "2026-12-26-031500"]
    for name in [*names, "2026-12-27-031500", "photos of the team", "2020"]:
        (tmp_path / name).mkdir()

    assert [path.name for path in outdated(tmp_path, NOW)] == names[:2]


def test_keeps_the_last_ones_whatever_their_age(tmp_path: Path) -> None:
    for month in ("01", "02", "03", "04"):
        (tmp_path / f"2025-{month}-01-031500").mkdir()

    assert [path.name for path in outdated(tmp_path, NOW)] == ["2025-01-01-031500"]
