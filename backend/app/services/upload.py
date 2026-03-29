"""File upload service."""

from pathlib import Path

import structlog
from fastapi import UploadFile

from app.config import get_settings
from app.utils.storage import save_upload

logger = structlog.stdlib.get_logger()

ALLOWED_VIDEO_TYPES = {".mp4", ".mov", ".avi", ".mkv", ".webm"}
ALLOWED_AUDIO_TYPES = {".mp3", ".wav", ".ogg", ".m4a", ".flac"}
ALLOWED_TEXT_TYPES = {".txt", ".pdf", ".md", ".csv"}
ALLOWED_IMAGE_TYPES = {".jpg", ".jpeg", ".png", ".gif", ".webp"}

MAX_VIDEO_SIZE = 500 * 1024 * 1024   # 500 MB
MAX_AUDIO_SIZE = 50 * 1024 * 1024    # 50 MB
MAX_TEXT_SIZE = 10 * 1024 * 1024     # 10 MB
MAX_IMAGE_SIZE = 20 * 1024 * 1024    # 20 MB


def detect_content_type(filename: str) -> str:
    """Detect content type from file extension."""
    ext = Path(filename).suffix.lower()
    if ext in ALLOWED_VIDEO_TYPES:
        return "video"
    if ext in ALLOWED_AUDIO_TYPES:
        return "audio"
    if ext in ALLOWED_TEXT_TYPES:
        return "text"
    if ext in ALLOWED_IMAGE_TYPES:
        return "image"
    raise ValueError(f"Unsupported file type: {ext}")


def validate_file_size(content_type: str, size: int) -> None:
    """Validate file size against content type limits."""
    limits = {
        "video": MAX_VIDEO_SIZE,
        "audio": MAX_AUDIO_SIZE,
        "text": MAX_TEXT_SIZE,
        "image": MAX_IMAGE_SIZE,
    }
    max_size = limits.get(content_type, MAX_TEXT_SIZE)
    if size > max_size:
        raise ValueError(
            f"File too large for {content_type}. "
            f"Maximum: {max_size // (1024 * 1024)}MB"
        )


async def handle_upload(file: UploadFile) -> tuple[str, str]:
    """Process a file upload and return (file_path, content_type).

    Validates file type and size, saves to storage.
    """
    if not file.filename:
        raise ValueError("No filename provided")

    content_type = detect_content_type(file.filename)
    content = await file.read()
    validate_file_size(content_type, len(content))

    file_path = await save_upload(content, file.filename, subdir=content_type)
    logger.info(
        "file_uploaded",
        filename=file.filename,
        content_type=content_type,
        size=len(content),
    )

    return file_path, content_type
