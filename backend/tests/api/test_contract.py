"""The committed OpenAPI file is what the frontend client is generated from."""

import json

from fastapi import FastAPI

from app.openapi_export import CONTRACT_PATH, render_contract


def test_committed_contract_matches_the_application(app: FastAPI) -> None:
    assert CONTRACT_PATH.read_text(encoding="utf-8") == render_contract(app), (
        "The API changed. Run `uv run python -m app.openapi_export` in backend/, "
        "then `npm run api:generate` in frontend/."
    )


def test_contract_declares_the_not_ready_answer(app: FastAPI) -> None:
    contract = json.loads(render_contract(app))

    assert set(contract["paths"]["/ready"]["get"]["responses"]) == {"200", "503"}
