"""Analysis and AnalysisResult database models."""

import enum
import uuid
from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, String, func
from sqlalchemy.dialects.postgresql import JSON, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class ContentType(str, enum.Enum):
    VIDEO = "video"
    AUDIO = "audio"
    TEXT = "text"
    IMAGE = "image"


class AnalysisStatus(str, enum.Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class Analysis(Base):
    __tablename__ = "analyses"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("projects.id"), nullable=False, index=True
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True
    )
    content_type: Mapped[ContentType] = mapped_column(Enum(ContentType), nullable=False)
    file_url: Mapped[str] = mapped_column(String(1000), nullable=False)
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False, default="")
    status: Mapped[AnalysisStatus] = mapped_column(
        Enum(AnalysisStatus), default=AnalysisStatus.PENDING, nullable=False
    )
    error_message: Mapped[str | None] = mapped_column(String(2000), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    project = relationship("Project", back_populates="analyses")
    user = relationship("User", back_populates="analyses")
    result = relationship("AnalysisResult", back_populates="analysis", uselist=False, lazy="joined")


class AnalysisResult(Base):
    __tablename__ = "analysis_results"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    analysis_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("analyses.id"), unique=True, nullable=False
    )

    # Aggregate scores (0-100)
    attention_score: Mapped[float] = mapped_column(nullable=False, default=0.0)
    emotion_score: Mapped[float] = mapped_column(nullable=False, default=0.0)
    memory_score: Mapped[float] = mapped_column(nullable=False, default=0.0)
    cognitive_load_score: Mapped[float] = mapped_column(nullable=False, default=0.0)
    decision_score: Mapped[float] = mapped_column(nullable=False, default=0.0)

    # Detailed JSON data
    attention_curve: Mapped[dict] = mapped_column(JSON, nullable=False, default=list)
    emotion_curve: Mapped[dict] = mapped_column(JSON, nullable=False, default=list)
    cognitive_load_curve: Mapped[dict] = mapped_column(JSON, nullable=False, default=list)
    timeline: Mapped[dict] = mapped_column(JSON, nullable=False, default=list)
    brain_region_activations: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    peaks: Mapped[dict] = mapped_column(JSON, nullable=False, default=list)
    dropoffs: Mapped[dict] = mapped_column(JSON, nullable=False, default=list)
    recommendations: Mapped[dict] = mapped_column(JSON, nullable=False, default=list)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    analysis = relationship("Analysis", back_populates="result")
