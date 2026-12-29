"""What the endpoint of the weather returns."""

from pydantic import BaseModel, Field

from app.modules.catalog.schemas import CountryName, RecipeSummary


class SameSky(CountryName):
    """A country whose usual month looks like the weather that was given."""

    temperature: int = Field(description="Usual mean of this month, in Celsius.")
    rain: int = Field(description="Usual rain or melted snow of this month, in millimeters.")
    recipes: list[RecipeSummary]


class WeatherPlate(BaseModel):
    """What people cook under the same sky, the closest countries first."""

    countries: list[SameSky]
    source: str
    credit: str
    license: str
