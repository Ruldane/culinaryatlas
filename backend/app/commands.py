"""What the commands of the operator do. `manage.py` reads their arguments."""

import sys
from argparse import Namespace
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.ai.evaluation.assistant_quality import evaluate_assistant
from app.ai.evaluation.photo_quality import evaluate_photos
from app.ai.evaluation.search_quality import evaluate_search
from app.ai.orchestration.meter import Meter
from app.ai.providers import create_model
from app.ai.providers.base import LanguageModel
from app.core.config import Settings
from app.infrastructure.embeddings import create_embedder
from app.infrastructure.orm import open_sessions
from app.infrastructure.storage import FileStore
from app.modules.accounts import second_factor
from app.modules.accounts.invitations import create_invitation
from app.modules.accounts.models import Role, User
from app.modules.catalog.estimates import ask_for_all_estimates
from app.modules.catalog.samples import load_samples
from app.modules.catalog.search_index import ask_for_vectors, index_recipes
from app.modules.imports.classics import request_classics, request_sample_photos
from app.modules.imports.service import request_imports
from app.modules.operations.files import read_archive, write_archive
from app.modules.operations.status import read_status
from app.modules.privacy.erasure import erase
from app.modules.privacy.models import ErasedAccount

Command = Callable[[Settings, Namespace], None]


@contextmanager
def _change(settings: Settings) -> Iterator[Session]:
    with open_sessions(settings) as factory, factory.begin() as db:
        yield db


def _need_model(settings: Settings) -> LanguageModel:
    model = create_model(settings)
    if model is None:
        raise SystemExit("Set ANTHROPIC_API_KEY first.")
    return model


def invite(settings: Settings, options: Namespace) -> None:
    """Create invitations and print their links."""
    role = Role.ADMINISTRATOR if options.administrator else Role.MEMBER
    with _change(settings) as db:
        tokens = [create_invitation(db, role=role, created_by=None) for _ in range(options.count)]
    for token in tokens:
        print(f"{settings.app_base_url}/register#invitation={token}")


def prepare_storage(settings: Settings, _: Namespace) -> None:
    """Create the place where photos are kept."""
    FileStore(settings).prepare()


def add_samples(settings: Settings, _: Namespace) -> None:
    """Add the sample recipes. Refused in production."""
    with _change(settings) as db:
        print(f"{load_samples(db, settings.app_env)} sample recipes added")


def reindex(settings: Settings, _: Namespace) -> None:
    """Rebuild the search index."""
    with _change(settings) as db:
        index_recipes(db)
        ask_for_vectors(db)


def try_assistant(settings: Settings, _: Namespace) -> None:
    """Ask the real model the questions of the evaluation."""
    model = _need_model(settings)
    with open_sessions(settings) as factory:
        print(evaluate_assistant(factory, create_embedder(settings), model))


def try_photos(settings: Settings, options: Namespace) -> None:
    """Show the real model photos whose foods are known."""
    model = _need_model(settings)
    with open_sessions(settings) as factory:
        print(evaluate_photos(Meter(factory, model, settings.ai_daily_budget), options.folder))


def try_search(settings: Settings, _: Namespace) -> None:
    """Measure the search on known questions."""
    with open_sessions(settings) as factory:
        print(evaluate_search(factory, create_embedder(settings)))


def import_recipes(settings: Settings, options: Namespace) -> None:
    """Ask the worker to read pages of the approved cookbook."""
    with _change(settings) as db:
        request_imports(db, options.pages, options.country, admin_id=None)
    print("The worker reads them now. The recipes wait for an administrator.")


def load_classics(settings: Settings, options: Namespace) -> None:
    """Ask the worker for the classics of some countries, or of all."""
    with _change(settings) as db:
        count = request_classics(db, options.countries)
    print(f"The worker prepares {count} recipes and the free pages. They wait for your approval.")


def estimate(settings: Settings, _: Namespace) -> None:
    """Ask the worker to estimate what recipes do not say."""
    _need_model(settings)
    with _change(settings) as db:
        print(f"The worker estimates what is missing in {ask_for_all_estimates(db)} recipes")


def find_sample_photos(settings: Settings, _: Namespace) -> None:
    """Ask the worker for the photos of the sample recipes."""
    with _change(settings) as db:
        print(f"The worker looks for {request_sample_photos(db)} photos")


def reset_second_factor(settings: Settings, options: Namespace) -> None:
    """Let a person who lost their phone and their codes sign in with the password alone."""
    with _change(settings) as db:
        user = db.scalar(select(User).where(func.lower(User.email) == options.email.lower()))
        if user is None:
            raise SystemExit("Nobody uses this address.")
        second_factor.remove(db, user)
    print("The second factor is off. The person can set it up again.")


def erase_account(settings: Settings, options: Namespace) -> None:
    """Repeat a deletion that a restored backup has brought back."""
    with _change(settings) as db:
        for user_id in options.ids:
            print(f"{user_id}: {'erased' if erase(db, UUID(user_id)) else 'not here'}")


def list_erased(settings: Settings, _: Namespace) -> None:
    """Print the numbers of the accounts that a backup could bring back."""
    with open_sessions(settings) as factory, factory() as db:
        for number in db.scalars(select(ErasedAccount.user_id).order_by(ErasedAccount.erased_at)):
            print(number)


def export_files(settings: Settings, _: Namespace) -> None:
    """Write the photos and voices on the standard output."""
    count = write_archive(FileStore(settings), sys.stdout.buffer)
    print(f"{count} files", file=sys.stderr)


def import_files(settings: Settings, _: Namespace) -> None:
    """Read the photos and voices from the standard input."""
    store = FileStore(settings)
    store.prepare()
    print(f"{read_archive(store, sys.stdin.buffer)} files")


def status(settings: Settings, _: Namespace) -> None:
    """Print the state of the site. The exit code is 1 when it needs a person."""
    with open_sessions(settings) as factory, factory() as db:
        report = read_status(
            db, settings.ai_daily_budget, searches_by_meaning=bool(settings.embeddings_url)
        )
    print(report.model_dump_json(indent=2))
    raise SystemExit(1 if report.problems else 0)
