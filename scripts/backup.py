"""Save the site into one folder, and put it back.

    python scripts/backup.py create
    python scripts/backup.py restore backups/2026-12-28-031500 --yes

A backup holds the words and the email addresses of real people: keep it encrypted when it
leaves the server. Read docs/engineering/OPERATIONS.md before a restore.
"""

import argparse
import hashlib
import os
import re
import shutil
import subprocess
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FOLDERS = ROOT / "backups"
NAME = "%Y-%m-%d-%H%M%S"
KEPT_FOR = timedelta(days=30)
# Kept whatever their age, in case nobody noticed that new ones stopped.
ALWAYS_KEPT = 3
DATABASE, PHOTOS, SUMS = "database.dump", "photos.tar", "sha256.txt"
MANAGE = ["python", "-m", "app.manage"]


class Site:
    """The containers of one installation."""

    def __init__(self, files: list[str], env_file: str, project: str | None) -> None:
        named = ["-p", project] if project else []
        self._compose = ["docker", "compose", "--progress", "quiet", *named]
        self._compose += [part for file in files for part in ("-f", file)]
        self._compose += ["--env-file", env_file]

    def run(self, *command: str) -> None:
        """Run one Compose command."""
        subprocess.run([*self._compose, *command], cwd=ROOT, check=True)  # noqa: S603

    def save(self, target: Path, *command: str) -> None:
        """Write what a command prints into a file."""
        with target.open("wb") as output:
            subprocess.run(  # noqa: S603 - every command is written in this file
                [*self._compose, *command], cwd=ROOT, stdout=output, check=True
            )

    def feed(self, source: Path, *command: str) -> None:
        """Give a file to a command."""
        with source.open("rb") as content:
            subprocess.run([*self._compose, *command], cwd=ROOT, stdin=content, check=True)  # noqa: S603

    def ask(self, *command: str) -> list[str] | None:
        """Return the words that a command prints, or nothing when it fails."""
        done = subprocess.run(  # noqa: S603 - every command is written in this file
            [*self._compose, *command], cwd=ROOT, capture_output=True, text=True, check=False
        )
        return done.stdout.split() if done.returncode == 0 else None


def digest(path: Path) -> str:
    """Return the SHA-256 of a file."""
    with path.open("rb") as content:
        return hashlib.file_digest(content, "sha256").hexdigest()


def seal(folder: Path) -> None:
    """Write the sums that tell later whether a file was damaged."""
    lines = [f"{digest(folder / name)}  {name}\n" for name in (DATABASE, PHOTOS)]
    (folder / SUMS).write_text("".join(lines), encoding="utf-8", newline="\n")


def check(folder: Path) -> None:
    """Refuse a backup that is not complete or that changed."""
    if not (folder / SUMS).is_file():
        raise SystemExit(f"{folder} is not a complete backup.")
    for line in (folder / SUMS).read_text(encoding="utf-8").splitlines():
        expected, name = line.split("  ")
        if digest(folder / name) != expected:
            raise SystemExit(f"{name} is damaged. Nothing was changed.")


def outdated(folders: Path, now: datetime) -> list[Path]:
    """Name the backups to delete. Nothing else in the folder is ever chosen."""
    dated = sorted(
        path
        for path in folders.iterdir()
        if path.is_dir() and re.fullmatch(r"\d{4}-\d\d-\d\d-\d{6}", path.name)
    )
    limit = (now - KEPT_FOR).strftime(NAME)
    return [path for path in dated[:-ALWAYS_KEPT] if path.name < limit]


def create(site: Site, folders: Path) -> Path:
    """Save the database, then the photos. A photo added in between is one too many, not lost."""
    now = datetime.now(UTC)
    folder = folders / now.strftime(NAME)
    folder.mkdir(parents=True, mode=0o700)
    site.save(
        folder / DATABASE,
        *["exec", "-T", "postgres", "pg_dump", "-U", "culinary", "--format=custom", "culinary"],
    )
    site.save(folder / PHOTOS, "exec", "-T", "api", *MANAGE, "export-files")
    # Written last: a folder without it is a backup that did not finish.
    seal(folder)
    for old in outdated(folders, now):
        shutil.rmtree(old)
        print(f"Deleted {old.name}, older than {KEPT_FOR.days} days")
    print(f"Saved {folder}")
    return folder


def restore(site: Site, folder: Path, erased: list[str]) -> None:
    """Replace everything on the site with a backup, then delete again who had left since."""
    check(folder)
    site.run("up", "-d", "--wait", "postgres", "redis", "storage")
    known = site.ask("run", "--rm", "-T", "--no-deps", "migrate", *MANAGE, "list-erased")
    if known is None:
        print("The current database does not answer: only the accounts of --erased will go again.")
    site.run("stop", "proxy", "api", "worker")
    postgres = ["exec", "-T", "postgres"]
    site.run(*postgres, "dropdb", "-U", "culinary", "--force", "--if-exists", "culinary")
    site.run(*postgres, "createdb", "-U", "culinary", "culinary")
    site.feed(
        folder / DATABASE,
        *[*postgres, "pg_restore", "-U", "culinary", "--exit-on-error", "-d", "culinary"],
    )
    # Brings a backup of an older version up to date, and prepares the store.
    site.run("run", "--rm", "-T", "--no-deps", "migrate")
    site.feed(folder / PHOTOS, "run", "--rm", "-T", "--no-deps", "migrate", *MANAGE, "import-files")
    if gone := sorted({*(known or []), *erased}):
        site.run("run", "--rm", "-T", "--no-deps", "migrate", *MANAGE, "erase-account", *gone)
    site.run("up", "-d", "--wait", "proxy", "worker")
    print(f"The site is back to {folder.name}. Accounts deleted again: {len(gone)}")


def main() -> int:
    """Read the command line."""
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("-f", "--file", action="append", help="Compose file")
    parser.add_argument("-p", "--project", help="Compose project, when it is not the usual one")
    parser.add_argument("--env-file", default=".env.production")
    parser.add_argument("--folders", type=Path, default=FOLDERS, help="where the backups are")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("create", help="save the site")
    back = commands.add_parser("restore", help="replace the site with a backup")
    back.add_argument("folder", type=Path)
    back.add_argument("--erased", type=Path, help="numbers of deleted accounts, one per line")
    back.add_argument("--yes", action="store_true", help="what is on the site now is lost")
    options = parser.parse_args()

    site = Site(options.file or ["compose.production.yaml"], options.env_file, options.project)
    if options.command == "create":
        create(site, options.folders)
        return 0
    if not options.yes:
        print("A restore replaces everything on the site. Add --yes to do it.")
        return 1
    erased = options.erased.read_text(encoding="utf-8").split() if options.erased else []
    restore(site, options.folder.resolve(), erased)
    return 0


if __name__ == "__main__":
    sys.exit(main())
