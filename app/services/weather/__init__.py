"""Weather service package - main public interface"""

from .exceptions import (
    WeatherAPIFormatError,
    WeatherAPIHTTPError,
    WeatherAPITimeoutError,
    WeatherServiceError,
)
from .models import WeatherDataType
from .service import WeatherService

__all__ = [
    "WeatherService",
    "WeatherServiceError",
    "WeatherAPITimeoutError",
    "WeatherAPIHTTPError",
    "WeatherAPIFormatError",
    "WeatherDataType",
]
