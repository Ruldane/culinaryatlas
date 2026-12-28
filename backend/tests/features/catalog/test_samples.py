import pytest
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.modules.catalog.models import Origin, Recipe, RecipeVersion
from app.modules.catalog.samples import load_samples
from tests.features.browser import Browser


def test_loads_labelled_recipes_once(browser: Browser, db: Session) -> None:
    first = load_samples(db, "development")
    again = load_samples(db, "development")
    db.commit()

    assert first >= 14
    assert again == 0
    assert db.scalar(select(func.count()).select_from(Recipe)) == first
    assert set(db.scalars(select(RecipeVersion.origin))) == {Origin.AI}
    slug = db.scalars(select(Recipe.slug)).first()
    assert browser.get(f"/recipes/{slug}").json()["origin"] == "ai"


def test_never_loads_samples_in_production(db: Session, feature_settings: Settings) -> None:
    with pytest.raises(RuntimeError, match="production"):
        load_samples(db, "production")
