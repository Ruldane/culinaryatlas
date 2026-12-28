"""What any language model must offer."""

from dataclasses import dataclass
from typing import Any, Literal, Protocol

from pydantic import BaseModel


@dataclass(frozen=True)
class Task[Output: BaseModel]:
    """One kind of request, with its instructions and the shape of its answer."""

    name: str
    output: type[Output]
    # Includes the thinking of the model.
    max_tokens: int
    effort: Literal["low", "medium", "high"] = "medium"


@dataclass(frozen=True)
class Usage:
    """What one call used, to count its price."""

    model: str
    input_tokens: int = 0
    output_tokens: int = 0
    cache_read_tokens: int = 0
    cache_write_tokens: int = 0


@dataclass(frozen=True)
class Reply[Output: BaseModel]:
    """An answer that has the right shape. Its content is not checked yet."""

    output: Output
    usage: Usage


class ModelError(Exception):
    """No answer that can be used. The code is shown to the person, the usage is still paid."""

    def __init__(self, code: str, usage: Usage | None = None) -> None:
        super().__init__(code)
        self.code = code
        self.usage = usage


class LanguageModel(Protocol):
    """Answers one task. It has no tool, no memory and no access to the data of the site."""

    name: str

    def answer[Output: BaseModel](
        self, task: Task[Output], data: dict[str, Any], seconds: float, image: bytes | None = None
    ) -> Reply[Output]:
        """Read the data, and a WebP image if there is one.

        Return the answer, or raise ModelError before the time is over.
        """
