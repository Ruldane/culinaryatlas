"""Tell whether the services this process depends on are reachable."""

import logging
from collections.abc import Callable, Mapping
from typing import Literal

from pydantic import BaseModel

logger = logging.getLogger(__name__)

Check = Callable[[], None]


class ReadinessReport(BaseModel):
    """State of each dependency, without the reason of a failure."""

    ready: bool
    checks: dict[str, Literal["ok", "unavailable"]]


def check_readiness(checks: Mapping[str, Check]) -> ReadinessReport:
    """Run every check. A check raises when its dependency cannot be used."""
    results: dict[str, Literal["ok", "unavailable"]] = {}
    for name, check in checks.items():
        try:
            check()
        except Exception as error:
            # The text of a connection error can hold a host or a password.
            logger.warning("Dependency %s is unavailable (%s)", name, type(error).__name__)
            results[name] = "unavailable"
        else:
            results[name] = "ok"
    return ReadinessReport(ready=all(state == "ok" for state in results.values()), checks=results)
