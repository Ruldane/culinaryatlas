"""The helpers of the community, for two people who know each other."""

from tests.features.browser import Browser
from tests.features.community.conftest import chief, published
from tests.features.studio.conftest import write

__all__ = ["chief", "published", "write"]


def hide_advert(author: Browser, slug: str, reporter: Browser, chief: Browser) -> None:
    """Make an administrator hide a comment that someone reported."""
    comment = author.post(f"/recipes/{slug}/comments", {"body": "Buy my pans."}).json()
    report = {"target": "comment", "name": comment["id"], "reason": "spam"}
    assert reporter.post("/reports", report).status_code == 204
    waiting = chief.get("/admin/moderation").json()["reports"][0]
    decision = {"action": "hidden", "note": "Advertising."}
    assert chief.patch(f"/admin/reports/{waiting['id']}", decision).status_code == 204
