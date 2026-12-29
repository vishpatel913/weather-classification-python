"""
Model to represent a value with its unit, and an optional min/max model
to represent metrics and values.
"""

from typing import TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T", int, float, str)


class MetricValue[T: (int, float, str)](BaseModel):
    """
    A simple model to represent a value with its unit.
    """

    value: T = Field(..., description="Value of the metric")
    unit: str = Field(..., description="Unit of the metric")


class MetricRangeValue[T: (int, float, str)](BaseModel):
    """
    A min/max model to represent values with their unit.
    """

    max: T | None = Field(default=None, description="Maximum value of the metric")
    min: T | None = Field(default=None, description="Minimum value of the metric")
    unit: str = Field(..., description="Unit of the metric")
