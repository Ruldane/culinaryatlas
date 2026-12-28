"""Run every check of the repository, in parallel: `python scripts/check.py`.

Python tools run in Docker, so the result is the same on every computer. Node tools run
directly. Use `--no-e2e` to leave out the browser tests and the images they need.
"""

import argparse
import io
import os
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from filecmp import dircmp
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FRONTEND = ROOT / "frontend"
COMPOSE = ["docker", "compose", "--progress", "quiet", "-f", "compose.test.yaml"]
NPX = shutil.which("npx") or "npx"
RUFF = "ruff format --check {paths} && ruff check {paths}"


@dataclass
class Result:
    """Outcome of one check."""

    name: str
    passed: bool
    seconds: float
    output: str


def run(
    name: str, command: list[str], cwd: Path = ROOT, env: dict[str, str] | None = None
) -> Result:
    """Run one command and keep its output for the report."""
    start = time.monotonic()
    done = subprocess.run(  # noqa: S603 - every command is written in this file
        command,
        cwd=cwd,
        env=os.environ | (env or {}),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    return Result(name, done.returncode == 0, time.monotonic() - start, done.stdout.strip())


def in_container(name: str, service: str, script: str) -> Result:
    """Run a shell line in one of the tool containers."""
    return run(name, [*COMPOSE, "run", "--rm", "--no-deps", "-T", service, "sh", "-c", script])


def differences(comparison: dircmp[str]) -> list[str]:
    """List the files that differ between two folders, at any depth."""
    found = [*comparison.left_only, *comparison.right_only, *comparison.diff_files]
    for child in comparison.subdirs.values():
        found += differences(child)
    return found


def check_api_client() -> Result:
    """Generate the typed client again and compare it with the committed one."""
    with tempfile.TemporaryDirectory() as folder:
        result = run(
            "frontend api client", [NPX, "openapi-ts"], FRONTEND, {"API_CLIENT_OUTPUT": folder}
        )
        if result.passed:
            changed = differences(dircmp(FRONTEND / "src/lib/api/generated", folder))
            result.passed = not changed
            result.output = f"Run `npm run api:generate` in frontend/. Changed: {changed}"
    return result


def prepare(e2e: bool) -> list[Result]:
    """Build the images, then start the services."""
    profiles = ["--profile", "tools", *(["--profile", "e2e"] if e2e else [])]
    build = run("build images", [*COMPOSE, *profiles, "build"])
    if not build.passed:
        return [build]
    services = ["web"] if e2e else ["postgres", "redis", "storage"]
    # `web` depends on every other service, so starting it starts the whole stack.
    profile = ["--profile", "e2e"] if e2e else []
    return [build, run("start services", [*COMPOSE, *profile, "up", "-d", "--wait", *services])]


def main() -> int:
    """Run the checks, print a report and return the process exit code."""
    # The tools print symbols that the default encoding of Windows cannot write.
    if isinstance(sys.stdout, io.TextIOWrapper):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--no-e2e", action="store_true", help="leave out the browser tests")
    e2e = not parser.parse_args().no_e2e

    results = prepare(e2e)
    if all(result.passed for result in results):
        with ThreadPoolExecutor(max_workers=5) as pool:
            jobs = [
                pool.submit(
                    in_container,
                    "backend unit",
                    "backend-tools",
                    "pytest -q tests/unit tests/api ../scripts/tests",
                ),
                pool.submit(
                    in_container,
                    "backend features",
                    "backend-tools",
                    "pytest -q -n 3 tests/features",
                ),
                pool.submit(
                    in_container,
                    "backend integration",
                    "backend-tools",
                    "pytest -q tests/integration",
                ),
                pool.submit(
                    in_container,
                    "backend quality",
                    "backend-tools",
                    RUFF.format(paths=". ../scripts") + " && mypy",
                ),
                pool.submit(in_container, "mcp tests", "mcp-tools", "pytest -q"),
                pool.submit(
                    in_container, "mcp quality", "mcp-tools", RUFF.format(paths=".") + " && mypy"
                ),
                pool.submit(run, "frontend unit", [NPX, "vitest", "run", "--coverage"], FRONTEND),
                pool.submit(
                    run, "frontend lint", [NPX, "eslint", ".", "--max-warnings", "0"], FRONTEND
                ),
                pool.submit(run, "frontend types", [NPX, "tsc", "-b"], FRONTEND),
                pool.submit(run, "frontend format", [NPX, "prettier", "--check", "."], FRONTEND),
                pool.submit(check_api_client),
                pool.submit(run, "file sizes", [sys.executable, "scripts/check_file_sizes.py"]),
            ]
            results += [job.result() for job in jobs]
        if e2e:
            # Alone, so that the other checks cannot slow the browsers down.
            results.append(run("browser tests", [NPX, "playwright", "test"], FRONTEND))

    for result in results:
        if not result.passed:
            print(f"\n===== {result.name} =====\n{result.output}\n")
    for result in results:
        print(f"{'ok  ' if result.passed else 'FAIL'} {result.name} ({result.seconds:.0f}s)")
    return 0 if all(result.passed for result in results) else 1


if __name__ == "__main__":
    sys.exit(main())
