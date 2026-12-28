"""Rehearse the production site on this computer, then a disaster and its repair.

    python scripts/rehearse_production.py

It starts compose.production.yaml under another name, with real encryption on localhost and
invented secrets. It checks the door, saves the site, destroys it, restores it, and deletes
again the account that left after the backup. Everything it made is removed at the end.
"""

import http.client
import secrets
import ssl
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from backup import MANAGE, Site, create, restore
from visitor import PORT, Person, picture, wait_for

PROJECT = "culinary-rehearsal"
FILES = ["compose.production.yaml", "compose.rehearsal.yaml"]
PLAIN_PORT = 8542
ROOT_CERTIFICATE = "/data/caddy/pki/authorities/local/root.crt"
CERTIFICATE = [
    "openssl",
    "req",
    "-x509",
    "-newkey",
    "rsa:2048",
    "-nodes",
    "-days",
    "2",
    "-keyout",
    "mail.key",
    "-out",
    "mail.crt",
    "-subj",
    "/CN=mail",
    "-addext",
    "subjectAltName=DNS:mail",
]


def write_settings(folder: Path) -> Path:
    """Invent the secrets of the site, and a certificate for its mail server."""
    settings = {
        "SITE_HOST": "localhost",
        "SITE_PORT_SUFFIX": f":{PORT}",
        "SITE_VERSION": "rehearsal",
        "HTTP_PORT": f"127.0.0.1:{PLAIN_PORT}",
        "HTTPS_PORT": f"127.0.0.1:{PORT}",
        "OPERATOR_EMAIL": "operator@site.example",
        "SMTP_HOST": "mail",
        "SMTP_PORT": "1025",
        "SMTP_USER": "site",
        "MAIL_FROM": "Rehearsal <hello@site.example>",
        "EMBEDDINGS_URL": "",
        "REHEARSAL_FOLDER": folder.as_posix(),
    }
    for name in ("POSTGRES_PASSWORD", "STORAGE_SECRET_KEY", "APP_SECRET_KEY", "SMTP_PASSWORD"):
        settings[name] = secrets.token_hex(32)
    lines = "".join(f"{name}={value}\n" for name, value in settings.items())
    (folder / "settings.env").write_text(lines, encoding="utf-8")
    subprocess.run(CERTIFICATE, cwd=folder, capture_output=True, check=True)  # noqa: S603
    return folder / "settings.env"


