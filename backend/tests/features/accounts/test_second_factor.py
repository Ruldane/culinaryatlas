"""A code from the phone, on top of the password."""

import base64
import time
from collections.abc import Callable, Iterator
from typing import Any
from urllib.parse import parse_qs, urlsplit

import pytest
from fastapi import FastAPI

from app.core.config import Settings
from app.modules.accounts.models import Role
from app.modules.accounts.one_time_codes import code_at
from tests.features.browser import Browser, error_code
from tests.features.people import PASSWORD, Join

Scalar = Callable[..., Any]
EMAIL = "ada@example.com"


class Phone:
    """An authenticator application. Each code belongs to a new period."""

    def __init__(self, address: str) -> None:
        self._secret = base64.b32decode(parse_qs(urlsplit(address).query)["secret"][0])
        # The server accepts the period before, the current one and the next one.
        self._step = int(time.time()) // 30 - 2

    def code(self) -> str:
        self._step += 1
        return code_at(self._secret, self._step)


def turn_on(browser: Browser) -> tuple[Phone, list[str]]:
    started = browser.post("/me/second-factor", {"password": PASSWORD})
    assert started.status_code == 200, started.text
    phone = Phone(started.json()["address"])
    confirmed = browser.post("/me/second-factor/confirm", {"code": phone.code()})
    assert confirmed.status_code == 200, confirmed.text
    return phone, confirmed.json()["codes"]


@pytest.fixture
def asks_administrators(running_app: FastAPI) -> Iterator[None]:
    """As in production."""
    settings: Settings = running_app.state.settings
    running_app.state.settings = settings.model_copy(update={"admin_second_factor": True})
    yield
    running_app.state.settings = settings


def test_once_on_the_password_alone_is_not_enough(
    join: Join, new_browser: Callable[[], Browser], scalar: Scalar
) -> None:
    ada = join("ada")
    phone, _ = turn_on(ada)
    assert ada.get("/me").json()["second_factor"] is True

    other = new_browser()
    assert error_code(other.sign_in(EMAIL, PASSWORD)) == "code_required"
    assert error_code(other.sign_in(EMAIL, PASSWORD, "000000")) == "code_invalid"
    assert other.get("/auth/session").json()["user"] is None
    # Nothing says that a code is needed to someone who does not know the password.
    assert error_code(other.sign_in(EMAIL, "a wrong password")) == "credentials_invalid"

    code = phone.code()
    assert other.sign_in(EMAIL, PASSWORD, f"{code[:3]} {code[3:]}").status_code == 200
    assert error_code(new_browser().sign_in(EMAIL, PASSWORD, code)) == "code_invalid"
    stored = scalar("SELECT secret FROM second_factors")
    assert phone._secret not in stored


def test_a_recovery_code_works_once(join: Join, new_browser: Callable[[], Browser]) -> None:
    _, codes = turn_on(join("ada"))
    assert len(set(codes)) == 10

    assert new_browser().sign_in(EMAIL, PASSWORD, codes[3].upper()).status_code == 200
    assert error_code(new_browser().sign_in(EMAIL, PASSWORD, codes[3])) == "code_invalid"
    assert new_browser().sign_in(EMAIL, PASSWORD, codes[4]).status_code == 200


def test_turning_it_on_ends_the_other_sessions(
    join: Join, new_browser: Callable[[], Browser]
) -> None:
    ada, other = join("ada"), new_browser()
    other.sign_in(EMAIL, PASSWORD)

    turn_on(ada)

    assert other.get("/me").status_code == 401
    assert ada.get("/me").status_code == 200


def test_it_starts_with_the_password_and_a_right_code(join: Join) -> None:
    ada = join("ada")
    assert error_code(ada.post("/me/second-factor", {"password": "wrong"})) == "password_wrong"
    assert error_code(ada.post("/me/second-factor/confirm", {"code": "123456"})) == (
        "second_factor_not_started"
    )

    assert ada.post("/me/second-factor", {"password": PASSWORD}).status_code == 200
    assert error_code(ada.post("/me/second-factor/confirm", {"code": "12345"})) == "code_invalid"
    assert ada.get("/me").json()["second_factor"] is False


def test_it_is_removed_with_the_password_and_a_code(
    join: Join, new_browser: Callable[[], Browser]
) -> None:
    ada = join("ada")
    phone, codes = turn_on(ada)
    assert error_code(ada.post("/me/second-factor", {"password": PASSWORD})) == "code_required"
    path = "/me/second-factor/remove"
    assert error_code(ada.post(path, {"password": PASSWORD})) == "code_required"
    assert error_code(ada.post(path, {"password": "x", "code": codes[0]})) == "password_wrong"

    assert ada.post(path, {"password": PASSWORD, "code": phone.code()}).status_code == 204

    assert new_browser().sign_in(EMAIL, PASSWORD).status_code == 200


def test_guesses_are_limited(join: Join) -> None:
    ada = join("ada")
    turn_on(ada)
    path = "/me/second-factor/remove"
    wrong = [ada.post(path, {"password": PASSWORD, "code": "000000"}) for _ in range(11)]

    assert error_code(wrong[0]) == "code_invalid"
    assert error_code(wrong[-1]) == "rate_limited"


@pytest.mark.usefixtures("asks_administrators")
def test_an_administrator_is_a_member_until_it_is_on(join: Join) -> None:
    admin = join("ada", Role.ADMINISTRATOR)
    assert admin.get("/me").json()["needs_second_factor"] is True
    assert error_code(admin.get("/admin/invitations")) == "second_factor_required"

    turn_on(admin)

    assert admin.get("/me").json()["needs_second_factor"] is False
    assert admin.get("/admin/invitations").status_code == 200


@pytest.mark.usefixtures("asks_administrators")
def test_a_member_can_do_without_it(join: Join) -> None:
    ada = join("ada")

    assert ada.get("/me").json()["needs_second_factor"] is False
    assert error_code(ada.get("/admin/invitations")) == "forbidden"
