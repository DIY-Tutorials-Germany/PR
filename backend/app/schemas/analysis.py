"""Analysis-related Pydantic schemas."""

import enum
import uuid
from datetime import datetime

from pydantic import BaseModel, Field


class ContentTypeEnum(str, enum.Enum):
    VIDEO = "video"
    AUDIO = "audio"
    TEXT = "text"
    IMAGE = "image"


class AnalysisCreate(BaseModel):
    project_id: uuid.UUID
    content_type: ContentTypeEnum
    file_url: str | None = None


class AnalysisResponse(BaseModel):
    id: uuid.UUID
    project_id: uuid.UUID
    content_type: str
    status: str
    original_filename: str
    created_at: datetime
    completed_at: datetime | None

    model_config = {"from_attributes": True}


class ScoreBreakdown(BaseModel):
    attention: float = Field(ge=0, le=100)
    emotion: float = Field(ge=0, le=100)
    memory: float = Field(ge=0, le=100)
    cognitive_load: float = Field(ge=0, le=100)
    decision: float = Field(ge=0, le=100)


class TimelinePoint(BaseModel):
    timestamp_ms: int
    attention: float
    emotion: float
    memory: float
    cognitive_load: float
    decision: float


class Peak(BaseModel):
    timestamp_ms: int
    metric: str
    score: float
    label: str | None = None


class Dropoff(BaseModel):
    timestamp_ms: int
    metric: str
    drop_amount: float
    label: str | None = None


class RegionActivation(BaseModel):
    region: str
    activation: float = Field(ge=0, le=100)


class Severity(str, enum.Enum):
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"


class Recommendation(BaseModel):
    category: str
    severity: Severity
    title: str
    description: str
    timestamp_ms: int | None = None


class AnalysisResultResponse(BaseModel):
    id: uuid.UUID
    analysis_id: uuid.UUID
    scores: ScoreBreakdown
    timeline: list[TimelinePoint]
    brain_region_activations: list[RegionActivation]
    peaks: list[Peak]
    dropoffs: list[Dropoff]
    recommendations: list[Recommendation]
    created_at: datetime

    model_config = {"from_attributes": True}
