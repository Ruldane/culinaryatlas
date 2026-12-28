"""What the tools return. Unknown fields of the API are dropped."""

from typing import Literal

from pydantic import BaseModel


class ServiceStatus(BaseModel):
    """State of the platform and of each service it depends on."""

    ready: bool
    checks: dict[str, Literal["ok", "unavailable"]]
