"""Check that a license lets us show a text or a photo to everyone."""

import re

from app.modules.imports.source import PhotoFile
from app.modules.imports.wikitext import PageRefusedError, to_text

TEXT_LICENSE = "CC BY-SA 4.0"
TEXT_LICENSE_URL = "https://creativecommons.org/licenses/by-sa/4.0/"

_CREATIVE_COMMONS = re.compile(
    r"https?://creativecommons\.org/(?:licenses/by(?:-sa)?/\d\.\d|publicdomain/(?:zero|mark)/1\.0)"
    r"(?:/[a-z-]+)*(?:/deed\.[a-z-]+)?/?"
)
_LONGEST_CREDIT = 200


def check_text_license(url: str) -> None:
    """Refuse the page if the site has changed its license since we approved it."""
    if url.rstrip("/").removesuffix("/deed.en") != TEXT_LICENSE_URL.rstrip("/"):
        raise PageRefusedError("license")


def read_photo_credits(photo: PhotoFile) -> dict[str, str] | None:
    """Return the credits to show, or nothing when the photo may not be used."""
    author = to_text(photo.author)
    license_url = photo.license_url
    if photo.license == "Public domain" and not license_url:
        # No license to link to: the page of the photo says why it is free.
        license_url = photo.page_url
    elif not _CREATIVE_COMMONS.fullmatch(license_url) or not photo.license:
        return None
    if not author or len(author) > _LONGEST_CREDIT:
        return None
    return {
        "attribution": author,
        "license": photo.license,
        "license_url": license_url.replace("http://", "https://", 1),
        "source_url": photo.page_url,
    }
