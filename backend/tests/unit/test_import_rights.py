"""Which texts and photos may be shown."""

from dataclasses import replace

import pytest

from app.modules.imports.rights import check_text_license, read_photo_credits
from app.modules.imports.source import PhotoFile
from app.modules.imports.wikitext import PageRefusedError

CC = "https://creativecommons.org"
PAGE = "https://commons.wikimedia.org/wiki/File:Soup.jpg"
PHOTO = PhotoFile("https://x", PAGE, "<b>Ana</b> Lima", "CC BY 2.0", f"{CC}/licenses/by/2.0")


@pytest.mark.parametrize("path", ["", "deed.en"])
def test_the_approved_license_of_the_text(path: str) -> None:
    check_text_license(f"{CC}/licenses/by-sa/4.0/{path}")


@pytest.mark.parametrize("url", ["", f"{CC}/licenses/by-nc-sa/4.0/", f"{CC}/licenses/by-sa/5.0/"])
def test_another_license_of_the_text(url: str) -> None:
    with pytest.raises(PageRefusedError):
        check_text_license(url)


@pytest.mark.parametrize(
    "path",
    [
        "licenses/by/2.0",
        "licenses/by-sa/3.0/",
        "licenses/by-sa/2.5/es",
        "licenses/by-sa/4.0/deed.en",
        "publicdomain/zero/1.0/deed.en",
    ],
)
def test_a_free_photo_has_credits(path: str) -> None:
    credits = read_photo_credits(replace(PHOTO, license_url=f"http://creativecommons.org/{path}"))

    assert credits is not None
    assert credits["attribution"] == "Ana Lima"
    assert credits["license_url"] == f"{CC}/{path}"


def test_a_photo_in_the_public_domain_links_to_its_page() -> None:
    credits = read_photo_credits(replace(PHOTO, license="Public domain", license_url=""))

    assert credits is not None
    assert credits["license_url"] == PAGE


@pytest.mark.parametrize(
    "changes",
    [
        {"license_url": f"{CC}/licenses/by-nc/2.0"},
        {"license_url": f"{CC}/licenses/by-nd/2.0"},
        {"license_url": "https://creativecommons.org.example.org/licenses/by/2.0"},
        {"license": "Fair use", "license_url": ""},
        {"license": ""},
        {"author": ""},
    ],
)
def test_any_other_photo_is_left_out(changes: dict[str, str]) -> None:
    assert read_photo_credits(replace(PHOTO, **changes)) is None
