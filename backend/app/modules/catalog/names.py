"""Turn names into addresses."""

import re
import unicodedata


def slugify(name: str) -> str:
    """Return lowercase ASCII words joined by hyphens: "Bœuf à la mode" is "boeuf-a-la-mode"."""
    spelled = name.lower().replace("œ", "oe").replace("æ", "ae").replace("ß", "ss")
    ascii_only = unicodedata.normalize("NFKD", spelled).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", ascii_only).strip("-")
