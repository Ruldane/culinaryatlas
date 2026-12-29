"""A source without a network. Its page has the shape of a real one."""

from app.modules.imports.source import PhotoFile, SourcePage, SourceUnavailableError
from tests.features.pictures import picture

LICENSE = "https://creativecommons.org/licenses/by-sa/4.0/"
SOUP = """__NOTOC__{{Recipe summary
| Category = Soup recipes
| Servings = 4
| Time = Prep: 10 minutes<br/>Cooking: 1 hour
| Difficulty = 2
| Image = [[File:Lentil soup.jpg|300px]]
}}
{{recipe}}

'''Lentil soup''' is a [[Cookbook:Soup|soup]] for cold days.<ref>A book</ref>

== Ingredients ==
=== Base ===
* 1 ½ [[Cookbook:Cup|cups]] (300 g) [[Cookbook:Lentil|red lentils]], rinsed
* 2 to 3 cloves of [[Cookbook:Garlic|garlic]]
* [[Cookbook:Salt|Salt]] to taste

== Procedure ==
# Rinse the lentils.
# Simmer for 45 minutes.
#* Stir often.

== Notes, tips, and variations ==
* Add lemon.

[[Category:Soup recipes]]
"""


class FakeLibrary:
    """Pages and photos that a test prepares."""

    def __init__(self) -> None:
        self.pages: dict[str, str] = {}
        self.articles: dict[str, str] = {}
        self.license_url = LICENSE
        self.photo_license_url = "https://creativecommons.org/licenses/by/2.0"
        self.photo = picture(size=(1200, 800))
        self.broken = False
        self.asked: list[str] = []

    def find_page(self, title: str) -> SourcePage | None:
        self.asked.append(title)
        if self.broken:
            raise SourceUnavailableError("down")
        if title not in self.pages:
            return None
        url = f"https://en.wikibooks.org/wiki/{title.replace(' ', '_')}"
        return SourcePage(title, url, "123", self.pages[title], self.license_url)

    def find_photo(self, name: str) -> PhotoFile | None:
        page = f"https://commons.wikimedia.org/wiki/File:{name.replace(' ', '_')}"
        author = '<a href="//example.org">Ana &amp; Co</a>'
        return PhotoFile("https://x", page, author, "CC BY 2.0", self.photo_license_url)

    def find_article_photo(self, article: str) -> str | None:
        if self.broken:
            raise SourceUnavailableError("down")
        return self.articles.get(article)

    def download(self, photo: PhotoFile) -> bytes:
        return self.photo
