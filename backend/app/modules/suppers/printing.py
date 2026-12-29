"""Print the menu, and one bill for each table. The bill is for fun, and says so."""

from datetime import datetime
from io import BytesIO
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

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
from app.modules.suppers.schemas import Booking, Coin, Menu

WORDS: dict[Language, dict[str, str]] = {
    "en": {
        "menu": "Menu",
        "host": "In the kitchen: {host}",
        "bill": "The bill",
        "table": "Table of {name}",
        "guests": "Guests: {n}",
        "total": "Total",
        "washing": "Washing up",
        "offered": "offered",
        "fun": "This bill is a game. It asks for no money.",
        "empty": "The kitchen is thinking.",
        "free": "on the house",
    },
    "fr": {
        "menu": "Menu",
        "host": "En cuisine : {host}",
        "bill": "L\u2019addition",
        "table": "Table de {name}",
        "guests": "Convives : {n}",
        "total": "Total",
        "washing": "Vaisselle",
        "offered": "offerte",
        "fun": "Cette addition est un jeu. Elle ne demande pas d\u2019argent.",
        "empty": "La cuisine réfléchit.",
        "free": "offert par la maison",
    },
}

# One, then several.
COINS: dict[Language, dict[Coin, tuple[str, str]]] = {
    "en": {
        "smiles": ("smile", "smiles"),
        "songs": ("song", "songs"),
        "hugs": ("hug", "hugs"),
        "stories": ("story", "stories"),
    },
    "fr": {
        "smiles": ("sourire", "sourires"),
        "songs": ("chanson", "chansons"),
        "hugs": ("câlin", "câlins"),
        "stories": ("histoire", "histoires"),
    },
}

WIDTH, HEIGHT = A5
MARGIN = 44.0


def _begin(language: Language, title: str) -> tuple[Canvas, BytesIO]:
    load_fonts()
    output = BytesIO()
    canvas = Canvas(output, pagesize=A5, pageCompression=1, lang=language)
    canvas.setTitle(title)
    canvas.setAuthor("Culinary Atlas")
    return canvas, output


def _write_day(menu: Menu, language: Language, timezone: str) -> str:
    try:
        zone = ZoneInfo(timezone)
    except (ZoneInfoNotFoundError, ValueError):
        zone = ZoneInfo("UTC")
    hour: datetime = menu.opens_at.astimezone(zone)
    return hour.strftime("%d/%m/%Y, %H:%M" if language == "fr" else "%Y-%m-%d, %H:%M")


def _write_price(price: int, coin: Coin, language: Language) -> str:
    if price == 0:
        return WORDS[language]["free"]
    one, several = COINS[language][coin]
    return f"{price} {one if price == 1 else several}"


def _centered(canvas: Canvas, y: float, text: str, size: float, font: str = BODY) -> float:
    """Write a text in the middle, on as many lines as it needs."""
    canvas.setFont(font, size)
    for line in fit_text(text, size, WIDTH - 2 * MARGIN, font):
        canvas.drawCentredString(WIDTH / 2, y, line)
        y -= size * 1.25
    return y


def draw_menu(menu: Menu, language: Language, timezone: str) -> bytes:
    """Return the menu, on one page."""
    words = WORDS[language]
    canvas, output = _begin(language, menu.name)
    canvas.setFillColor(PAPER)
    canvas.rect(0, 0, WIDTH, HEIGHT, stroke=0, fill=1)
    canvas.setFillColor(WARM)
    canvas.rect(0, HEIGHT - 150, WIDTH, 150, stroke=0, fill=1)
    canvas.setFillColor(INK)
    y = _centered(canvas, HEIGHT - 62, menu.name, 30, DISPLAY)
    y = _centered(canvas, y, _write_day(menu, language, timezone), 11)
    if menu.host:
        _centered(canvas, y, words["host"].format(host=menu.host), 11)
    if not menu.dishes:
        _centered(canvas, HEIGHT - 210, words["empty"], 13)
    y, room = HEIGHT - 188.0, (HEIGHT - 188 - 40) / max(1, len(menu.dishes))
    for dish in menu.dishes:
        canvas.setFillColor(INK)
        title = fit_text(dish.recipe.title, 15, WIDTH - 2 * MARGIN, DISPLAY)[:2]
        down = _lines(canvas, y, title, 15, DISPLAY)
        canvas.setFillColor(ACCENT)
        canvas.setFont(BODY, 9.5)
        canvas.drawCentredString(WIDTH / 2, down + 2, _write_price(dish.price, menu.coin, language))
        y -= min(room, 62)
    canvas.save()
    return output.getvalue()


def _lines(canvas: Canvas, y: float, lines: list[str], size: float, font: str) -> float:
    canvas.setFont(font, size)
    for line in lines:
        canvas.drawCentredString(WIDTH / 2, y, line)
        y -= size * 1.15
    return y


def draw_bills(menu: Menu, bookings: list[Booking], language: Language) -> bytes:
    """Return one page for each table."""
    words = WORDS[language]
    canvas, output = _begin(language, words["bill"])
    for booking in bookings:
        _draw_bill(canvas, menu, booking, language)
        canvas.showPage()
    canvas.save()
    return output.getvalue()


def _draw_bill(canvas: Canvas, menu: Menu, booking: Booking, language: Language) -> None:
    words = WORDS[language]
    canvas.setFillColor(PAPER)
    canvas.rect(0, 0, WIDTH, HEIGHT, stroke=0, fill=1)
    canvas.setFillColor(INK)
    y = _centered(canvas, HEIGHT - 66, menu.name, 24, DISPLAY)
    y = _centered(canvas, y - 4, words["table"].format(name=booking.name), 12)
    y = _centered(canvas, y, words["guests"].format(n=booking.guests), 10)
    y -= 20
    for dish in menu.dishes:
        name = f"{booking.guests} x {dish.recipe.title}"
        y = _draw_line(canvas, y, name, str(dish.price * booking.guests))
    y = _draw_line(canvas, y, words["washing"], words["offered"])
    canvas.setStrokeColor(LINE)
    canvas.line(MARGIN, y + 6, WIDTH - MARGIN, y + 6)
    canvas.setFillColor(ACCENT)
    canvas.setFont(DISPLAY, 18)
    canvas.drawString(MARGIN, y - 20, words["total"])
    total = booking.guests * sum(dish.price for dish in menu.dishes)
    canvas.drawRightString(WIDTH - MARGIN, y - 20, _write_price(total, menu.coin, language))
    canvas.setFillColor(MUTED)
    _centered(canvas, 44, words["fun"], 9)


def _draw_line(canvas: Canvas, y: float, name: str, amount: str) -> float:
    canvas.setFillColor(INK)
    canvas.setFont(BODY, 11)
    canvas.drawRightString(WIDTH - MARGIN, y, amount)
    for line in fit_text(name, 11, WIDTH - 2 * MARGIN - 70)[:2]:
        canvas.drawString(MARGIN, y, line)
        y -= 14
    return y - 8
