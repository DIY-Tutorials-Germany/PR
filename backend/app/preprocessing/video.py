"""Video preprocessing — frame extraction and normalization."""

import asyncio
from pathlib import Path

import numpy as np

import structlog

logger = structlog.stdlib.get_logger()


async def extract_frames(
    file_path: str, target_fps: int = 3, target_size: tuple[int, int] = (224, 224)
) -> np.ndarray:
    """Extract frames from video at target FPS, resized to target dimensions.

    Args:
        file_path: Path to the video file.
        target_fps: Frames per second to extract.
        target_size: (width, height) to resize frames to.

    Returns:
        Array of shape [T, H, W, 3] as uint8.
    """
    return await asyncio.to_thread(_extract_frames_sync, file_path, target_fps, target_size)


def _extract_frames_sync(
    file_path: str, target_fps: int, target_size: tuple[int, int]
) -> np.ndarray:
    import cv2

    cap = cv2.VideoCapture(file_path)
    if not cap.isOpened():
        raise ValueError(f"Cannot open video file: {file_path}")

    original_fps = cap.get(cv2.CAP_PROP_FPS)
    if original_fps <= 0:
        original_fps = 30.0

    frame_interval = max(1, int(original_fps / target_fps))
    frames = []
    frame_idx = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break
        if frame_idx % frame_interval == 0:
            frame = cv2.resize(frame, target_size)
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            frames.append(frame)
        frame_idx += 1

    cap.release()

    if not frames:
        raise ValueError(f"No frames extracted from video: {file_path}")

    logger.info("video_frames_extracted", path=file_path, count=len(frames))
    return np.array(frames, dtype=np.uint8)


async def get_video_metadata(file_path: str) -> dict:
    """Get video metadata (duration, fps, resolution)."""
    return await asyncio.to_thread(_get_metadata_sync, file_path)


def _get_metadata_sync(file_path: str) -> dict:
    import cv2

    cap = cv2.VideoCapture(file_path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    cap.release()

    return {
        "duration_seconds": frame_count / fps if fps > 0 else 0,
        "fps": fps,
        "width": width,
        "height": height,
        "frame_count": frame_count,
    }
