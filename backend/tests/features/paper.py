"""Read what is written on a printed page, without a program that reads PDF files."""

from collections.abc import Callable
from typing import Any

import pytest
from reportlab.pdfgen.canvas import Canvas

# The lines of each page.
type Pages = list[list[str]]


def watch_pages(monkeypatch: pytest.MonkeyPatch) -> Pages:
    """Return the pages that are printed from now on. The last one is open: it is empty."""
    pages: Pages = [[]]

    def watch(name: str) -> None:
        write: Callable[..., Any] = getattr(Canvas, name)

        def writing(canvas: Canvas, x: float, y: float, text: str, **options: Any) -> Any:  # noqa: ANN401
            pages[-1].append(text)
            return write(canvas, x, y, text, **options)

        monkeypatch.setattr(Canvas, name, writing)

    for name in ("drawString", "drawCentredString", "drawRightString"):
        watch(name)
    turn = Canvas.showPage

    def turning(canvas: Canvas) -> None:
        pages.append([])
        turn(canvas)

    monkeypatch.setattr(Canvas, "showPage", turning)
    return pages
