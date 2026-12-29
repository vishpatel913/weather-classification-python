"""Weather Router module for handling weather-related API endpoints."""

from typing import Annotated

import structlog
from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.routers.dependencies import get_current_user
from app.schemas.api.weather_response import (
    WeatherForecastResponse,
    WeatherRequestParams,
)
from app.services.weather import WeatherService

logger = structlog.get_logger()

# Set on the router, so that every weather endpoint needs a signed-in user
WeatherRouter = APIRouter(
    prefix="/v1/weather",
    tags=["weather"],
    dependencies=[Depends(get_current_user)],
    responses={status.HTTP_401_UNAUTHORIZED: {"description": "Not signed in"}},
)


Latitude = Annotated[float, Query(..., ge=-90, le=90)]
Longitude = Annotated[float, Query(..., ge=-180, le=180)]
ForecastLength = Annotated[int, Query(..., ge=1, le=16)]


async def get_weather_params(
    latitude: Latitude,
    longitude: Longitude,
    forecast_length: ForecastLength = WeatherService.DEFAULT_FORECAST_DAYS,
):
    """Extracts and returns weather request parameters from query."""
    return WeatherRequestParams(
        latitude=latitude, longitude=longitude, forecast_length=forecast_length
    )


async def get_hourly_weather_params(
    latitude: Latitude,
    longitude: Longitude,
    forecast_length: ForecastLength = WeatherService.DEFAULT_HOURLY_DAYS,
):
    """Extracts and returns request parameters for hourly weather, which has its own default."""
    return WeatherRequestParams(
        latitude=latitude, longitude=longitude, forecast_length=forecast_length
    )


def get_weather_service():
    """Creates and returns an instance of WeatherService as a dependency."""
    return WeatherService(cache_duration_minutes=10)


@WeatherRouter.get("/current", response_model=WeatherForecastResponse)
async def get_current_forecast(
    query: Annotated[WeatherRequestParams, Depends(get_weather_params)],
    weather_service: WeatherService = Depends(get_weather_service),
):
    """Handler for getting current weather conditions"""
    logger.info("Requesting current weather...")

    try:
        current = await weather_service.get_current_weather(
            latitude=query.latitude,
            longitude=query.longitude,
        )
        daily = await weather_service.get_daily_weather(
            latitude=query.latitude,
            longitude=query.longitude,
        )

    except Exception as e:
        logger.error("Unexpected error in current weather endpoint", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="service unavailable",
        ) from e

    logger.info("Requested current weather")

    return WeatherForecastResponse(
        latitude=query.latitude,
        longitude=query.longitude,
        current=current,
        today=daily[0],
    )


@WeatherRouter.get("/hourly", response_model=WeatherForecastResponse)
async def get_hourly_forecast(
    query: Annotated[WeatherRequestParams, Depends(get_hourly_weather_params)],
    weather_service: WeatherService = Depends(get_weather_service),
):
    """Handler for getting hourly weather conditions"""
    logger.info("Requesting hourly weather...")

    try:
        hourly = await weather_service.get_hourly_weather(
            latitude=query.latitude,
            longitude=query.longitude,
            forecast_length=query.forecast_length,
        )

    except Exception as e:
        logger.error("Unexpected error in hourly weather endpoint", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="service unavailable",
        ) from e

    logger.info("Requested hourly weather")

    return WeatherForecastResponse(
        latitude=query.latitude,
        longitude=query.longitude,
        forecast_length=query.forecast_length,
        hourly=hourly,
    )


@WeatherRouter.get("/daily", response_model=WeatherForecastResponse)
async def get_daily_forecast(
    query: Annotated[WeatherRequestParams, Depends(get_weather_params)],
    weather_service: WeatherService = Depends(get_weather_service),
):
    """Handler for getting daily weather conditions"""
    logger.info("Requesting daily weather...")

    try:
        daily = await weather_service.get_daily_weather(
            latitude=query.latitude,
            longitude=query.longitude,
            forecast_length=query.forecast_length,
        )

    except Exception as e:
        logger.error("Unexpected error in daily weather endpoint", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="service unavailable",
        ) from e

    logger.info("Requested daily weather")

    return WeatherForecastResponse(
        latitude=query.latitude,
        longitude=query.longitude,
        forecast_length=query.forecast_length,
        daily=daily,
    )
