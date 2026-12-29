"""Links that open something without an account."""

from typing import Any

from pydantic import ValidationInfo


def write_link(data: Any, info: ValidationInfo, page: str) -> Any:  # noqa: ANN401
    """Turn the secret of an answer into the address that the person can send."""
    if isinstance(data, dict) and "secret" in data and info.context:
        return data | {"link": f"{info.context['site']}{page}#token={data['secret']}"}
    return data


LINK = (
    "Give it to the person, who sends it themself. It is shown once, and whoever holds it can "
    "open it."
)
