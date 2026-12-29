"""Weather service data models and enums"""

from enum import Enum
from typing import TypedDict


class WeatherDataType(Enum):
    """Enum for different weather data types"""

    CURRENT = "current"
    DAILY = "daily"
    HOURLY = "hourly"


WeatherApiResponseValue = str | int | float


class WeatherApiResponse(TypedDict):
    """Model for weather API response"""

    latitude: float
    longitude: float
    generationtime_ms: float
    utc_offset_seconds: int
    timezone: str
    timezone_abbreviation: str
    elevation: float
    current: dict[str, WeatherApiResponseValue] | None
    hourly: list[WeatherApiResponseValue] | None
    daily: list[WeatherApiResponseValue] | None
    current_units: dict[str, str] | None
    hourly_units: dict[str, str] | None
    daily_units: dict[str, str] | None


class WeatherApiParams(TypedDict):
    """Model for weather API request parameters"""

    latitude: float
    longitude: float

    current: list[str] | None
    daily: list[str] | None
    hourly: list[str] | None

    timezone: str = "auto"
    forecast_days: int | None = 3
    wind_speed_unit: str | None = "kmh"
    temperature_unit: str | None = "celsius"
    precipitation_unit: str | None = "mm"
