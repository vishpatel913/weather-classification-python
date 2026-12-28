"""Integration tests for which endpoints need a signed-in user"""

import json

import pytest
from fastapi.testclient import TestClient

from app.main import app, handler

WEATHER_PATHS = [
    "/dev/api/v1/weather/current",
    "/dev/api/v1/weather/hourly",
    "/dev/api/v1/weather/daily",
]


def make_gateway_event(path, coordinates, claims):
    """Builds an API Gateway event in payload format 1.0, which the live API sends"""
    query = {
        "latitude": str(coordinates["latitude"]),
        "longitude": str(coordinates["longitude"]),
    }
    return {
        "version": "1.0",
        "resource": "/{proxy+}",
        "path": path,
        "httpMethod": "GET",
        "headers": {"Host": "example.com"},
        "multiValueHeaders": {"Host": ["example.com"]},
        "queryStringParameters": query,
        "multiValueQueryStringParameters": {k: [v] for k, v in query.items()},
        "requestContext": {
            "authorizer": {"claims": claims, "scopes": None},
            "identity": {"sourceIp": "192.0.2.1"},
            "path": path,
            "httpMethod": "GET",
            "stage": "dev",
        },
        "body": None,
        "isBase64Encoded": False,
    }


class TestSignedOut:
    """Test cases for requests without a signed-in user"""

    @pytest.mark.parametrize("path", WEATHER_PATHS)
    def test_weather_is_refused(self, path, sample_coordinates, weather_api_mock):
        """Weather endpoints give 401 and do not call Open-Meteo"""
        result = TestClient(app).get(path, params=sample_coordinates)

        assert result.status_code == 401
        assert result.headers["www-authenticate"] == "Bearer"
        assert not weather_api_mock["forecast"].called

    def test_health_is_open(self):
        """Monitoring does not need a token"""
        assert TestClient(app).get("/dev/api/health").status_code == 200


class TestThroughLambda:
    """Test cases that go through the function's own entry point"""

    def test_signed_in_user_gets_a_forecast(
        self,
        weather_api_mock,
        sample_coordinates,
        mock_current_weather_api_response,
        mock_daily_weather_api_response,
    ):
        """Verified claims in the event are enough to get weather"""
        weather_api_mock["forecast"].respond(
            json={
                **mock_current_weather_api_response,
                **mock_daily_weather_api_response,
            }
        )

        result = handler(
            make_gateway_event(
                WEATHER_PATHS[0], sample_coordinates, {"sub": "user-123"}
            ),
            None,
        )

        assert result["statusCode"] == 200
        assert json.loads(result["body"])["current"]

    def test_missing_claims_are_refused(self, sample_coordinates):
        """The app refuses the request even if the gateway let it through"""
        result = handler(
            make_gateway_event(WEATHER_PATHS[0], sample_coordinates, None), None
        )

        assert result["statusCode"] == 401
