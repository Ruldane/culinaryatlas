"""Look for forgotten secrets, and for known flaws in the packages and the images.

    python scripts/check_security.py

It fails when a secret was ever committed, or when a serious flaw has a correction that we
did not take. What has no correction yet is only counted.
"""

import json
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCKER = shutil.which("docker") or "docker"
GITLEAKS = "zricethezav/gitleaks:v8.30.1"
GRYPE = "anchore/grype:v0.124.0"
SERIOUS = {"High", "Critical"}
# What we build, from what file, and where it stands.
BUILT = {"backend": "backend", "mcp": "mcp", "web": "frontend", "proxy": "deploy"}
# Flaws with a correction that we cannot take yet. Each one needs a reason.
ACCEPTED: dict[str, str] = {}


def docker(*arguments: str, capture: bool = False) -> subprocess.CompletedProcess[str]:
    """Run one Docker command."""
    return subprocess.run(  # noqa: S603 - every command is written in this file
        [DOCKER, *arguments],
        cwd=ROOT,
        check=False,
        text=True,
        encoding="utf-8",
        stdout=subprocess.PIPE if capture else None,
    )


def no_secret() -> bool:
    """Read every commit, and the files that are not committed yet."""
    volume = ["run", "--rm", "--volume", f"{ROOT.as_posix()}:/repo:ro", GITLEAKS]
    return docker(*volume, "git", "/repo", "--no-banner", "--redact").returncode == 0


def flaws(archive: Path) -> list[dict[str, str]]:
    """Return the known flaws of an image."""
    options = ["run", "--rm", "--volume", "culinary-grype:/db", "--env", "GRYPE_DB_CACHE_DIR=/db"]
    options += ["--env", "GRYPE_CHECK_FOR_APP_UPDATE=false"]
    options += ["--volume", f"{archive.parent.as_posix()}:/images:ro", GRYPE]
    done = docker(
        *options, f"docker-archive:/images/{archive.name}", "-q", "-o", "json", capture=True
    )
    if done.returncode:
        raise SystemExit("The images could not be read.")
    return [
        {
            "id": found["vulnerability"]["id"],
            "severity": found["vulnerability"]["severity"],
            "state": found["vulnerability"]["fix"]["state"],
            "fixed": ", ".join(found["vulnerability"]["fix"]["versions"]),
            "package": f"{found['artifact']['name']} {found['artifact']['version']}",
        }
        for found in json.loads(done.stdout)["matches"]
    ]


def check_image(name: str, folder: Path) -> bool:
    """Build an image from fresh bases, and refuse a serious flaw that is corrected."""
    tag = f"culinary-{name}:scan"
    target = [] if name == "proxy" else ["--target", "production"]
    if docker("build", "--quiet", "--pull", *target, "--tag", tag, BUILT[name]).returncode:
        return False
    archive = folder / f"{name}.tar"
    docker("save", tag, "--output", str(archive))
    found = flaws(archive)
    late = {
        (one["package"], one["id"], one["severity"], one["fixed"])
        for one in found
        if one["severity"] in SERIOUS and one["state"] == "fixed" and one["id"] not in ACCEPTED
    }
    for line in sorted(late):
        print("  ", *line)
    waiting = Counter(one["severity"] for one in found if one["state"] != "fixed")
    print(
        f"{'FAIL' if late else 'ok  '} {name}: without correction yet {dict(waiting)}", flush=True
    )
    return not late


def main() -> int:
    """Run every part, even after one failed."""
    results = [no_secret()]
    with tempfile.TemporaryDirectory(prefix="scan-") as folder:
        results += [check_image(name, Path(folder)) for name in BUILT]
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
