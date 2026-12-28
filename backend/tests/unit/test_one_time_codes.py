"""Codes of an authenticator application, checked with the examples of RFC 6238."""

import pytest

from app.modules.accounts.one_time_codes import code_at, find_step, setup_address

SECRET = b"12345678901234567890"


@pytest.mark.parametrize(
    ("moment", "expected"),
    [
        (59, "287082"),
        (1111111109, "081804"),
        (1111111111, "050471"),
        (1234567890, "005924"),
        (2000000000, "279037"),
        (20000000000, "353130"),
    ],
)
def test_codes_are_those_of_the_standard(moment: int, expected: str) -> None:
    assert code_at(SECRET, moment // 30) == expected


def test_a_clock_can_be_30_seconds_wrong_and_no_more() -> None:
    now = 1_000_000 * 30
    found = [
        find_step(SECRET, code_at(SECRET, 1_000_000 + gap), now, after=0) for gap in range(-2, 3)
    ]

    assert found == [None, 999_999, 1_000_000, 1_000_001, None]


def test_a_code_works_once() -> None:
    now = 1_000_000 * 30
    code = code_at(SECRET, 1_000_000)

    assert find_step(SECRET, code, now, after=1_000_000) is None


def test_the_address_opens_an_authenticator_application() -> None:
    address = setup_address(SECRET, "ada@example.com")

    assert address == (
        "otpauth://totp/Culinary%20Atlas:ada%40example.com"
        "?secret=GEZDGNBVGY3TQOJQGEZDGNBVGY3TQOJQ&issuer=Culinary%20Atlas"
    )
