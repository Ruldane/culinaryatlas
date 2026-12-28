"""Write the API contract that the frontend client is generated from.

Run `python -m app.openapi_export` after any change of the API.
"""

import json
from pathlib import Path

from fastapi import FastAPI

from app.core.config import Settings
from app.main import create_app

CONTRACT_PATH = Path(__file__).resolve().parents[2] / "contracts" / "openapi.json"


def render_contract(app: FastAPI) -> str:
    """Return the contract as stable, readable JSON."""
    return json.dumps(app.openapi(), indent=2, ensure_ascii=False) + "\n"


def main() -> None:
    """Export the contract. Placeholder URLs are enough: nothing connects."""
    settings = Settings.model_validate(
        {
            "app_env": "test",
            "database_url": "postgresql+psycopg://unused",
            "redis_jobs_url": "redis://unused",
            "app_base_url": "http://unused",
            "smtp_host": "unused",
            "storage_url": "http://unused",
            "storage_access_key": "unused",
            "storage_secret_key": "unused",
        }
    )
    CONTRACT_PATH.write_text(render_contract(create_app(settings)), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
