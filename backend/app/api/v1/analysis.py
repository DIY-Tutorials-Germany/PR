"""Analysis API routes."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import enforce_rate_limit, get_current_user
from app.models.user import User
from app.schemas.analysis import AnalysisCreate, AnalysisResponse, AnalysisResultResponse
from app.services.analysis import (
    create_analysis,
    get_analysis,
    get_analysis_result,
    list_analyses,
)
from app.services.rate_limiter import increment_usage

router = APIRouter()


@router.post("/", response_model=AnalysisResponse, status_code=status.HTTP_201_CREATED)
async def trigger_analysis(
    data: AnalysisCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(enforce_rate_limit),
) -> AnalysisResponse:
    """Trigger a new analysis. Rate limited by subscription tier."""
    if not data.file_url:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="file_url is required. Upload a file first via POST /upload.",
        )

    analysis = await create_analysis(
        project_id=data.project_id,
        content_type=data.content_type.value,
        file_url=data.file_url,
        original_filename="",
        user=user,
        db=db,
    )

    await increment_usage(user)

    return AnalysisResponse(
        id=analysis.id,
        project_id=analysis.project_id,
        content_type=analysis.content_type.value,
        status=analysis.status.value,
        original_filename=analysis.original_filename,
        created_at=analysis.created_at,
        completed_at=analysis.completed_at,
    )


@router.get("/{analysis_id}", response_model=AnalysisResponse)
async def get_analysis_status(
    analysis_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> AnalysisResponse:
    """Get analysis status (for polling)."""
    analysis = await get_analysis(analysis_id, user, db)
    if analysis is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Analysis not found")

    return AnalysisResponse(
        id=analysis.id,
        project_id=analysis.project_id,
        content_type=analysis.content_type.value,
        status=analysis.status.value,
        original_filename=analysis.original_filename,
        created_at=analysis.created_at,
        completed_at=analysis.completed_at,
    )


@router.get("/{analysis_id}/results")
async def get_results(
    analysis_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> dict:
    """Get full analysis results (only available when status is completed)."""
    analysis = await get_analysis(analysis_id, user, db)
    if analysis is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Analysis not found")

    if analysis.status.value != "completed":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Analysis is {analysis.status.value}. Results available when completed.",
        )

    result = await get_analysis_result(analysis_id, user, db)
    if result is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Results not found")

    return {
        "id": str(result.id),
        "analysis_id": str(result.analysis_id),
        "scores": {
            "attention": result.attention_score,
            "emotion": result.emotion_score,
            "memory": result.memory_score,
            "cognitive_load": result.cognitive_load_score,
            "decision": result.decision_score,
        },
        "timeline": result.timeline,
        "brain_region_activations": result.brain_region_activations,
        "peaks": result.peaks,
        "dropoffs": result.dropoffs,
        "recommendations": result.recommendations,
        "created_at": result.created_at.isoformat(),
    }


@router.get("/", response_model=list[AnalysisResponse])
async def list_user_analyses(
    project_id: uuid.UUID | None = None,
    page: int = 1,
    per_page: int = 20,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[AnalysisResponse]:
    """List analyses for the current user."""
    analyses, _ = await list_analyses(user, db, project_id=project_id, page=page, per_page=per_page)
    return [
        AnalysisResponse(
            id=a.id,
            project_id=a.project_id,
            content_type=a.content_type.value,
            status=a.status.value,
            original_filename=a.original_filename,
            created_at=a.created_at,
            completed_at=a.completed_at,
        )
        for a in analyses
    ]
