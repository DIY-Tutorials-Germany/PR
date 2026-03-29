"""File storage utilities for local and S3 backends."""

import os
import uuid
from pathlib import Path

from app.config import get_settings


async def save_upload(content: bytes, filename: str, subdir: str = "") -> str:
    """Save uploaded file to local storage. Returns the relative file path."""
    settings = get_settings()
    ext = Path(filename).suffix
    unique_name = f"{uuid.uuid4().hex}{ext}"
    upload_dir = Path(settings.UPLOAD_DIR) / subdir
    upload_dir.mkdir(parents=True, exist_ok=True)
    file_path = upload_dir / unique_name
    file_path.write_bytes(content)
    return str(file_path)


async def read_file(file_path: str) -> bytes:
    """Read file from storage."""
    return Path(file_path).read_bytes()


async def delete_file(file_path: str) -> None:
    """Delete file from storage."""
    path = Path(file_path)
    if path.exists():
        os.remove(path)
