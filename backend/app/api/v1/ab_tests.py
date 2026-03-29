"""A/B test API routes."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models.ab_test import ABTest
from app.models.analysis import Analysis, AnalysisResult, AnalysisStatus
from app.models.user import User
from app.schemas.ab_test import ABTestCreate, ABTestResponse, MetricComparison

router = APIRouter()


def _compare_metrics(result_a: AnalysisResult, result_b: AnalysisResult) -> list[MetricComparison]:
    """Compare metrics between two analysis results."""
    metrics = [
        ("attention", result_a.attention_score, result_b.attention_score),
        ("emotion", result_a.emotion_score, result_b.emotion_score),
        ("memory", result_a.memory_score, result_b.memory_score),
        ("cognitive_load", result_a.cognitive_load_score, result_b.cognitive_load_score),
        ("decision", result_a.decision_score, result_b.decision_score),
    ]
    comparisons = []
    for name, score_a, score_b in metrics:
        diff = score_a - score_b
        winner = "a" if diff >= 0 else "b"
        # For cognitive load, lower is generally better
        if name == "cognitive_load":
            winner = "a" if diff <= 0 else "b"
        comparisons.append(
            MetricComparison(
                metric=name,
                score_a=score_a,
                score_b=score_b,
                difference=abs(diff),
                winner=winner,
            )
        )
    return comparisons


def _determine_winner(comparisons: list[MetricComparison]) -> str | None:
    """Determine overall winner based on metric comparisons."""
    a_wins = sum(1 for c in comparisons if c.winner == "a")
    b_wins = sum(1 for c in comparisons if c.winner == "b")
    if a_wins > b_wins:
        return "a"
    elif b_wins > a_wins:
        return "b"
    return None


@router.post("/", response_model=ABTestResponse, status_code=status.HTTP_201_CREATED)
async def create_ab_test(
    data: ABTestCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> ABTestResponse:
    """Create an A/B test comparing two completed analyses."""
    # Validate both analyses exist, belong to user, and are completed
    for aid, label in [(data.analysis_a_id, "A"), (data.analysis_b_id, "B")]:
        result = await db.execute(
            select(Analysis).where(Analysis.id == aid, Analysis.user_id == user.id)
        )
        analysis = result.scalar_one_or_none()
        if analysis is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Analysis {label} not found",
            )
        if analysis.status != AnalysisStatus.COMPLETED:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Analysis {label} is not completed yet",
            )

    # Get results
    result_a = (
        await db.execute(
            select(AnalysisResult).where(AnalysisResult.analysis_id == data.analysis_a_id)
        )
    ).scalar_one_or_none()
    result_b = (
        await db.execute(
            select(AnalysisResult).where(AnalysisResult.analysis_id == data.analysis_b_id)
        )
    ).scalar_one_or_none()

    if result_a is None or result_b is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="One or both analyses have no results",
        )

    comparisons = _compare_metrics(result_a, result_b)
    winner = _determine_winner(comparisons)

    ab_test = ABTest(
        id=uuid.uuid4(),
        project_id=data.project_id,
        user_id=user.id,
        name=data.name,
        analysis_a_id=data.analysis_a_id,
        analysis_b_id=data.analysis_b_id,
        winner=winner,
        comparison_data=[c.model_dump() for c in comparisons],
    )
    db.add(ab_test)
    await db.flush()

    return ABTestResponse(
        id=ab_test.id,
        name=ab_test.name,
        project_id=ab_test.project_id,
        analysis_a_id=ab_test.analysis_a_id,
        analysis_b_id=ab_test.analysis_b_id,
        winner=winner,
        comparisons=comparisons,
        created_at=ab_test.created_at,
    )


@router.get("/{ab_test_id}", response_model=ABTestResponse)
async def get_ab_test(
    ab_test_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> ABTestResponse:
    """Get an A/B test by ID."""
    result = await db.execute(
        select(ABTest).where(ABTest.id == ab_test_id, ABTest.user_id == user.id)
    )
    ab_test = result.scalar_one_or_none()
    if ab_test is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="A/B test not found")

    comparisons = [MetricComparison(**c) for c in ab_test.comparison_data]

    return ABTestResponse(
        id=ab_test.id,
        name=ab_test.name,
        project_id=ab_test.project_id,
        analysis_a_id=ab_test.analysis_a_id,
        analysis_b_id=ab_test.analysis_b_id,
        winner=ab_test.winner,
        comparisons=comparisons,
        created_at=ab_test.created_at,
    )


@router.get("/", response_model=list[ABTestResponse])
async def list_ab_tests(
    project_id: uuid.UUID | None = None,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[ABTestResponse]:
    """List A/B tests for the current user."""
    query = select(ABTest).where(ABTest.user_id == user.id)
    if project_id:
        query = query.where(ABTest.project_id == project_id)
    query = query.order_by(ABTest.created_at.desc())

    result = await db.execute(query)
    tests = result.scalars().all()

    return [
        ABTestResponse(
            id=t.id,
            name=t.name,
            project_id=t.project_id,
            analysis_a_id=t.analysis_a_id,
            analysis_b_id=t.analysis_b_id,
            winner=t.winner,
            comparisons=[MetricComparison(**c) for c in t.comparison_data],
            created_at=t.created_at,
        )
        for t in tests
    ]
