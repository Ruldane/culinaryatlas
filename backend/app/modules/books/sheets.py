"""The paper of the family book: A5 pages that turn by themselves."""

from io import BytesIO

from PIL import Image
from reportlab.lib.colors import Color
from reportlab.lib.pagesizes import A5
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas

from app.infrastructure.paper import (
    BODY,
    DISPLAY,
    INK,
    MUTED,
    PAPER,
    Language,
    fit_text,
    load_fonts,
)

WIDTH, HEIGHT = A5
MARGIN = 40.0
INNER = WIDTH - 2 * MARGIN
BOTTOM = MARGIN + 16


def open_photo(content: bytes) -> ImageReader:
    """Return a photo as a JPEG, which stays small in the file."""
    output = BytesIO()
    with Image.open(BytesIO(content)) as image:
        image.convert("RGB").save(output, "JPEG", quality=82)
    return ImageReader(output)


class Sheets:
    """A pen that goes down the page, and to the next one when there is no room."""

    def __init__(self, language: Language, title: str) -> None:
        load_fonts()
        self.output = BytesIO()
        self.canvas = Canvas(self.output, pagesize=A5, pageCompression=1, lang=language)
        self.canvas.setTitle(title)
        self.page = 0
        self.y = 0.0
        # Written at the top of the pages that follow the first one of a recipe.
        self.running = ""

    def turn(self, color: Color = PAPER, numbered: bool = True) -> None:
        """Take a new page."""
        if self.page:
            self.canvas.showPage()
        self.page += 1
        self.canvas.setFillColor(color)
        self.canvas.rect(0, 0, WIDTH, HEIGHT, stroke=0, fill=1)
        self.y = HEIGHT - MARGIN
        if numbered:
            self.canvas.setFillColor(MUTED)
            self.canvas.setFont(BODY, 9)
            self.canvas.drawCentredString(WIDTH / 2, MARGIN - 12, str(self.page))

    def need(self, height: float) -> None:
        """Turn the page when this height does not fit."""
        if self.y - height >= BOTTOM:
            return
        self.turn()
        if self.running:
            self.write(self.running, 9, color=MUTED)
            self.y -= 8

    def write(
        self,
        text: str,
        size: float,
        *,
        font: str = BODY,
        color: Color = INK,
        indent: float = 0,
        mark: str = "",
    ) -> None:
        """Write a text on as many lines and pages as it needs, with a mark before the first."""
        # A title is large enough to have its lines close to each other.
        step = size * (1.2 if font == DISPLAY else 1.4)
        for place, line in enumerate(fit_text(text, size, INNER - indent, font)):
            self.need(step)
            self.y -= step
            self.canvas.setFillColor(color)
            if mark and place == 0:
                self.canvas.setFont(DISPLAY, size)
                self.canvas.drawString(MARGIN, self.y, mark)
            self.canvas.setFont(font, size)
            self.canvas.drawString(MARGIN + indent, self.y, line)

    def show(self, photo: ImageReader, height: float) -> None:
        """Show a photo over the whole width. What is too tall is cut at both ends."""
        self.need(height)
        self.y -= height
        self.fill(photo, MARGIN, self.y, INNER, height)

    def fill(
        self,
        photo: ImageReader,
        x: float,
        y: float,
        width: float,
        height: float,
        *,
        round_: bool = False,
    ) -> None:
        """Fill a frame with a photo, and cut what goes over."""
        wide, tall = photo.getSize()
        scale = max(width / wide, height / tall)
        self.canvas.saveState()
        frame = self.canvas.beginPath()
        if round_:
            frame.circle(x + width / 2, y + height / 2, width / 2)
        else:
            frame.roundRect(x, y, width, height, 6)
        self.canvas.clipPath(frame, stroke=0, fill=0)
        self.canvas.drawImage(
            photo,
            x + (width - wide * scale) / 2,
            y + (height - tall * scale) / 2,
            wide * scale,
            tall * scale,
        )
        self.canvas.restoreState()

    def close(self) -> bytes:
        """Return the file."""
        self.canvas.save()
        return self.output.getvalue()
