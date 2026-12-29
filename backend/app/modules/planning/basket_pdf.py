"""Draw the shopping list as a page to print or to keep on a phone."""

from collections.abc import Callable
from datetime import date
from functools import cache
from io import BytesIO
from itertools import groupby
from pathlib import Path
from typing import Literal

from reportlab.lib.colors import Color, HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

from app.modules.planning.basket import BasketAnswer, BasketLine, write_amount

Language = Literal["en", "fr"]
WORDS: dict[Language, dict[str, str]] = {
    "en": {
        "title": "Shopping list", "for": "for {n}", "home": "Check at home first",
        "page": "Page {n}", "empty": "Nothing to buy: everything is at home.",
        "produce": "Fruit and vegetables", "bakery": "Bakery", "meat": "Meat", "fish": "Fish",
        "dairy": "Milk and eggs", "pantry": "Dry goods", "spices": "Spices", "drinks": "Drinks",
        "other": "Everything else",
        "warning": "Read the labels when someone at the table has an allergy.",
    },
    "fr": {
        "title": "Liste de courses", "for": "pour {n}", "home": "À vérifier à la maison",
        "page": "Page {n}", "empty": "Rien à acheter : tout est à la maison.",
        "produce": "Fruits et légumes", "bakery": "Boulangerie", "meat": "Viande",
        "fish": "Poisson", "dairy": "Crèmerie et œufs", "pantry": "Épicerie", "spices": "Épices",
        "drinks": "Boissons", "other": "Le reste",
        "warning": "Lisez les étiquettes si quelqu'un à table a une allergie.",
    },
}  # fmt: skip

DISPLAY, BODY = "Caprasimo", "HankenGrotesk"
PAPER, INK, ACCENT = HexColor("#faf6ee"), HexColor("#20362b"), HexColor("#b84b2a")
WARM, MUTED, LINE = HexColor("#e2a933"), HexColor("#58655b"), HexColor("#d8cfbf")
WIDTH, HEIGHT = A4
MARGIN, GAP = 48.0, 26.0
COLUMN = (WIDTH - 2 * MARGIN - GAP) / 2
BOTTOM = 62.0


@cache
def _load_fonts() -> None:
    folder = Path(__file__).with_name("fonts")
    for name in (DISPLAY, BODY):
        pdfmetrics.registerFont(TTFont(name, str(folder / f"{name}-Regular.ttf")))


def _fit(text: str, size: float, width: float) -> list[str]:
    """Cut a text into lines that fit. A word longer than the line is cut too."""
    lines: list[str] = []
    line = ""
    for word in text.split():
        while pdfmetrics.stringWidth(word, BODY, size) > width:
            cut = len(word) - 1
            while pdfmetrics.stringWidth(word[:cut], BODY, size) > width:
                cut -= 1
            lines, line, word = [*lines, *([line] if line else []), word[:cut]], "", word[cut:]
        longer = f"{line} {word}".strip()
        if pdfmetrics.stringWidth(longer, BODY, size) > width:
            lines.append(line)
            longer = word
        line = longer
    return [*lines, line] if line else lines


class _Sheet:
    """A page in two columns that goes on by itself."""

    def __init__(self, canvas: Canvas, words: dict[str, str]) -> None:
        self.canvas, self.words = canvas, words
        self.page, self.column, self.top, self.y = 1, 0, HEIGHT - MARGIN, HEIGHT - MARGIN
        self._paint()

    @property
    def x(self) -> float:
        return MARGIN + self.column * (COLUMN + GAP)

    def _paint(self) -> None:
        self.canvas.setFillColor(PAPER)
        self.canvas.rect(0, 0, WIDTH, HEIGHT, stroke=0, fill=1)
        self.canvas.setFillColor(WARM)
        self.canvas.rect(0, HEIGHT - 10, WIDTH, 10, stroke=0, fill=1)
        self.text(MARGIN, 30, self.words["warning"], 8.5, MUTED)
        number = self.words["page"].format(n=self.page)
        self.canvas.drawRightString(WIDTH - MARGIN, 30, number)

    def text(
        self, x: float, y: float, text: str, size: float, color: Color, font: str = BODY
    ) -> None:
        self.canvas.setFillColor(color)
        self.canvas.setFont(font, size)
        self.canvas.drawString(x, y, text)

    def need(self, height: float) -> None:
        """Go to the next column, or to the next page, when there is no room."""
        if self.y - height >= BOTTOM:
            return
        if self.column == 0:
            self.column = 1
        else:
            self.canvas.showPage()
            self.page, self.column, self.top = self.page + 1, 0, HEIGHT - MARGIN
            self._paint()
        self.y = self.top


