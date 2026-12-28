"""Unit tests for the dependencies shared by routers"""

import pytest
from fastapi import HTTPException, Request

from app.config import settings
from app.routers.dependencies import CurrentUser, get_current_user


def make_request(**scope) -> Request:
    """Builds the smallest request that a dependency can read"""
    return Request({"type": "http", "headers": [], **scope})


def make_event(authorizer) -> dict:
    """Builds the part of an API Gateway event that holds the verified token"""
    return {"requestContext": {"authorizer": authorizer}}


class TestGetCurrentUserBehindApiGateway:
    """Test cases for requests that come through API Gateway"""

    def test_returns_the_user_in_the_verified_claims(self):
        """The sub claim is the user's ID"""
        event = make_event({"claims": {"sub": "user-123"}})

        assert get_current_user(make_request(**{"aws.event": event})) == CurrentUser(
            id="user-123"
        )

    @pytest.mark.parametrize("local_user_id", ["", "local-user"])
    @pytest.mark.parametrize(
        "event",
        [
            pytest.param({}, id="no request context"),
            pytest.param({"requestContext": {}}, id="no authorizer"),
            pytest.param(make_event(None), id="empty authorizer"),
            pytest.param(make_event({"claims": None}), id="no claims"),
            pytest.param(make_event({"claims": {}}), id="no sub"),
            pytest.param(make_event({"claims": {"sub": ""}}), id="empty sub"),
        ],
    )
    def test_refuses_an_event_without_a_user(self, monkeypatch, event, local_user_id):
        """The local user never stands in for a missing one once deployed"""
        monkeypatch.setattr(settings, "local_user_id", local_user_id)

        with pytest.raises(HTTPException) as error:
            get_current_user(make_request(**{"aws.event": event}))

        assert error.value.status_code == 401

    def test_ignores_an_unverified_authorization_header(self):
        """Only claims that API Gateway has checked count"""
        request = make_request(
            headers=[(b"authorization", b"Bearer made-up")],
            **{"aws.event": make_event(None)},
        )

        with pytest.raises(HTTPException) as error:
            get_current_user(request)

        assert error.value.status_code == 401


class TestGetCurrentUserLocally:
    """Test cases for a local server, which has no API Gateway in front of it"""

    def test_returns_the_local_user(self, monkeypatch):
        """The setting stands in for signing in"""
        monkeypatch.setattr(settings, "local_user_id", "local-user")

        assert get_current_user(make_request()) == CurrentUser(id="local-user")

    def test_refuses_when_no_local_user_is_set(self):
        """Nobody is signed in by default"""
        with pytest.raises(HTTPException) as error:
            get_current_user(make_request())

        assert error.value.status_code == 401
