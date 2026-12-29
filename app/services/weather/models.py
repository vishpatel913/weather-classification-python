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


class WeatherApiOptions(TypedDict, total=False):
    """Optional weather API settings. Open-Meteo uses its own default for any left out"""

    current: list[str]
    daily: list[str]
    hourly: list[str]

    timezone: str
    forecast_days: int
    wind_speed_unit: str
    temperature_unit: str
    precipitation_unit: str


class WeatherApiParams(WeatherApiOptions):
    """Model for weather API request parameters"""

    latitude: float
    longitude: float
