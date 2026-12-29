"""The home that some people share. A program reads who is there, and changes nothing of it."""

from typing import Annotated

from fastapi import APIRouter, Depends, Request

from app.api.v1.dependencies import CurrentUser, Db, Limiter, LinkSecret, client_address
from app.api.v1.token_access import HouseholdReader
from app.modules.homes import service
from app.modules.homes.models import Home
from app.modules.homes.schemas import Door, HomeLink, MyHome, NewHome

router = APIRouter(tags=["home"])


def _own(user: CurrentUser, db: Db) -> Home:
    return service.need_home(db, user.id)


def _hold_link(
    request: Request, limiter: Limiter, secret: LinkSecret, user: CurrentUser, db: Db
) -> Home:
    limiter.hit("home", client_address(request), limit=30, seconds=60)
    return service.find_by_link(db, secret)


OwnHome = Annotated[Home, Depends(_own)]
HeldHome = Annotated[Home, Depends(_hold_link)]


@router.get("/me/home", operation_id="getHome")
def get_home(user: HouseholdReader, db: Db) -> MyHome:
    """Return the home of the person and who shares it, or nothing."""
    home = service.find_home(db, user.id)
    return MyHome(home=service.describe(db, home, user.id) if home else None)


@router.post("/me/home", operation_id="startHome", status_code=201)
def start_home(body: NewHome, user: CurrentUser, db: Db) -> MyHome:
    """Start a home. Nobody else is there yet."""
    home = service.start_home(db, user.id, body.name)
    return MyHome(home=service.describe(db, home, user.id))


@router.patch("/me/home", operation_id="renameHome", status_code=204)
def rename_home(body: NewHome, home: OwnHome) -> None:
    """Change the name on the door."""
    home.name = body.name


@router.delete("/me/home", operation_id="leaveHome", status_code=204)
def leave_home(home: OwnHome, user: CurrentUser, db: Db) -> None:
    """Leave. Each one keeps what they wrote."""
    service.leave_home(db, home, user.id)


@router.post("/me/home/link", operation_id="inviteHome")
def invite(home: OwnHome, db: Db) -> HomeLink:
    """Make a link for one person, for 7 days. The older one stops."""
    return service.make_link(db, home)


@router.delete("/me/home/link", operation_id="stopHomeLink", status_code=204)
def stop_link(home: OwnHome) -> None:
    """Forget the link."""
    service.stop_link(home)


@router.delete("/me/home/members/{handle}", operation_id="takeOutOfHome", status_code=204)
def take_out(handle: str, home: OwnHome, user: CurrentUser, db: Db) -> None:
    """Take someone out. For the first person of the home."""
    service.take_out(db, home, user.id, handle)


@router.get("/homes/held", operation_id="readHomeLink")
def read_link(home: HeldHome, db: Db) -> Door:
    """Say which home a link opens, before anyone comes in."""
    return service.read_door(db, home)


@router.post("/homes/held/join", operation_id="joinHome")
def join_home(home: HeldHome, user: CurrentUser, db: Db) -> MyHome:
    """Come in. The link stops."""
    service.join_home(db, home, user.id)
    return MyHome(home=service.describe(db, home, user.id))
