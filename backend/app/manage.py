"""Commands for the operator: `python -m app.manage --help`."""

import argparse
from collections.abc import Sequence
from pathlib import Path

from app import commands
from app.core.config import Settings


def read_arguments(arguments: Sequence[str] | None = None) -> argparse.Namespace:
    """Return the chosen command as `run`, with its options."""
    parser = argparse.ArgumentParser(description=__doc__)
    choices = parser.add_subparsers(required=True)

    def add(name: str, run: commands.Command, text: str) -> argparse.ArgumentParser:
        command = choices.add_parser(name, help=text)
        command.set_defaults(run=run)
        return command

    add("status", commands.status, "say what needs a person; the exit code is 1 if something does")
    command = add("invite", commands.invite, "print a link that lets one person register")
    command.add_argument(
        "--administrator", action="store_true", help="the person can also administer the site"
    )
    command.add_argument("--count", type=int, default=1, help="how many links, one a line")
    command = add(
        "reset-second-factor", commands.reset_second_factor, "for someone who lost their phone"
    )
    command.add_argument("email")
    command = add("erase-account", commands.erase_account, "repeat deletions after a restore")
    command.add_argument("ids", nargs="+", help="the numbers that list-erased gives")
    add("list-erased", commands.list_erased, "accounts that a backup could bring back")
    add("export-files", commands.export_files, "write the photos on the standard output")
    add("import-files", commands.import_files, "read the photos from the standard input")
    add("prepare-storage", commands.prepare_storage, "create the place where photos are kept")
    add("load-samples", commands.add_samples, "add the sample recipes, never in production")
    add("reindex", commands.reindex, "rebuild the search index of the recipes")
    command = add("import-recipes", commands.import_recipes, "read pages of the approved cookbook")
    command.add_argument("--country", required=True, help="two letters, such as FR")
    command.add_argument("pages", nargs="+", help="titles or addresses")
    command = add("load-classics", commands.load_classics, "prepare the classics of each country")
    command.add_argument("countries", nargs="*", help="codes such as FR; all when there is none")
    add("estimate", commands.estimate, "let the AI estimate missing servings, times, difficulty")
    add("sample-photos", commands.find_sample_photos, "find free photos for the sample recipes")
    add("evaluate-search", commands.try_search, "measure the search on known questions")
    add("evaluate-assistant", commands.try_assistant, "try the assistant, for about one dollar")
    command = add("evaluate-photos", commands.try_photos, "read photos whose foods are known")
    command.add_argument("folder", type=Path, help="photo.jpg next to photo.txt, one food a line")
    return parser.parse_args(arguments)


def main() -> None:
    """Run one command."""
    options = read_arguments()
    options.run(Settings(), options)


if __name__ == "__main__":
    main()
