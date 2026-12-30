"""Jobs of the worker. Each one delegates to an application service."""

from datetime import UTC, datetime
from typing import Any

from celery import Celery

from app.ai.estimates.service import EstimateWork
from app.ai.kitchen.service import KitchenWork, purge_requests
from app.ai.orchestration.work import AssistantWork
from app.ai.photos.service import PhotoWork, purge_photos
from app.ai.providers import create_model
from app.ai.retrieval.indexing import EmbeddingWork
from app.ai.runs.meter import Meter
from app.ai.translation.service import TranslationWork
from app.core.config import Settings
from app.core.readiness import check_readiness
from app.infrastructure.dependencies import open_services
from app.infrastructure.embeddings import create_embedder
from app.infrastructure.mail import create_mailer
from app.infrastructure.orm import open_sessions
from app.infrastructure.storage import FileStore
from app.modules.accounts.emails import AccountEmails
from app.modules.accounts.service import purge_expired
from app.modules.capsules.service import announce
from app.modules.capsules.voice import VoiceWork
from app.modules.imports.classics import ClassicsWork
from app.modules.imports.photos import PhotoFinder
from app.modules.imports.wikimedia import Wikimedia
from app.modules.imports.work import ImportWork
from app.modules.media.service import MediaWork
from app.modules.outbox.service import process_outbox
from app.modules.reminders.service import tell_people
from app.modules.studio.photos import purge_unused
from app.modules.votes.service import announce as announce_winners
from app.sitewide.privacy.retention import forget_old

CHECK_DEPENDENCIES = "system.check_dependencies"
DISPATCH_OUTBOX = "outbox.dispatch"
PURGE_ACCOUNTS = "accounts.purge_expired"
PURGE_MEDIA = "media.purge_unused"
FORGET = "privacy.forget_old"
ANNOUNCE = "capsules.announce"
COUNT_VOTES = "votes.announce"
REMIND = "reminders.tell"


def register_tasks(celery: Celery, settings: Settings) -> None:
    """Attach the jobs to a Celery application."""

    # Not shared: Celery would otherwise copy the job, with these settings, to every other app.
    @celery.task(name=CHECK_DEPENDENCIES, shared=False)
    def check_dependencies() -> dict[str, Any]:
        """Report what the worker itself can reach, which may differ from the API."""
        with open_services(settings) as services:
            return check_readiness(services.checks).model_dump()

    @celery.task(name=DISPATCH_OUTBOX, shared=False, ignore_result=True)
    def dispatch_outbox() -> None:
        """Do the work that waits in the outbox."""
        with open_sessions(settings) as factory:
            emails = AccountEmails(settings.app_base_url, factory, create_mailer(settings))
            store = FileStore(settings)
            media = MediaWork(factory, store)
            library = Wikimedia()
            imports = ImportWork(factory, store, library, media)
            classics = ClassicsWork(factory, PhotoFinder(factory, store, library, media))
            embedder = create_embedder(settings)
            vectors = EmbeddingWork(factory, embedder)
            model, budget = create_model(settings), settings.ai_daily_budget
            assistant = AssistantWork(factory, embedder, model, budget)
            meter = Meter(factory, model, budget)
            photos = PhotoWork(factory, store, meter)
            kitchen = KitchenWork(factory, store, meter, embedder)
            translations = TranslationWork(factory, meter)
            estimates = EstimateWork(factory, meter)
            models = (assistant, photos, kitchen, translations, estimates)
            workers = (emails, media, VoiceWork(store), imports, classics, vectors, *models)
            process_outbox(factory, {k: do for w in workers for k, do in w.handlers().items()})

    @celery.task(name=PURGE_ACCOUNTS, shared=False, ignore_result=True)
    def purge_accounts() -> None:
        """Forget expired sessions and links."""
        with open_sessions(settings) as factory, factory.begin() as db:
            purge_expired(db)

    @celery.task(name=PURGE_MEDIA, shared=False, ignore_result=True)
    def purge_media() -> None:
        """Forget the photos that no recipe uses, and those of the pantries."""
        with open_sessions(settings) as factory, factory.begin() as db:
            purge_unused(db)
            store = FileStore(settings)
            purge_photos(db, store)
            purge_requests(db, store)

    @celery.task(name=FORGET, shared=False, ignore_result=True)
    def forget() -> None:
        """Delete what is older than the delays of the privacy page."""
        with open_sessions(settings) as factory, factory.begin() as db:
            forget_old(db)

    @celery.task(name=ANNOUNCE, shared=False, ignore_result=True)
    def announce_capsules() -> None:
        """Tell the authors whose capsule opens today."""
        with open_sessions(settings) as factory, factory.begin() as db:
            announce(db)

    @celery.task(name=COUNT_VOTES, shared=False, ignore_result=True)
    def count_votes() -> None:
        """Name the winners of the votes whose hour has passed."""
        with open_sessions(settings) as factory, factory.begin() as db:
            announce_winners(db)

    @celery.task(name=REMIND, shared=False, ignore_result=True)
    def remind() -> None:
        """Say in the evening what the meals of the next days ask for."""
        with open_sessions(settings) as factory, factory.begin() as db:
            tell_people(db, datetime.now(UTC))
