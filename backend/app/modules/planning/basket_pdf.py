"""Draw the shopping list as a page to print or to keep on a phone."""

from collections.abc import Callable
from datetime import date
from io import BytesIO
from itertools import groupby

from reportlab.lib.colors import Color
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen.canvas import Canvas

from app.infrastructure.paper import (
    ACCENT,
    BODY,
    DISPLAY,
    INK,
    LINE,
    MUTED,
    PAPER,
    WARM,
    Language,
    fit_text,
    load_fonts,
)
from app.modules.planning.basket import BasketAnswer, BasketLine, write_amount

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

WIDTH, HEIGHT = A4
MARGIN, GAP = 48.0, 26.0
COLUMN = (WIDTH - 2 * MARGIN - GAP) / 2
BOTTOM = 62.0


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


def draw_basket(
    basket: BasketAnswer, language: Language, today: date, note: str | None = None
) -> bytes:
    """Return the file. The note goes under the dishes, for example what it all costs."""
    load_fonts()
    words, output = WORDS[language], BytesIO()
    canvas = Canvas(output, pagesize=A4, pageCompression=1, lang=language)
    canvas.setTitle(words["title"])
    canvas.setAuthor("Culinary Atlas")
    sheet = _Sheet(canvas, words)
    _draw_head(sheet, basket, today, note)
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


def _draw_head(sheet: _Sheet, basket: BasketAnswer, today: date, note: str | None) -> None:
    sheet.text(MARGIN, HEIGHT - 84, sheet.words["title"], 34, INK, DISPLAY)
    sheet.canvas.setFont(BODY, 11)
    sheet.canvas.setFillColor(MUTED)
    sheet.canvas.drawRightString(WIDTH - MARGIN, HEIGHT - 80, today.isoformat())
    y = HEIGHT - 110
    for dish in basket.dishes:
        people = sheet.words["for"].format(n=dish.servings) if dish.servings else ""
        for text in fit_text(f"{dish.title} {people}".strip(), 11.5, WIDTH - 2 * MARGIN - 16):
            sheet.text(MARGIN + 16, y, text, 11.5, INK)
            y -= 16
        sheet.canvas.setFillColor(ACCENT)
        sheet.canvas.circle(MARGIN + 4, y + 20, 3, stroke=0, fill=1)
        if y < HEIGHT / 2:
            sheet.canvas.showPage()
            sheet.page += 1
            sheet._paint()
            y = HEIGHT - MARGIN
    for text in fit_text(note, 11, WIDTH - 2 * MARGIN) if note else []:
        sheet.text(MARGIN, y - 4, text, 11, ACCENT)
        y -= 16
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
    names = fit_text(line.name, 11, COLUMN - 86)
    sources = fit_text(" · ".join(line.sources), 8, COLUMN - 86)[:2]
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
