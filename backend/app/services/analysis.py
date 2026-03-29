"""Analysis service — orchestrates analysis creation and retrieval."""

import uuid

import structlog
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.models.analysis import Analysis, AnalysisResult, AnalysisStatus, ContentType
from app.models.user import User
from app.workers.tasks import run_analysis_task

logger = structlog.stdlib.get_logger()


async def create_analysis(
    project_id: uuid.UUID,
    content_type: str,
    file_url: str,
    original_filename: str,
    user: User,
    db: AsyncSession,
) -> Analysis:
    """Create an analysis record and dispatch the processing task."""
    analysis = Analysis(
        id=uuid.uuid4(),
        project_id=project_id,
        user_id=user.id,
        content_type=ContentType(content_type),
        file_url=file_url,
        original_filename=original_filename,
        status=AnalysisStatus.PENDING,
    )
    db.add(analysis)
    await db.flush()

    # Dispatch Celery task
    run_analysis_task.delay(str(analysis.id))
    logger.info("analysis_dispatched", analysis_id=str(analysis.id))

    return analysis


async def get_analysis(
    analysis_id: uuid.UUID, user: User, db: AsyncSession
) -> Analysis | None:
    """Get an analysis by ID, ensuring it belongs to the user."""
    result = await db.execute(
        select(Analysis)
        .options(joinedload(Analysis.result))
        .where(Analysis.id == analysis_id, Analysis.user_id == user.id)
    )
    return result.scalar_one_or_none()


async def get_analysis_result(
    analysis_id: uuid.UUID, user: User, db: AsyncSession
) -> AnalysisResult | None:
    """Get the result for an analysis, ensuring it belongs to the user."""
    result = await db.execute(
        select(AnalysisResult)
        .join(Analysis)
        .where(Analysis.id == analysis_id, Analysis.user_id == user.id)
    )
    return result.scalar_one_or_none()


async def list_analyses(
    user: User,
    db: AsyncSession,
    project_id: uuid.UUID | None = None,
    page: int = 1,
    per_page: int = 20,
) -> tuple[list[Analysis], int]:
    """List analyses for a user, optionally filtered by project."""
    query = select(Analysis).where(Analysis.user_id == user.id)
    count_query = select(func.count()).select_from(Analysis).where(Analysis.user_id == user.id)

    if project_id:
        query = query.where(Analysis.project_id == project_id)
        count_query = count_query.where(Analysis.project_id == project_id)

    query = query.order_by(Analysis.created_at.desc())
    query = query.offset((page - 1) * per_page).limit(per_page)

    result = await db.execute(query)
    analyses = list(result.scalars().all())

    count_result = await db.execute(count_query)
    total = count_result.scalar() or 0

    return analyses, total
