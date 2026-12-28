"""Safety settings of the worker."""

from app.core.config import Settings
from app.worker.celery_app import create_celery


def test_jobs_are_json_only_bounded_and_survive_a_crash(offline_settings: Settings) -> None:
    conf = create_celery(offline_settings).conf

    assert conf.accept_content == ["json"]
    assert conf.task_acks_late is True
    assert conf.task_reject_on_worker_lost is True
    assert 0 < conf.task_soft_time_limit < conf.task_time_limit
    # Redis gives a job to a second worker after this delay, so it must outlast any job.
    assert conf.broker_transport_options["visibility_timeout"] > conf.task_time_limit


def test_the_dependency_job_reports_failures(offline_settings: Settings) -> None:
    celery = create_celery(offline_settings)

    report = celery.tasks["system.check_dependencies"].apply().get()

    assert report == {
        "ready": False,
        "checks": dict.fromkeys(("database", "queue", "storage"), "unavailable"),
    }
