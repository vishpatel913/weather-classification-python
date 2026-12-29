"""Factory for ComfortCalculator"""

# from app.models.weather_conditions import WeatherClassificationFields


class ComfortIndexCalculator:
    """Calculates comfort index based on values and their types"""

    # def normalize(
    #     self, value: str | int | float, type: WeatherClassificationFields
    # ) -> float:
    #     return 0.0

    # def _create_converter(type: WeatherClassificationFields):

    def calculate_temperature_index(
        self, temperature: float, unit: str | None = "°C"
    ) -> float:
        """Calculates temperature index"""
        return temperature
