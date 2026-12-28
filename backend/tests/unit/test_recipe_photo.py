"""The rights of a photo are part of the recipe."""

import pytest
from pydantic import ValidationError

from app.modules.catalog.content import Photo

OWN = {"media_id": "01890000-0000-7000-8000-000000000000", "alt_text": "A pot", "rights": "own"}
LICENSED = OWN | {
    "rights": "licensed",
    "attribution": "Someone",
    "license": "CC BY 4.0",
    "license_url": "https://creativecommons.org/licenses/by/4.0/",
}


def test_accepts_an_own_photo_and_a_licensed_one() -> None:
    assert Photo.model_validate(OWN).license is None
    assert Photo.model_validate(LICENSED).attribution == "Someone"


@pytest.mark.parametrize("missing", ["attribution", "license", "license_url"])
def test_refuses_the_photo_of_someone_else_without_its_credits(missing: str) -> None:
    with pytest.raises(ValidationError, match="licensed photo"):
        Photo.model_validate({k: v for k, v in LICENSED.items() if k != missing})


def test_refuses_a_photo_without_a_description() -> None:
    with pytest.raises(ValidationError, match="alt_text"):
        Photo.model_validate(OWN | {"alt_text": " "})
