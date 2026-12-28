"""Commands for the operator: `python -m app.manage --help`."""

import argparse
from pathlib import Path

from app.ai.evaluation.assistant_quality import evaluate_assistant
from app.ai.evaluation.photo_quality import evaluate_photos
from app.ai.evaluation.search_quality import evaluate_search
from app.ai.orchestration.meter import Meter
from app.ai.providers import create_model
from app.core.config import Settings
from app.infrastructure.embeddings import create_embedder
from app.infrastructure.orm import open_sessions
from app.infrastructure.storage import FileStore
from app.modules.accounts.invitations import create_invitation
from app.modules.accounts.models import Role
from app.modules.catalog.samples import load_samples
from app.modules.catalog.search_index import ask_for_vectors, index_recipes
from app.modules.imports.service import request_imports


def invite(settings: Settings, role: Role) -> str:
    """Create an invitation and return its link."""
    with open_sessions(settings) as factory, factory.begin() as db:
        token = create_invitation(db, role=role, created_by=None)
    return f"{settings.app_base_url}/register#invitation={token}"


def main() -> None:
    """Run one command."""
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    command = commands.add_parser("invite", help="print a link that lets one person register")
    command.add_argument(
        "--administrator", action="store_true", help="the person can also administer the site"
    )
    commands.add_parser("prepare-storage", help="create the place where photos are kept")
    commands.add_parser("load-samples", help="add the sample recipes, never in production")
    commands.add_parser("reindex", help="rebuild the search index of the recipes")
    commands.add_parser("evaluate-assistant", help="try the assistant, for about one dollar")
    command = commands.add_parser("evaluate-photos", help="read photos whose foods are known")
    command.add_argument("folder", type=Path, help="photo.jpg next to photo.txt, one food a line")
    commands.add_parser("evaluate-search", help="measure the search on known questions")
    command = commands.add_parser("import-recipes", help="ask for pages of the approved cookbook")
    command.add_argument("--country", required=True, help="two letters, such as FR")
    command.add_argument("pages", nargs="+", help="titles or addresses")
    options = parser.parse_args()
    settings = Settings()
    if options.command == "load-samples":
        with open_sessions(settings) as factory, factory.begin() as db:
            print(f"{load_samples(db, settings.app_env)} sample recipes added")
        return
    if options.command == "prepare-storage":
        FileStore(settings).prepare()
        return
    if options.command == "reindex":
        with open_sessions(settings) as factory, factory.begin() as db:
            index_recipes(db)
            ask_for_vectors(db)
        return
    if options.command == "evaluate-assistant":
        model = create_model(settings)
        if model is None:
            raise SystemExit("Set ANTHROPIC_API_KEY first.")
        with open_sessions(settings) as factory:
            print(evaluate_assistant(factory, create_embedder(settings), model))
        return
    if options.command == "evaluate-photos":
        model = create_model(settings)
        if model is None:
            raise SystemExit("Set ANTHROPIC_API_KEY first.")
        with open_sessions(settings) as factory:
            print(evaluate_photos(Meter(factory, model, settings.ai_daily_budget), options.folder))
        return
    if options.command == "evaluate-search":
        with open_sessions(settings) as factory:
            print(evaluate_search(factory, create_embedder(settings)))
        return
    if options.command == "import-recipes":
        with open_sessions(settings) as factory, factory.begin() as db:
            request_imports(db, options.pages, options.country, admin_id=None)
        print("The worker reads them now. The recipes wait for an administrator.")
        return
    role = Role.ADMINISTRATOR if options.administrator else Role.MEMBER
    print(invite(settings, role))


if __name__ == "__main__":
    main()
