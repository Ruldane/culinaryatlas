"""What people cook elsewhere under the same sky. Nothing is asked to any weather service."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.api.v1.dependencies import Db
from app.api.v1.token_access import read_recipes
from app.modules.weather.climate import Sky
from app.modules.weather.schemas import WeatherPlate
from app.modules.weather.service import read_plate

router = APIRouter(tags=["weather"], dependencies=[Depends(read_recipes)])


@router.get("/weather", operation_id="cookForWeather")
def cook_for_weather(
    db: Db,
    temperature: Annotated[int, Query(ge=-40, le=50, description="In Celsius.")],
    sky: Sky,
    month: Annotated[int, Query(ge=1, le=12)],
) -> WeatherPlate:
    """Return dishes of the countries whose usual month is like this weather."""
    return read_plate(db, temperature, sky, month)
