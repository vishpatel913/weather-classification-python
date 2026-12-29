"""Schema definitions for weather response."""

from pydantic import BaseModel, Field

from app.schemas.api.response_base import ResponseBase
from app.schemas.weather_data import WeatherDailyForecastData, WeatherForecastData


class WeatherRequestParams(BaseModel):
    """Schema for the request parameters of weather routes"""

    latitude: float = Field(..., ge=-90, le=90, description="Latitude")
    longitude: float = Field(..., ge=-180, le=180, description="Longitude")
    forecast_length: int | None = Field(
        default=3, ge=1, le=16, description="Request timeline in days (1, 3, 7, 14, 16)"
    )


class WeatherForecastResponse(WeatherRequestParams, ResponseBase):
    """Schema for the response from weather routes"""

    current: WeatherForecastData | None = Field(
        default=None, description="Current forecast for requested coords"
    )
    today: WeatherDailyForecastData | None = Field(
        default=None, description="Today's daily forecast for requested coords"
    )
    hourly: list[WeatherForecastData] | None = Field(
        default=None, description="Hourly forecast for requested coords"
    )
    daily: list[WeatherDailyForecastData] | None = Field(
        default=None, description="Daily forecast for requested coords"
    )
