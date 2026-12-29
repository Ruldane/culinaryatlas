"""Print the notebook of a journey: a cover, two dinners a page, and what is left."""

from datetime import date
from io import BytesIO

from reportlab.lib.pagesizes import A5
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
from app.modules.journal.models import CookedMeal
from app.modules.journeys.schemas import JourneyState, Stop

WORDS: dict[Language, dict[str, str]] = {
    "en": {
        "title": "Around the world in {n} dinners", "from": "Departure: {date}",
        "home": "Home again: {date}", "cooked": "{cooked} of {n} dinners cooked",
        "dinner": "Dinner {place}", "left": "Still on the road", "empty": "No dinner yet.",
        "next_time": "Next time: {text}",
    },
    "fr": {
        "title": "Le tour du monde en {n} dîners", "from": "Départ : {date}",
        "home": "Retour : {date}", "cooked": "{cooked} dîners cuisinés sur {n}",
        "dinner": "Dîner {place}", "left": "Encore sur la route", "empty": "Pas encore de dîner.",
        "next_time": "La prochaine fois : {text}",
    },
}  # fmt: skip

WIDTH, HEIGHT = A5
MARGIN = 38.0
HALF = (HEIGHT - 2 * MARGIN) / 2


class _Book:
    def __init__(self, language: Language, names: dict[str, str]) -> None:
        load_fonts()
        self.output = BytesIO()
        self.canvas = Canvas(self.output, pagesize=A5, pageCompression=1, lang=language)
        self.words, self.names, self.language = WORDS[language], names, language
        self.pages = 0

    def new_page(self) -> None:
        if self.pages:
            self.canvas.showPage()
        self.pages += 1
        self.canvas.setFillColor(PAPER)
        self.canvas.rect(0, 0, WIDTH, HEIGHT, stroke=0, fill=1)

    def name(self, stop: Stop) -> str:
        return self.names.get(stop.code, stop.name)

    def day(self, day: date) -> str:
        return day.strftime("%d/%m/%Y") if self.language == "fr" else day.isoformat()

    def lines(self, text: str, x: float, y: float, size: float, width: float, most: int) -> float:
        """Write a text on some lines, and return where the next one goes."""
        self.canvas.setFont(BODY, size)
        found = fit_text(text, size, width)
        for line in found[:most]:
            self.canvas.drawString(x, y, line)
            y -= size * 1.4
        return y


def draw_notebook(
    state: JourneyState, meals: dict[str, CookedMeal], language: Language, names: dict[str, str]
) -> bytes:
    """Return the file."""
    book = _Book(language, names)
    title = book.words["title"].format(n=len(state.stops))
    book.canvas.setTitle(title)
    book.canvas.setAuthor("Culinary Atlas")
    _draw_cover(book, state, title)
    cooked = sorted(
        (stop for stop in state.stops if stop.code in meals),
        key=lambda stop: (meals[stop.code].cooked_on, stop.place),
    )
    for position, stop in enumerate(cooked):
        if position % 2 == 0:
            book.new_page()
        _draw_dinner(book, stop, meals[stop.code], HEIGHT - MARGIN - (position % 2) * HALF)
    left = [stop for stop in state.stops if stop.code not in meals]
    if left:
        _draw_left(book, left)
    book.canvas.save()
    return book.output.getvalue()


def _draw_cover(book: _Book, state: JourneyState, title: str) -> None:
    book.new_page()
    canvas, words = book.canvas, book.words
    canvas.setFillColor(WARM)
    canvas.rect(0, 0, WIDTH, HEIGHT, stroke=0, fill=1)
    # The world is a plate.
    canvas.setFillColor(PAPER)
    canvas.setStrokeColor(INK)
    canvas.circle(WIDTH / 2, HEIGHT * 0.36, 118, stroke=1, fill=1)
    canvas.circle(WIDTH / 2, HEIGHT * 0.36, 88, stroke=1, fill=0)
    canvas.setFillColor(ACCENT)
    canvas.setFont(DISPLAY, 54)
    canvas.drawCentredString(WIDTH / 2, HEIGHT * 0.36 - 18, f"{state.cooked}")
    canvas.setFillColor(INK)
    y = HEIGHT - 84
    for line in fit_text(title, 30, WIDTH - 2 * MARGIN, DISPLAY):
        canvas.setFont(DISPLAY, 30)
        canvas.drawString(MARGIN, y, line)
        y -= 35
    y -= 4
    dates = [words["from"].format(date=book.day(state.started_on))]
    if state.finished_on:
        dates.append(words["home"].format(date=book.day(state.finished_on)))
    dates.append(words["cooked"].format(cooked=state.cooked, n=len(state.stops)))
    for line in dates:
        y = book.lines(line, MARGIN, y, 11, WIDTH - 2 * MARGIN, 1)


