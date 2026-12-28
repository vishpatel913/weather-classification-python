"""Dependencies shared by routers."""

from dataclasses import dataclass
from typing import Any, Optional

from fastapi import HTTPException, Request, status
import structlog

from app.config import settings

logger = structlog.get_logger()


@dataclass(frozen=True)
class CurrentUser:
    """The signed-in user a request belongs to."""

    id: str


def _get_verified_user_id(event: dict[str, Any]) -> Optional[str]:
    """Reads the user's ID from the claims of a token that API Gateway has checked."""
    authorizer = event.get("requestContext", {}).get("authorizer") or {}
    claims = authorizer.get("claims") or {}
    return claims.get("sub")


def get_current_user(request: Request) -> CurrentUser:
    """Returns the signed-in user, or refuses the request with a 401.

    Never reads the Authorization header, because its token has not been checked here.
    """
    # Mangum adds the event to every request that reaches the Lambda function. A local server has
    # no event, so only there does the local user apply.
    if "aws.event" in request.scope:
        user_id = _get_verified_user_id(request.scope["aws.event"])
    else:
        user_id = settings.local_user_id

    if not user_id:
        logger.warning("Refused a request without a signed-in user")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="not signed in",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return CurrentUser(id=user_id)