def draw_basket(basket: BasketAnswer, language: Language, today: date) -> bytes:
    """Return the file."""
    _load_fonts()
    words, output = WORDS[language], BytesIO()
    canvas = Canvas(output, pagesize=A4, pageCompression=1, lang=language)
    canvas.setTitle(words["title"])
    canvas.setAuthor("Culinary Atlas")
    sheet = _Sheet(canvas, words)
    _draw_head(sheet, basket, today)
    to_buy = [line for line in basket.lines if not line.at_home]
    if not to_buy:
        sheet.text(MARGIN, sheet.y - 14, words["empty"], 12, INK)
        sheet.y -= 34
    for aisle, lines in groupby(to_buy, key=lambda line: line.aisle):
        _draw_part(sheet, words[aisle], list(lines), ACCENT)
    at_home = [line for line in basket.lines if line.at_home]
    if at_home:
        _draw_part(sheet, words["home"], at_home, MUTED)
    canvas.save()
    return output.getvalue()


def _draw_head(sheet: _Sheet, basket: BasketAnswer, today: date) -> None:
    sheet.text(MARGIN, HEIGHT - 84, sheet.words["title"], 34, INK, DISPLAY)
    sheet.canvas.setFont(BODY, 11)
    sheet.canvas.setFillColor(MUTED)
    sheet.canvas.drawRightString(WIDTH - MARGIN, HEIGHT - 80, today.isoformat())
    y = HEIGHT - 110
    for dish in basket.dishes:
        people = sheet.words["for"].format(n=dish.servings) if dish.servings else ""
        for text in _fit(f"{dish.title} {people}".strip(), 11.5, WIDTH - 2 * MARGIN - 16):
            sheet.text(MARGIN + 16, y, text, 11.5, INK)
            y -= 16
        sheet.canvas.setFillColor(ACCENT)
        sheet.canvas.circle(MARGIN + 4, y + 20, 3, stroke=0, fill=1)
        if y < HEIGHT / 2:
            sheet.canvas.showPage()
            sheet.page += 1
            sheet._paint()
            y = HEIGHT - MARGIN
    sheet.canvas.setStrokeColor(LINE)
    sheet.canvas.line(MARGIN, y, WIDTH - MARGIN, y)
    sheet.top = sheet.y = y - 10


def _draw_part(sheet: _Sheet, title: str, lines: list[BasketLine], color: Color) -> None:
    # A title never stays alone at the foot of a column.
    sheet.need(58)
    sheet.text(sheet.x, sheet.y - 16, title, 13.5, color)
    sheet.y -= 26
    for line in lines:
        _draw_line(sheet, line)
    sheet.y -= 12


def _draw_line(sheet: _Sheet, line: BasketLine) -> None:
    amount = write_amount(line.quantity, line.unit)
    names = _fit(line.name, 11, COLUMN - 86)
    sources = _fit(" · ".join(line.sources), 8, COLUMN - 86)[:2]
    height = 14 * len(names) + 10 * len(sources) + 8
    sheet.need(height)
    canvas, x, y = sheet.canvas, sheet.x, sheet.y
    canvas.setStrokeColor(INK)
    canvas.setLineWidth(1)
    canvas.roundRect(x, y - 13, 10, 10, 2, stroke=1, fill=0)
    write: Callable[[float, str, float, Color], None] = lambda down, text, size, color: (  # noqa: E731
        sheet.text(x + 86, y - down, text, size, color)
    )
    sheet.text(x + 18, y - 12, amount, 11, ACCENT)
    down = 12.0
    for name in names:
        write(down, name, 11, INK)
        down += 14
    down -= 3
    for source in sources:
        write(down, source, 8, MUTED)
        down += 10
    sheet.y -= height
