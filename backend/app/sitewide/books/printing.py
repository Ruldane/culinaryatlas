"""Print the family book: a cover, the contents, the recipes, and who to thank."""

from reportlab.lib.utils import ImageReader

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
)
from app.sitewide.books.contents import Page
from app.sitewide.books.sheets import INNER, MARGIN, WIDTH, Sheets, open_photo
from app.sitewide.books.words import WORDS, write_credits, write_facts, write_line

PHOTO_HEIGHT = 168.0
PLATE = 122.0


def draw_book(title: str, dedication: str, pages: list[Page], language: Language) -> bytes:
    """Return the file. The first drawing only finds the page of each recipe."""
    photos = [open_photo(page.photo) if page.photo else None for page in pages]
    book = _Book(title, dedication, language, pages, photos)
    _, numbers = book.draw([0] * len(pages))
    content, _ = book.draw(numbers)
    return content


class _Book:
    def __init__(
        self,
        title: str,
        dedication: str,
        language: Language,
        pages: list[Page],
        photos: list[ImageReader | None],
    ) -> None:
        self.words, self.language = WORDS[language], language
        self.title = title or self.words["title"]
        self.dedication = dedication
        self.pages, self.photos = pages, photos

    def draw(self, numbers: list[int]) -> tuple[bytes, list[int]]:
        """Draw the whole book. Return it with the page of each recipe."""
        sheets = Sheets(self.language, self.title)
        self._draw_cover(sheets)
        self._draw_contents(sheets, numbers)
        found = []
        for page, photo in zip(self.pages, self.photos, strict=True):
            sheets.running = ""
            sheets.turn()
            found.append(sheets.page)
            self._draw_recipe(sheets, page, photo)
        sheets.running = ""
        self._draw_credits(sheets)
        return sheets.close(), found

    def _draw_cover(self, sheets: Sheets) -> None:
        sheets.turn(WARM, numbered=False)
        canvas = sheets.canvas
        sheets.y -= 14
        for line in fit_text(self.title, 32, INNER, DISPLAY)[:4]:
            sheets.y -= 37
            canvas.setFillColor(INK)
            canvas.setFont(DISPLAY, 32)
            canvas.drawString(MARGIN, sheets.y, line)
        # The first photo is served on a plate.
        x, y = WIDTH / 2, MARGIN + PLATE + 26
        canvas.setFillColor(PAPER)
        canvas.setStrokeColor(INK)
        canvas.circle(x, y, PLATE, stroke=1, fill=1)
        photo = next((one for one in self.photos if one), None)
        inside = PLATE - 22
        if photo:
            sheets.fill(photo, x - inside, y - inside, 2 * inside, 2 * inside, round_=True)
        canvas.circle(x, y, inside, stroke=1, fill=0)
        if not photo:
            canvas.setFillColor(ACCENT)
            canvas.setFont(DISPLAY, 54)
            canvas.drawCentredString(x, y - 18, str(len(self.pages)))
        canvas.setFillColor(INK)
        canvas.setFont(BODY, 11)
        count = self.words["one" if len(self.pages) == 1 else "count"].format(n=len(self.pages))
        canvas.drawCentredString(x, MARGIN - 4, count)

    def _draw_contents(self, sheets: Sheets, numbers: list[int]) -> None:
        sheets.turn()
        if self.dedication:
            sheets.y -= 60
            for line in self.dedication.splitlines():
                sheets.write(line, 14)
            sheets.turn()
        sheets.write(self.words["contents"], 22, font=DISPLAY)
        sheets.y -= 12
        canvas = sheets.canvas
        for page, number in zip(self.pages, numbers, strict=True):
            sheets.need(19)
            sheets.y -= 19
            name = fit_text(page.recipe.title, 11, INNER - 40)[0]
            canvas.setFillColor(INK)
            canvas.setFont(BODY, 11)
            canvas.drawString(MARGIN, sheets.y, name)
            canvas.drawRightString(WIDTH - MARGIN, sheets.y, str(number))
            canvas.setStrokeColor(LINE)
            canvas.line(MARGIN, sheets.y - 5, WIDTH - MARGIN, sheets.y - 5)

    def _draw_recipe(self, sheets: Sheets, page: Page, photo: ImageReader | None) -> None:
        recipe = page.recipe
        sheets.running = f"{fit_text(recipe.title, 9, INNER - 60)[0]} {self.words['next']}"
        sheets.write(recipe.title, 21, font=DISPLAY)
        facts = write_facts(recipe, self.words)
        if facts:
            sheets.y -= 3
            sheets.write(facts, 9.5, color=MUTED)
        if photo:
            sheets.y -= 10
            sheets.show(photo, PHOTO_HEIGHT)
        if recipe.description:
            sheets.y -= 8
            sheets.write(recipe.description, 10.5)
        self._head(sheets, "ingredients")
        section = None
        for line in recipe.ingredients:
            if line.section and line.section != section:
                sheets.y -= 4
                sheets.write(line.section, 10, color=ACCENT)
            section = line.section
            sheets.write(write_line(line, self.language), 10, indent=10)
        self._head(sheets, "steps")
        for number, step in enumerate(recipe.steps, 1):
            sheets.write(step.instruction, 10.5, indent=20, mark=str(number))
            sheets.y -= 4
        if page.notes:
            self._head(sheets, "notes")
            for note in page.notes:
                day = note.day.strftime("%d/%m/%Y") if self.language == "fr" else str(note.day)
                sheets.write(day, 9, color=MUTED)
                for words in note.text.splitlines():
                    sheets.write(words, 10.5)
                sheets.y -= 4

    def _head(self, sheets: Sheets, name: str) -> None:
        # Never alone at the bottom of a page.
        sheets.need(60)
        sheets.y -= 10
        sheets.write(self.words[name], 14, font=DISPLAY, color=ACCENT)
        sheets.y -= 3

    def _draw_credits(self, sheets: Sheets) -> None:
        named = [
            (page.recipe.title, write_credits(page.recipe, page.translated, self.words))
            for page in self.pages
        ]
        if not any(lines for _, lines in named):
            return
        sheets.turn()
        sheets.write(self.words["credits"], 22, font=DISPLAY)
        sheets.y -= 6
        sheets.write(self.words["credits.text"], 10)
        for title, lines in named:
            if not lines:
                continue
            sheets.need(44)
            sheets.y -= 8
            sheets.write(title, 10, font=DISPLAY)
            for line in lines:
                sheets.write(line, 8.5, color=MUTED)
