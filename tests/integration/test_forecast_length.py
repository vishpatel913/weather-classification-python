"""Integration tests for the forecast_length limits on the weather endpoints"""

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(name="test_client")
def fixture_test_client():
    """Client that returns server errors as responses, as a real caller sees them"""
    return TestClient(app, raise_server_exceptions=False)


@pytest.mark.usefixtures("signed_in_user")
class TestForecastLength:
    """Test cases for the number of days a caller can ask for"""

    @pytest.mark.parametrize("endpoint", ["hourly", "daily"])
    @pytest.mark.parametrize("forecast_length", [-5, 0, 17])
    def test_out_of_range_is_refused(
        self,
        *,
        test_client,
        weather_api_mock,
        sample_coordinates,
        endpoint,
        forecast_length,
    ):
        """Test a length outside 1 to 16 is a 422 that names the parameter"""
        result = test_client.get(
            f"/dev/api/v1/weather/{endpoint}",
            params={**sample_coordinates, "forecast_length": forecast_length},
        )

        assert result.status_code == 422
        assert result.json()["detail"][0]["loc"] == ["query", "forecast_length"]
        assert not weather_api_mock["forecast"].calls.called

    @pytest.mark.parametrize("forecast_length", [1, 16])
    def test_limits_are_accepted(
        self,
        *,
        test_client,
        weather_api_mock,
        sample_coordinates,
        mock_daily_weather_api_response,
        forecast_length,
    ):
        """Test the shortest and longest lengths reach the weather API"""
        weather_api_mock["forecast"].respond(json=mock_daily_weather_api_response)

        result = test_client.get(
            "/dev/api/v1/weather/daily",
            params={**sample_coordinates, "forecast_length": forecast_length},
        )

        assert result.status_code == 200
        request = weather_api_mock["forecast"].calls.last.request
        assert request.url.params["forecast_days"] == str(forecast_length)

    @pytest.mark.parametrize(
        ("endpoint", "mock_response", "expected_days"),
        [
            ("hourly", "mock_hourly_weather_api_response", 7),
            ("daily", "mock_daily_weather_api_response", 3),
        ],
    )
    def test_default_length(
        self,
        *,
        request,
        test_client,
        weather_api_mock,
        sample_coordinates,
        endpoint,
        mock_response,
        expected_days,
    ):
        """Test each endpoint's length when the caller leaves it out"""
        weather_api_mock["forecast"].respond(
            json=request.getfixturevalue(mock_response)
        )

        result = test_client.get(
            f"/dev/api/v1/weather/{endpoint}", params=sample_coordinates
        )

        assert result.status_code == 200
        assert result.json()["forecast_length"] == expected_days
        api_request = weather_api_mock["forecast"].calls.last.request
        assert api_request.url.params["forecast_days"] == str(expected_days)
