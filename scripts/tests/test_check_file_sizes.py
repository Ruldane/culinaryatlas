"""Tests of the file-size gate."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from check_file_sizes import Report, check_files


def write_lines(root: Path, name: str, count: int) -> str:
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("x\n" * count, encoding="utf-8")
    return name


@pytest.mark.parametrize(("name", "limit"), [("a.py", 280), ("a.tsx", 280), ("a.md", 250)])
def test_accepts_the_limit_and_rejects_one_line_more(tmp_path: Path, name: str, limit: int) -> None:
    write_lines(tmp_path, name, limit)
    assert check_files(tmp_path, [name]).too_long == []

    write_lines(tmp_path, name, limit + 1)
    assert check_files(tmp_path, [name]).too_long == [(name, limit + 1, limit)]


def test_asks_for_a_review_of_source_files_above_200_lines(tmp_path: Path) -> None:
    names = [write_lines(tmp_path, "ok.py", 200), write_lines(tmp_path, "long.py", 201)]
    assert check_files(tmp_path, names) == Report(too_long=[], to_review=[("long.py", 201)])


def test_ignores_generated_files_and_other_formats(tmp_path: Path) -> None:
    names = [
        write_lines(tmp_path, "frontend/src/lib/api/generated/types.gen.ts", 900),
        write_lines(tmp_path, "frontend/package-lock.json", 900),
    ]
    assert check_files(tmp_path, names) == Report(too_long=[], to_review=[])
