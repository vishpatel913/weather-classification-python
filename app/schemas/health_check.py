"""Schema definitions for health check responses."""

from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel


class HealthStatus(StrEnum):
    """Enum of possible health statuses."""

    HEALTHY = "healthy"
    UNHEALTHY = "unhealthy"
    DEGRADED = "degraded"


class HealthCheck(BaseModel):
    """Schema for health check response."""

    status: HealthStatus
    timestamp: datetime
    version: str
    uptime_seconds: float | None = 0.0
    # checks: List[ServiceCheck] = []
