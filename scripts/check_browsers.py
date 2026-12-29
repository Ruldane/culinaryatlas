"""Run every browser journey on Firefox and on the engine of Safari, before a release.

    python scripts/check_browsers.py

The browsers run in the official container of Playwright, because the engine of Safari does
not start on every computer. The test site of compose.test.yaml must be running, as it is
after scripts/check.py.
"""

import json
import os
import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FRONTEND = ROOT / "frontend"
NAME, PORT = "culinary-browsers", 8546


def version() -> str:
    """Return the version of the tests: the browsers must have the same."""
    package = FRONTEND / "node_modules/@playwright/test/package.json"
    return str(json.loads(package.read_text(encoding="utf-8"))["version"])


def main() -> int:
    """Start the browsers, run the journeys, stop the browsers."""
    number = version()
    image = f"mcr.microsoft.com/playwright:v{number}-noble"
    serve = f"npx -y playwright@{number} run-server --port {PORT} --host 0.0.0.0"
    docker = shutil.which("docker") or "docker"
    # This server asks for no password, so only this computer reaches it.
    options = ["--rm", "--init", "--detach", "--name", NAME, "--user", "pwuser"]
    options += ["--publish", f"127.0.0.1:{PORT}:{PORT}", "--workdir", "/home/pwuser"]
    subprocess.run([docker, "run", *options, image, "sh", "-c", serve], check=True)  # noqa: S603
    try:
        wait_until_ready(docker)
        settings = {"BROWSER_SERVER": f"ws://127.0.0.1:{PORT}/"}
        npx = shutil.which("npx") or "npx"
        return subprocess.run(  # noqa: S603
            [npx, "playwright", "test", *sys.argv[1:]],
            cwd=FRONTEND,
            env=os.environ | settings,
            check=False,
        ).returncode
    finally:
        subprocess.run([docker, "stop", NAME], check=False, capture_output=True)  # noqa: S603


def wait_until_ready(docker: str) -> None:
    """Wait for the line that the server prints. Its port opens earlier than the server."""
    for _ in range(120):
        logs = subprocess.run(  # noqa: S603
            [docker, "logs", NAME], capture_output=True, text=True, check=True
        )
        if "Listening on" in logs.stdout + logs.stderr:
            with socket.create_connection(("127.0.0.1", PORT), timeout=5):
                return
        time.sleep(1)
    raise SystemExit("The browsers did not start.")


if __name__ == "__main__":
    sys.exit(main())
