"""Fail when a handwritten source or Markdown file is longer than the agreed limit.

The limits come from AGENTS.md. Run it from anywhere: `python scripts/check_file_sizes.py`.
"""

import subprocess
import sys
from collections.abc import Iterable
from dataclasses import dataclass, field
from pathlib import Path

SOURCE_LIMIT = 280
SOURCE_REVIEW = 200
MARKDOWN_LIMIT = 250

SOURCE_SUFFIXES = {".py", ".ts", ".tsx", ".js", ".mjs", ".css", ".html", ".sql", ".sh"}
SOURCE_SUFFIXES |= {".yaml", ".yml"}

# Each exception needs a reason, as AGENTS.md requires.
GENERATED_PREFIXES = {
    "frontend/src/lib/api/generated/": "typed client generated from contracts/openapi.json",
}


@dataclass
class Report:
    """Files over the hard limit, and source files that deserve a review."""

    too_long: list[tuple[str, int, int]] = field(default_factory=list)
    to_review: list[tuple[str, int]] = field(default_factory=list)


def check_files(root: Path, names: Iterable[str]) -> Report:
    """Measure the given files, whose names are relative to the root and use slashes."""
    report = Report()
    for name in names:
        suffix = Path(name).suffix
        is_markdown = suffix == ".md"
        if name.startswith(tuple(GENERATED_PREFIXES)):
            continue
        if not is_markdown and suffix not in SOURCE_SUFFIXES:
            continue
        lines = len((root / name).read_text(encoding="utf-8").splitlines())
        limit = MARKDOWN_LIMIT if is_markdown else SOURCE_LIMIT
        if lines > limit:
            report.too_long.append((name, lines, limit))
        elif not is_markdown and lines > SOURCE_REVIEW:
            report.to_review.append((name, lines))
    return report


def repository_files(root: Path) -> list[str]:
    """List tracked and new files, without the ignored ones."""
    command = ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"]
    output = subprocess.run(command, cwd=root, check=True, capture_output=True).stdout  # noqa: S603
    names = output.decode("utf-8").split("\0")
    return [name for name in names if name and (root / name).is_file()]


def main() -> int:
    """Print the report and return the process exit code."""
    root = Path(__file__).resolve().parents[1]
    names = repository_files(root)
    report = check_files(root, names)
    for name, lines in report.to_review:
        print(f"review: {name} has {lines} lines (target {SOURCE_REVIEW})")
    for name, lines, limit in report.too_long:
        print(f"TOO LONG: {name} has {lines} lines (maximum {limit})")
    print(f"Checked {len(names)} files, {len(report.too_long)} over the limit.")
    return 1 if report.too_long else 0


if __name__ == "__main__":
    sys.exit(main())
