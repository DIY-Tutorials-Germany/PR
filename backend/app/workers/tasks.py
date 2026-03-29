"""Celery tasks for analysis pipeline."""

import asyncio
import uuid
from datetime import datetime, timezone
from pathlib import Path

import structlog
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker

from app.brain.interpreter import compute_full_analysis
from app.brain.recommendations import generate_recommendations
from app.brain.runner import run_inference
from app.config import get_settings
from app.models.analysis import Analysis, AnalysisResult, AnalysisStatus, ContentType
from app.workers.celery_app import celery_app

logger = structlog.stdlib.get_logger()


def _get_sync_session() -> Session:
    """Create a synchronous database session for Celery workers."""
    settings = get_settings()
    engine = create_engine(settings.DATABASE_URL_SYNC)
    session_factory = sessionmaker(bind=engine)
    return session_factory()


@celery_app.task(bind=True, max_retries=3, default_retry_delay=30)
def run_analysis_task(self, analysis_id: str) -> dict:
    """Execute the full analysis pipeline for a given analysis.

    Pipeline:
    1. Load analysis record from DB
    2. Preprocess content based on type (video/audio/text)
    3. Run brain model inference
    4. Compute metrics and scores
    5. Generate recommendations
    6. Store results in DB
    """
    log = logger.bind(analysis_id=analysis_id, task_id=self.request.id)
    db = _get_sync_session()

    try:
        # 1. Load analysis
        analysis = db.execute(
            select(Analysis).where(Analysis.id == analysis_id)
        ).scalar_one_or_none()

        if analysis is None:
            log.error("analysis_not_found")
            return {"status": "error", "message": "Analysis not found"}

        # Update status to processing
        analysis.status = AnalysisStatus.PROCESSING
        db.commit()
        log.info("analysis_processing_started")

        # 2. Preprocess based on content type
        visual_input = None
        audio_input = None
        text_input = None

        file_path = analysis.file_url

        if analysis.content_type == ContentType.VIDEO:
            visual_input, audio_input = asyncio.run(
                _preprocess_video(file_path)
            )
        elif analysis.content_type == ContentType.AUDIO:
            audio_input = asyncio.run(_preprocess_audio(file_path))
        elif analysis.content_type == ContentType.TEXT:
            text_input = asyncio.run(_preprocess_text(file_path))
        elif analysis.content_type == ContentType.IMAGE:
            visual_input = asyncio.run(_preprocess_image(file_path))

        # 3. Run brain model inference
        voxels = asyncio.run(
            run_inference(
                visual_input=visual_input,
                audio_input=audio_input,
                text_input=text_input,
            )
        )
        log.info("inference_complete", voxel_shape=voxels.shape)

        # 4. Compute full analysis
        result_data = compute_full_analysis(voxels)

        # 5. Generate recommendations
        recommendations = generate_recommendations(result_data)
        result_data["recommendations"] = recommendations

        # 6. Store results
        analysis_result = AnalysisResult(
            id=uuid.uuid4(),
            analysis_id=analysis.id,
            attention_score=result_data["attention_score"],
            emotion_score=result_data["emotion_score"],
            memory_score=result_data["memory_score"],
            cognitive_load_score=result_data["cognitive_load_score"],
            decision_score=result_data["decision_score"],
            attention_curve=result_data["attention_curve"],
            emotion_curve=result_data["emotion_curve"],
            cognitive_load_curve=result_data["cognitive_load_curve"],
            timeline=result_data["timeline"],
            brain_region_activations=result_data["brain_region_activations"],
            peaks=result_data["peaks"],
            dropoffs=result_data["dropoffs"],
            recommendations=recommendations,
        )
        db.add(analysis_result)

        analysis.status = AnalysisStatus.COMPLETED
        analysis.completed_at = datetime.now(timezone.utc)
        db.commit()

        log.info("analysis_completed")
        return {"status": "completed", "analysis_id": analysis_id}

    except Exception as exc:
        db.rollback()
        log.error("analysis_failed", error=str(exc))

        # Update status to failed
        try:
            analysis = db.execute(
                select(Analysis).where(Analysis.id == analysis_id)
            ).scalar_one_or_none()
            if analysis:
                analysis.status = AnalysisStatus.FAILED
                analysis.error_message = str(exc)[:2000]
                db.commit()
        except Exception:
            pass

        raise self.retry(exc=exc)

    finally:
        db.close()


async def _preprocess_video(file_path: str):
    """Preprocess video: extract frames and audio."""
    from app.preprocessing.video import extract_frames

    visual = await extract_frames(file_path)

    audio = None
    try:
        from app.preprocessing.audio import extract_audio_from_video, extract_spectrogram

        audio_path = await extract_audio_from_video(
            file_path, str(Path(file_path).parent)
        )
        audio = await extract_spectrogram(audio_path)
    except Exception:
        logger.warning("audio_extraction_skipped", file=file_path)

    return visual, audio


async def _preprocess_audio(file_path: str):
    """Preprocess audio file."""
    from app.preprocessing.audio import extract_spectrogram

    return await extract_spectrogram(file_path)


async def _preprocess_text(file_path: str):
    """Preprocess text file."""
    from app.preprocessing.text import read_text_file, tokenize_text

    text = await read_text_file(file_path)
    return await tokenize_text(text)


async def _preprocess_image(file_path: str):
    """Preprocess image as single-frame video input."""
    import numpy as np

    try:
        import cv2
        img = cv2.imread(file_path)
        img = cv2.resize(img, (224, 224))
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        # Repeat single frame to create temporal dimension
        return np.stack([img] * 30, axis=0)
    except Exception:
        return None
