"""Commands for the operator: `python -m app.manage --help`."""

import argparse

from app.core.config import Settings
from app.infrastructure.orm import open_sessions
from app.modules.accounts.invitations import create_invitation
from app.modules.accounts.models import Role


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
    options = parser.parse_args()
    role = Role.ADMINISTRATOR if options.administrator else Role.MEMBER
    print(invite(Settings(), role))


if __name__ == "__main__":
    main()