class Rehearsal:
    """The steps, in order. The first one that goes wrong stops everything."""

    def __init__(self, folder: Path) -> None:
        self.folder = folder
        self.site = Site(FILES, str(write_settings(folder)), PROJECT)
        self.password = secrets.token_urlsafe(24)
        self.photo = ""

    def expect(self, what: str, found: object, wanted: object = True) -> None:
        """Print one checked fact."""
        if found != wanted:
            raise SystemExit(f"FAIL {what}: {found!r} instead of {wanted!r}")
        print(f"ok   {what}", flush=True)

    def person(self, name: str = "") -> Person:
        """Open a browser that trusts this installation only."""
        self.site.save(self.folder / "root.crt", "exec", "-T", "proxy", "cat", ROOT_CERTIFICATE)
        return Person(ssl.create_default_context(cafile=self.folder / "root.crt"), name)

    def start(self) -> None:
        """Start everything except the search by meaning, whose model is a large download."""
        self.site.run("up", "-d", "--build", "--wait", "mail", "proxy", "worker")

    def check_door(self) -> None:
        """Look at the site as a stranger."""
        plain = http.client.HTTPConnection("localhost", PLAIN_PORT, timeout=10)
        plain.request("GET", "/")
        moved = plain.getresponse()
        self.expect("plain HTTP is sent to HTTPS", moved.status, 308)
        visitor = self.person()
        home = visitor.ask("GET", "/")
        self.expect("the home page opens with a valid certificate", home.status, 200)
        self.expect("HSTS", home.headers.get("strict-transport-security"), "max-age=31536000")
        self.expect(
            "content policy", "default-src 'none'" in home.headers["content-security-policy"]
        )
        self.expect("no server name", "server" in home.headers, wanted=False)
        self.expect("the API is ready", visitor.ask("GET", "/ready").status, 200)
        policy = visitor.ask("GET", "/api/v1/countries").headers.get("x-content-type-options")
        self.expect("the API forbids guessing a type", policy, "nosniff")
        self.expect("a body of 12 MB is refused", self.refuses(visitor, b"x" * 12_000_000))
        ports = "{{range .Publishers}}{{$.Service}}={{.PublishedPort}} {{end}}"
        published = {
            line.split("=")[0]
            for line in self.site.ask("ps", "--format", ports) or []
            if not line.endswith("=0")
        }
        self.expect("only the door is published", published - {"mail"}, {"proxy"})

    def refuses(self, visitor: Person, body: bytes) -> bool:
        """Tell whether the door closes, with an answer or while the body still arrives."""
        try:
            return visitor.ask("POST", "/api/v1/auth/login", body).status == 413
        except (ConnectionError, ssl.SSLError):
            return True

    def invite(self, *options: str) -> str:
        """Ask the site for an invitation, as the operator does."""
        link = self.site.ask("exec", "-T", "api", *MANAGE, "invite", *options)
        self.expect("an invitation", bool(link))
        return (link or [""])[-1].split("invitation=")[1]

    def live(self) -> tuple[Person, Person]:
        """Let two people use the site."""
        ada, bob = self.person("ada"), self.person("bob")
        ada.register(self.invite("--administrator"), self.password)
        bob.register(self.invite(), self.password)
        # The mail server refuses anything else, and both people had to read an email.
        print("ok   emails leave with encryption and a password", flush=True)
        login = ada.sign_in(self.password)
        cookie = login.cookies[0].lower()
        self.expect(
            "the cookie is protected", all(word in cookie for word in ("secure", "httponly"))
        )
        status = ada.ask("GET", "/api/v1/admin/status").status
        self.expect("an administrator needs a second factor", status, 403)
        self.photo = str(ada.ask("POST", "/api/v1/media", picture()).json()["id"])
        self.expect("a photo is prepared", self.photo_opens(ada))
        return ada, bob

    def photo_opens(self, person: Person) -> bool:
        """Wait until the photo can be seen."""
        path = f"/api/v1/media/{self.photo}/small"
        return wait_for("the photo", lambda: person.ask("GET", path).status == 200)

    def lose_everything(self, bob: Person) -> None:
        """Save, let somebody leave, destroy, restore."""
        saved = create(self.site, self.folder / "backups")
        gone = bob.ask("POST", "/api/v1/me/delete", {"password": self.password})
        self.expect("somebody leaves after the backup", gone.status, 204)
        erased = self.site.ask("exec", "-T", "api", *MANAGE, "list-erased") or []
        self.expect("their number is known", len(erased), 1)
        self.site.run("down", "--volumes")
        print("ok   the database, the photos and the certificates are destroyed", flush=True)
        started = time.monotonic()
        self.site.run("up", "-d", "--wait", "mail")
        restore(self.site, saved, erased)
        print(f"ok   restored in {time.monotonic() - started:.0f} seconds", flush=True)
        ada, bob = self.person("ada"), self.person("bob")
        self.expect("the first person signs in again", ada.sign_in(self.password).status, 200)
        self.expect("their photo is back", self.photo_opens(ada))
        self.expect("the second one is still gone", bob.sign_in(self.password).status, 401)

    def clean(self) -> None:
        """Remove what this script made, and nothing else: the name of the project is its own."""
        self.site.run("down", "--volumes", "--remove-orphans")


def main() -> int:
    """Run every step."""
    with tempfile.TemporaryDirectory(prefix="rehearsal-") as name:
        rehearsal = Rehearsal(Path(name).resolve())
        try:
            rehearsal.start()
            rehearsal.check_door()
            _, bob = rehearsal.live()
            rehearsal.lose_everything(bob)
        finally:
            rehearsal.clean()
    print("The rehearsal went well.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
