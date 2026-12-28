"""Small image files, drawn by the tests."""

from io import BytesIO

from PIL import Image

RED, BLUE = (200, 30, 30), (30, 30, 200)


def picture(
    kind: str = "JPEG",
    size: tuple[int, int] = (1200, 800),
    *,
    exif: Image.Exif | None = None,
    comment: bytes = b"",
) -> bytes:
    """Draw a file: red on the left half, blue on the right half."""
    image = Image.new("RGB", size, RED)
    image.paste(BLUE, (size[0] // 2, 0, *size))
    output = BytesIO()
    options = {"comment": comment} if comment else {}
    image.save(output, kind, exif=exif or Image.Exif(), **options)
    return output.getvalue()
