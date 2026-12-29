"""Service to fetch weather data from Open-Meteo API"""

import structlog

from app.config import settings
from app.schemas.weather_data import WeatherDailyForecastData, WeatherForecastData

from .api_client import WeatherAPIClient
from .mappers import map_current_weather, map_daily_weather, map_hourly_weather
from .models import WeatherApiOptions, WeatherApiParams

logger = structlog.get_logger()


class WeatherService:
    """API client for fetching current, daily, and hourly weather from Open-Meteo"""

    CURRENT_PARAMS = [
        "weather_code",
        "is_day",
        "temperature_2m",
        "apparent_temperature",
        "relative_humidity_2m",
        "wind_speed_10m",
        "precipitation",
        "precipitation_probability",
        "cloud_cover",
        "uv_index",
        "visibility",
    ]

    DAILY_PARAMS = [
        "weather_code",
        "sunrise",
        "sunset",
        "sunshine_duration",
        "temperature_2m_max",
        "temperature_2m_min",
        "apparent_temperature_max",
        "apparent_temperature_min",
        "precipitation_probability_max",
        "precipitation_hours",
        "cloud_cover_mean",
        "uv_index_max",
    ]

    # Days to fetch when the caller does not say
    DEFAULT_FORECAST_DAYS = 3
    DEFAULT_HOURLY_DAYS = 7

    DEFAULT_PARAMS: WeatherApiOptions = {
        "wind_speed_unit": "kmh",
        "timezone": "auto",
        "current": CURRENT_PARAMS,
        "daily": DAILY_PARAMS,
        "hourly": CURRENT_PARAMS,
        "forecast_days": DEFAULT_FORECAST_DAYS,
    }

    def __init__(self, cache_duration_minutes: float = 30):
        self.api_client = WeatherAPIClient(
            base_url=settings.weather_api_base_url,
            timeout=settings.weather_api_timeout,
            cache_duration_minutes=cache_duration_minutes,
        )

    async def get_current_weather(
        self,
        latitude: float,
        longitude: float,
    ) -> WeatherForecastData:
        """Fetch current weather from API"""

        logger.info(
            "Fetching current weather data", latitude=latitude, longitude=longitude
        )

        # Fetch from API
        params: WeatherApiParams = {
            "latitude": latitude,
            "longitude": longitude,
            **self.DEFAULT_PARAMS,
        }

        raw_data = await self.api_client.fetch_weather_data(params)

        weather_data = map_current_weather(raw_data)

        return weather_data

    async def get_daily_weather(
        self,
        latitude: float,
        longitude: float,
        forecast_length: int = DEFAULT_FORECAST_DAYS,
    ) -> list[WeatherDailyForecastData]:
        """Fetch daily weather from Open-Meteo API"""

        logger.info(
            "Fetching daily weather data", latitude=latitude, longitude=longitude
        )

        # Fetch from API
        params: WeatherApiParams = {
            "latitude": latitude,
            "longitude": longitude,
            **self.DEFAULT_PARAMS,
            "forecast_days": forecast_length,
        }

        raw_data = await self.api_client.fetch_weather_data(params)

        weather_data = map_daily_weather(raw_data)

        return weather_data

    async def get_hourly_weather(
        self,
        latitude: float,
        longitude: float,
        forecast_length: int = DEFAULT_HOURLY_DAYS,
    ) -> list[WeatherForecastData]:
        """Fetch daily weather from Open-Meteo API"""

        logger.info(
            "Fetching daily weather data", latitude=latitude, longitude=longitude
        )

        # Fetch from API
        params: WeatherApiParams = {
            "latitude": latitude,
            "longitude": longitude,
            **self.DEFAULT_PARAMS,
            "forecast_days": forecast_length,
        }

        raw_data = await self.api_client.fetch_weather_data(params)

        weather_data = map_hourly_weather(raw_data)

        return weather_data
