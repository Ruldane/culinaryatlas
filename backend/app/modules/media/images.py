"""Check and transform image files. Nothing here trusts the name or the type that was sent."""

import warnings
from io import BytesIO

from PIL import Image, ImageCms, ImageOps

FORMATS = ("JPEG", "PNG", "WEBP")
MAX_PIXELS = 40_000_000
MIN_SIDE = 200
# Widths of the copies. A small photo is never enlarged.
SIZES = {"small": 480, "medium": 960, "large": 1600}
QUALITY = 80


class ImageRefusedError(Exception):
    """The file is not a photo that the site accepts. The text is a stable code."""


def check_image(content: bytes) -> None:
    """Read the header only: refuse another type of file, and a size that hides a bomb."""
    _open(content).close()


def _open(content: bytes) -> Image.Image:
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", Image.DecompressionBombWarning)
            image = Image.open(BytesIO(content), formats=FORMATS)
    except Exception as error:
        raise ImageRefusedError("image_type") from error
    if image.width * image.height > MAX_PIXELS:
        raise ImageRefusedError("image_too_large")
    if min(image.size) < MIN_SIDE:
        raise ImageRefusedError("image_too_small")
    return image


def render_copies(content: bytes) -> tuple[dict[str, bytes], tuple[int, int]]:
    """Return the copies to serve and the size of the largest one.

    Only the pixels go through: place, camera, comments and hidden data stay behind.
    """
    with _open(content) as opened:
        try:
            image = _to_plain_colors(ImageOps.exif_transpose(opened))
        except Exception as error:
            raise ImageRefusedError("image_broken") from error
    copies = {}
    size = image.size
    for name, width in sorted(SIZES.items(), key=lambda item: -item[1]):
        copy = image.copy()
        copy.thumbnail((width, width * 2), Image.Resampling.LANCZOS)
        if name == "large":
            size = copy.size
        output = BytesIO()
        copy.save(output, "WEBP", quality=QUALITY, method=4)
        copies[name] = output.getvalue()
    return copies, size


def _to_plain_colors(image: Image.Image) -> Image.Image:
    """Convert to sRGB, because the color profile is removed with the other metadata."""
    profile = image.info.get("icc_profile")
    if image.mode in ("RGBA", "LA", "P"):
        layer = image.convert("RGBA")
        image = Image.new("RGB", layer.size, "white")
        image.paste(layer, mask=layer.getchannel("A"))
    elif profile and image.mode in ("RGB", "CMYK"):
        try:
            converted = ImageCms.profileToProfile(
                image,
                ImageCms.ImageCmsProfile(BytesIO(profile)),
                ImageCms.createProfile("sRGB"),
                outputMode="RGB",
            )
        except ImageCms.PyCMSError:
            converted = None
        image = converted or image
    plain = Image.new("RGB", image.size)
    plain.paste(image.convert("RGB"))
    return plain
