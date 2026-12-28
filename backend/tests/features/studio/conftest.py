from collections.abc import Callable
from typing import Any

import pytest

from tests.features.browser import Browser

CONTENT: dict[str, Any] = {
    "title": "Lentils of the week",
    "description": "A pot for two evenings.",
    "servings": 4,
    "prep_minutes": 10,
    "cook_minutes": 30,
    "difficulty": "easy",
    "countries": ["FR"],
    "terms": [{"kind": "specialty", "name": "Stew"}],
    "ingredients": [
        {"quantity": "1 1/2", "unit": "cup", "name": "green lentils"},
        {"quantity": "2-3", "name": "carrots", "note": "diced"},
        {"name": "salt", "note": "to taste"},
    ],
    "steps": [
        {"instruction": "Rinse the lentils."},
        {"instruction": "Simmer until soft.", "duration_seconds": 1800},
    ],
}

Write = Callable[..., Any]
Submit = Callable[[Browser, dict[str, Any]], Any]


@pytest.fixture
def write() -> Write:
    """Start a recipe and save its words. Named values replace those of the lentils."""

    def run(cook: Browser, **changes: object) -> Any:  # noqa: ANN401
        draft = cook.post("/studio/recipes", {}).json()
        response = cook.patch(
            f"/studio/recipes/{draft['id']}",
            {"revision": draft["revision"], "content": CONTENT | changes},
        )
        assert response.status_code == 200, response.text
        return response.json()

    return run


def submit(cook: Browser, draft: dict[str, Any]) -> Any:  # noqa: ANN401
    return cook.post(f"/studio/recipes/{draft['id']}/submit", {"rights_confirmed": True})


def approve(admin: Browser, draft: dict[str, Any]) -> Any:  # noqa: ANN401
    review = admin.get(f"/admin/reviews/{draft['id']}").json()
    return admin.post(f"/admin/reviews/{draft['id']}/approve", {"version_id": review["version_id"]})
