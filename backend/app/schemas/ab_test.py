"""A/B test-related Pydantic schemas."""

import uuid
from datetime import datetime

from pydantic import BaseModel, Field


class ABTestCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    project_id: uuid.UUID
    analysis_a_id: uuid.UUID
    analysis_b_id: uuid.UUID


class MetricComparison(BaseModel):
    metric: str
    score_a: float
    score_b: float
    difference: float
    winner: str  # "a" or "b"


class ABTestResponse(BaseModel):
    id: uuid.UUID
    name: str
    project_id: uuid.UUID
    analysis_a_id: uuid.UUID
    analysis_b_id: uuid.UUID
    winner: str | None
    comparisons: list[MetricComparison]
    created_at: datetime

    model_config = {"from_attributes": True}
