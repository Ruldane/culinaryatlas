"""What any language model must offer."""

from dataclasses import dataclass, replace
from typing import Any, Literal, Protocol, Self

from pydantic import BaseModel


@dataclass(frozen=True)
class Web:
    """Lets the model search the web, in one country, for a few searches only."""

    country: str
    most_searches: int


@dataclass(frozen=True)
class Task[Output: BaseModel]:
    """One kind of request, with its instructions and the shape of its answer."""

    name: str
    output: type[Output]
    # Includes the thinking of the model.
    max_tokens: int
    effort: Literal["low", "medium", "high"] = "medium"
    # Nothing: the model reads its data, and nothing else.
    web: Web | None = None


@dataclass(frozen=True)
class Usage:
    """What one call used, to count its price."""

    model: str
    input_tokens: int = 0
    output_tokens: int = 0
    cache_read_tokens: int = 0
    cache_write_tokens: int = 0
    web_searches: int = 0

    def __add__(self, other: Self) -> Self:
        """Add a call to the ones before it. The last model gives the price."""
        return replace(
            other,
            input_tokens=self.input_tokens + other.input_tokens,
            output_tokens=self.output_tokens + other.output_tokens,
            cache_read_tokens=self.cache_read_tokens + other.cache_read_tokens,
            cache_write_tokens=self.cache_write_tokens + other.cache_write_tokens,
            web_searches=self.web_searches + other.web_searches,
        )


@dataclass(frozen=True)
class Reply[Output: BaseModel]:
    """An answer that has the right shape. Its content is not checked yet."""

    output: Output
    usage: Usage
    # The pages that the web search really gave. Any other address was made up.
    sources: frozenset[str] = frozenset()


class ModelError(Exception):
    """No answer that can be used. The code is shown to the person, the usage is still paid."""

    def __init__(self, code: str, usage: Usage | None = None) -> None:
        super().__init__(code)
        self.code = code
        self.usage = usage


class LanguageModel(Protocol):
    """Answers one task. It has no memory and no access to the data of the site.

    Its only tool is the web search of a task that asks for it.
    """

    name: str

    def answer[Output: BaseModel](
        self, task: Task[Output], data: dict[str, Any], seconds: float, image: bytes | None = None
    ) -> Reply[Output]:
        """Read the data, and a WebP image if there is one.

        Return the answer, or raise ModelError before the time is over.
        """
