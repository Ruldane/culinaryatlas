"""F06: receive a photo, check it and prepare its copies."""

from collections.abc import Callable
from io import BytesIO
from typing import Any

import pytest
from PIL import Image

from tests.features.browser import Browser, error_code
from tests.features.mailbox import Mailbox
from tests.features.people import Join
from tests.features.pictures import picture


def upload(browser: Browser, content: bytes) -> Any:  # noqa: ANN401
    return browser.request("POST", "/media", content=content)


def open_copy(browser: Browser, media_id: str, size: str) -> Image.Image:
    response = browser.get(f"/media/{media_id}/{size}")
    assert response.status_code == 200, response.text
    assert response.headers["content-type"] == "image/webp"
    return Image.open(BytesIO(response.content))


@pytest.mark.parametrize("kind", ["JPEG", "PNG", "WEBP"])
def test_a_photo_is_prepared_in_three_sizes(join: Join, mailbox: Mailbox, kind: str) -> None:
    ada = join()

    response = upload(ada, picture(kind, (2400, 1600)))
    media_id = response.json()["id"]

    assert (response.status_code, response.json()["status"]) == (202, "processing")
    assert ada.get(f"/media/{media_id}/small").status_code == 404
    mailbox.deliver()
    assert ada.get(f"/media/{media_id}").json() == {"id": media_id, "status": "ready"}
    sizes = [open_copy(ada, media_id, size).size for size in ("small", "medium", "large")]
    assert sizes == [(480, 320), (960, 640), (1600, 1067)]


def test_a_small_photo_is_never_enlarged(join: Join, mailbox: Mailbox) -> None:
    ada = join()
    media_id = upload(ada, picture(size=(600, 400))).json()["id"]
    mailbox.deliver()

    assert open_copy(ada, media_id, "large").size == (600, 400)


def test_the_place_and_the_comments_of_a_photo_are_removed(join: Join, mailbox: Mailbox) -> None:
    ada = join()
    exif = Image.Exif()
    exif[0x0112] = 6  # The camera was held sideways.
    exif[0x010F] = "Secret camera"
    exif.get_ifd(0x8825)[1] = "N"
    media_id = upload(ada, picture(exif=exif, comment=b"home address")).json()["id"]
    mailbox.deliver()

    content = ada.get(f"/media/{media_id}/large").content
    copy = Image.open(BytesIO(content))

    assert not copy.getexif()
    assert b"Secret" not in content
    assert b"home" not in content
    # Turned upright: what was on the left is now at the top.
    assert copy.size == (800, 1200)
    red, _, blue = copy.convert("RGB").getpixel((400, 100))  # type: ignore[misc]
    assert red > blue


@pytest.mark.parametrize(
    ("content", "code"),
    [
        (b"", "image_type"),
        (b"<svg xmlns='http://www.w3.org/2000/svg'><script/></svg>", "image_type"),
        (picture("GIF"), "image_type"),
        (picture()[:20], "image_type"),
        (picture(size=(199, 800)), "image_too_small"),
        (picture("PNG", (8001, 5000)), "image_too_large"),
    ],
)
def test_another_file_is_refused(join: Join, content: bytes, code: str) -> None:
    response = upload(join(), content)

    assert (response.status_code, error_code(response)) == (422, code)


def test_a_file_that_is_too_long_is_refused(join: Join) -> None:
    response = upload(join(), picture() + b"\0" * (10 * 1024 * 1024))

    assert (response.status_code, error_code(response)) == (413, "file_too_large")


def test_a_photo_that_stops_in_the_middle_is_refused_by_the_worker(
    join: Join, mailbox: Mailbox
) -> None:
    ada = join()
    media_id = upload(ada, picture("PNG")[:-600]).json()["id"]
    mailbox.deliver()

    assert ada.get(f"/media/{media_id}").json()["status"] == "refused"
    assert ada.get(f"/media/{media_id}/small").status_code == 404


def test_a_visitor_cannot_upload(browser: Browser, scalar: Callable[..., Any]) -> None:
    assert upload(browser, picture()).status_code == 401
    assert scalar("SELECT count(*) FROM media_assets") == 0


def test_uploads_are_limited(join: Join) -> None:
    ada = join()

    codes = [upload(ada, b"").status_code for _ in range(41)]

    assert codes == [422] * 40 + [429]
