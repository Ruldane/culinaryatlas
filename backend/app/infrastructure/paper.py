"""What every printed page shares: the fonts, the colors, and lines that fit."""

from functools import cache
from pathlib import Path
from typing import Literal

from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

Language = Literal["en", "fr"]

DISPLAY, BODY = "Caprasimo", "HankenGrotesk"
PAPER, INK, ACCENT = HexColor("#faf6ee"), HexColor("#20362b"), HexColor("#b84b2a")
WARM, MUTED, LINE = HexColor("#e2a933"), HexColor("#58655b"), HexColor("#d8cfbf")


@cache
def load_fonts() -> None:
    """Register the fonts of the site, once."""
    folder = Path(__file__).with_name("fonts")
    for name in (DISPLAY, BODY):
        pdfmetrics.registerFont(TTFont(name, str(folder / f"{name}-Regular.ttf")))


def fit_text(text: str, size: float, width: float, font: str = BODY) -> list[str]:
    """Cut a text into lines that fit. A word longer than the line is cut too."""
    lines: list[str] = []
    line = ""
    for word in text.split():
        while pdfmetrics.stringWidth(word, font, size) > width:
            cut = len(word) - 1
            while pdfmetrics.stringWidth(word[:cut], font, size) > width:
                cut -= 1
            lines, line, word = [*lines, *([line] if line else []), word[:cut]], "", word[cut:]
        longer = f"{line} {word}".strip()
        if pdfmetrics.stringWidth(longer, font, size) > width:
            lines.append(line)
            longer = word
        line = longer
    return [*lines, line] if line else lines
