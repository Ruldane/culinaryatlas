"""Find links in what people and models write."""

import re

_LINK = re.compile(r"https?:|www\.|<[a-z/]", re.IGNORECASE)


def has_link(text: str) -> bool:
    """Tell whether a text leads somewhere else."""
    return bool(_LINK.search(text))
