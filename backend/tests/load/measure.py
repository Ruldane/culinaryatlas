"""Measure the answers of the API with many recipes and many readers at once.

    python -m tests.load.measure [--recipes 10000] [--readers 20] [--seconds 8]

Runs in the container of the tools, against the database server of the tests. The readers
share the computer with the site, so a real site answers faster for the same work.
"""

import argparse
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import quantiles

import httpx2
from sqlalchemy import create_engine, make_url, text
from sqlalchemy.orm import Session

from app.ai.retrieval.search import Limits, search_by_meaning
from tests.load.catalog import fill

BACKEND = Path(__file__).resolve().parents[2]
SITE = "http://127.0.0.1:8099"
DATABASE = "culinary_load"

PATHS = {
    "newest recipes": "/api/v1/recipes",
    "far page of a filter": "/api/v1/recipes?max_time=60&difficulty=easy&limit=24",
    "common word": "/api/v1/recipes?query=soup",
    "rare word": "/api/v1/recipes?query=n777",
    "misspelled word": "/api/v1/recipes?query=tortila",
    "unknown word": "/api/v1/recipes?query=zzxqwv",
    "country": "/api/v1/recipes?country=JP",
    "two ingredients": "/api/v1/recipes?ingredient=garlic&ingredient=onion",
    "one recipe": "/api/v1/recipes/made-42",
    "map": "/api/v1/countries",
    "one country": "/api/v1/countries/JP",
    "names of ingredients": "/api/v1/ingredients",
    "what can I cook": "/api/v1/matches?have=garlic&have=onion&have=tomato&without_group=milk",
}


class Question:
    """A vector without meaning, to time the search in the database alone."""

    model = "load"
    farthest = 2.0

    def embed_question(self, _: str) -> list[float]:
        """Return any direction."""
        return [0.05] * 384


def environment() -> dict[str, str]:
    """Return the settings of the measured API."""
    tests = os.environ["TEST_DATABASE_URL"]
    url = make_url(tests).set(database=DATABASE).render_as_string(hide_password=False)
    return os.environ | {
        "APP_ENV": "test",
        "APP_BASE_URL": SITE,
        "DATABASE_URL": url,
        "REDIS_JOBS_URL": os.environ["TEST_REDIS_URL"],
        "STORAGE_URL": os.environ["TEST_STORAGE_URL"],
        "STORAGE_ACCESS_KEY": os.environ["TEST_STORAGE_ACCESS_KEY"],
        "STORAGE_SECRET_KEY": os.environ["TEST_STORAGE_SECRET_KEY"],
        "SMTP_HOST": "127.0.0.1",
        "RATE_LIMIT_MULTIPLIER": "1000000",
    }


def prepare(settings: dict[str, str], recipes: int) -> None:
    """Create the database again and fill it."""
    server = create_engine(os.environ["TEST_DATABASE_URL"], isolation_level="AUTOCOMMIT")
    with server.connect() as connection:
        connection.execute(text(f"DROP DATABASE IF EXISTS {DATABASE} WITH (FORCE)"))
        connection.execute(text(f"CREATE DATABASE {DATABASE}"))
    server.dispose()
    for command in (["alembic", "upgrade", "head"], ["app.manage", "load-samples"]):
        subprocess.run(  # noqa: S603
            [sys.executable, "-m", *command],
            cwd=BACKEND,
            env=settings,
            check=True,
            capture_output=True,
        )
    fill(create_engine(settings["DATABASE_URL"]), recipes)


def read(path: str, end: float) -> list[float]:
    """Read one page again and again, as one person without patience."""
    times = []
    with httpx2.Client(base_url=SITE, timeout=30) as client:
        while time.monotonic() < end:
            start = time.perf_counter()
            client.get(path).raise_for_status()
            times.append((time.perf_counter() - start) * 1000)
    return times


def report(name: str, times: list[float], seconds: float) -> None:
    """Print one line: half of the answers, 19 out of 20, and how many in a second."""
    cuts = quantiles(times, n=20)
    print(f"| {name} | {cuts[9]:.0f} | {cuts[18]:.0f} | {len(times) / seconds:.0f} |", flush=True)


def main() -> int:
    """Fill, start, measure."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recipes", type=int, default=10_000)
    parser.add_argument("--readers", type=int, default=20)
    parser.add_argument("--seconds", type=float, default=8)
    options = parser.parse_args()
    settings = environment()
    prepare(settings, options.recipes)
    command = "uvicorn app.main:create_app --factory --port 8099 --workers 2 --no-access-log"
    server = subprocess.Popen(  # noqa: S603
        [sys.executable, "-m", *command.split()], cwd=BACKEND, env=settings
    )
    try:
        with httpx2.Client(transport=httpx2.HTTPTransport(retries=8)) as client:
            client.get(f"{SITE}/ready").raise_for_status()
        print(f"| {options.recipes} recipes, {options.readers} readers | half, ms | 95%, ms | /s |")
        print("|---|---|---|---|")
        for name, path in PATHS.items():
            end = time.monotonic() + options.seconds
            with ThreadPoolExecutor(options.readers) as pool:
                jobs = [pool.submit(read, path, end) for _ in range(options.readers)]
                times = [one for job in jobs for one in job.result()]
            report(name, times, options.seconds)
        times = []
        with Session(create_engine(settings["DATABASE_URL"])) as db:
            for _ in range(20):
                start = time.perf_counter()
                search_by_meaning(db, Question(), "", Limits())
                times.append((time.perf_counter() - start) * 1000)
        report("search by meaning, one reader, database only", times, sum(times) / 1000)
    finally:
        server.terminate()
        server.wait()
    return 0


if __name__ == "__main__":
    sys.exit(main())
