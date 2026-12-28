"""Turn the markup of a wiki page into plain text. What is not understood is refused."""

import html
import re

_LINK = re.compile(r"\[\[([^\[\]|]*)(?:\|([^\[\]]*))?\]\]")
_CONVERT = re.compile(
    r"\{\{\s*convert\s*\|\s*([\d.,/]+)\s*\|\s*([^|{}]+?)\s*(?:\|[^{}]*)?\}\}", re.I
)
_FILE = re.compile(r"\s*(?:File|Image)\s*:", re.I)


class PageRefusedError(Exception):
    """The page cannot become a recipe. The text is a stable code."""


def _read_link(match: re.Match[str]) -> str:
    target, label = match[1], match[2]
    if _FILE.match(target) or target.lower().startswith("category:"):
        return ""
    # "[[Cookbook:Onion]]" without a label shows the name of the page.
    return label if label is not None else target.rpartition(":")[2]


def remove_hidden(markup: str) -> str:
    """Take out what readers of the page never see: comments and footnotes."""
    markup = re.sub(r"<!--.*?-->", "", markup, flags=re.S)
    markup = re.sub(r"<ref[^>/]*/>", "", markup, flags=re.I)
    return re.sub(r"<ref.*?</ref>", "", markup, flags=re.S | re.I)


def to_text(markup: str) -> str:
    """Return the words of one line."""
    text = _CONVERT.sub(r"\1 \2", markup)
    # A file can hold links in its caption, so links are read from the inside out.
    while (read := _LINK.sub(_read_link, text)) != text:
        text = read
    text = re.sub(r"\[https?://\S+\s+([^\]]+)\]", r"\1", text)
    text = re.sub(r"<[^<>]+>", " ", text).replace("'''", "").replace("''", "")
    if re.search(r"\{\{|\}\}|\[\[|\]\]", text):
        raise PageRefusedError("template")
    text = " ".join(html.unescape(text).split())
    return re.sub(r"\s+([,.;:)])", r"\1", text)


def split_template(markup: str, name: str) -> tuple[dict[str, str], str]:
    """Take a template out of a page. Return its named values and the rest of the page."""
    start = re.search(r"\{\{\s*" + name + r"\s*(?=[|}\n])", markup, re.I)
    if not start:
        return {}, markup
    depth = 0
    for match in re.finditer(r"\{\{|\}\}", markup[start.start() :]):
        depth += 1 if match[0] == "{{" else -1
        if depth == 0:
            end = start.start() + match.end()
            break
    else:
        raise PageRefusedError("template")
    body = markup[start.end() : end - 2]
    # A "|" inside a link does not separate two values.
    parts = re.split(r"\|(?![^\[\]]*\]\])", body)
    values = {}
    for part in parts:
        key, equals, value = part.partition("=")
        if equals and value.strip():
            values[key.strip().lower()] = value.strip()
    return values, markup[: start.start()] + markup[end:]


def split_sections(markup: str) -> list[tuple[str, str]]:
    """Cut a page at its main headings. The first part has no heading."""
    parts = re.split(r"^==([^=].*?)==[ \t]*$", markup, flags=re.M)
    return [("", parts[0]), *zip(map(to_text, parts[1::2]), parts[2::2], strict=True)]