def _draw_dinner(book: _Book, stop: Stop, meal: CookedMeal, top: float) -> None:
    canvas, width = book.canvas, WIDTH - 2 * MARGIN
    canvas.setFillColor(MUTED)
    canvas.setFont(BODY, 10)
    canvas.drawString(MARGIN, top - 14, book.words["dinner"].format(place=stop.place))
    canvas.setFillColor(INK)
    y = top - 42
    for line in fit_text(meal.title, 20, width - 100, DISPLAY)[:2]:
        canvas.setFont(DISPLAY, 20)
        canvas.drawString(MARGIN, y, line)
        y -= 24
    if meal.rating:
        for place in range(5):
            canvas.setFillColor(ACCENT if place < meal.rating else LINE)
            canvas.circle(MARGIN + 5 + place * 15, y - 1, 5, stroke=0, fill=1)
        y -= 22
    canvas.setFillColor(INK)
    y = book.lines(meal.note, MARGIN, y, 10.5, width - 96, 7)
    if meal.next_time:
        canvas.setFillColor(MUTED)
        text = book.words["next_time"].format(text=meal.next_time)
        book.lines(text, MARGIN, y - 2, 9.5, width - 96, 3)
    _draw_stamp(book, stop, meal.cooked_on, top)
    canvas.setStrokeColor(LINE)
    canvas.line(MARGIN, top - HALF + 10, WIDTH - MARGIN, top - HALF + 10)


def _draw_stamp(book: _Book, stop: Stop, day: date, top: float) -> None:
    """A mark of the border, never quite straight."""
    canvas = book.canvas
    canvas.saveState()
    canvas.translate(WIDTH - MARGIN - 42, top - 66)
    canvas.rotate((stop.place * 37) % 24 - 12)
    canvas.setStrokeColor(ACCENT)
    canvas.setLineWidth(1.6)
    canvas.circle(0, 0, 42, stroke=1, fill=0)
    canvas.setLineWidth(0.6)
    canvas.circle(0, 0, 37, stroke=1, fill=0)
    canvas.setFillColor(ACCENT)
    lines = fit_text(book.name(stop), 10, 62)[:3]
    canvas.setFont(BODY, 10)
    for position, line in enumerate(lines):
        canvas.drawCentredString(0, 6 + 6 * (len(lines) - 1) - position * 12, line)
    canvas.setFont(BODY, 7.5)
    canvas.drawCentredString(0, -8 - 6 * (len(lines) - 1), book.day(day))
    canvas.restoreState()


def _draw_left(book: _Book, left: list[Stop]) -> None:
    canvas, y, column = book.canvas, 0.0, 2
    for stop in left:
        if y < MARGIN + 14:
            column += 1
            if column > 1:
                column = 0
                book.new_page()
                canvas.setFillColor(INK)
                canvas.setFont(DISPLAY, 20)
                canvas.drawString(MARGIN, HEIGHT - MARGIN - 18, book.words["left"])
            y = HEIGHT - MARGIN - 48
        x = MARGIN + column * (WIDTH - 2 * MARGIN) / 2
        canvas.setStrokeColor(INK)
        canvas.setLineWidth(0.8)
        canvas.roundRect(x, y - 1, 8, 8, 1.5, stroke=1, fill=0)
        canvas.setFillColor(INK)
        name = fit_text(f"{stop.place}. {book.name(stop)}", 10, WIDTH / 2 - MARGIN - 20)[0]
        canvas.setFont(BODY, 10)
        canvas.drawString(x + 15, y, name)
        y -= 16
