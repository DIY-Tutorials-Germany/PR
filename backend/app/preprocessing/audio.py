"""Audio preprocessing — spectrogram extraction."""

import asyncio
import subprocess
from pathlib import Path

import numpy as np
import structlog

logger = structlog.stdlib.get_logger()


async def extract_spectrogram(
    file_path: str, sr: int = 22050, n_mels: int = 128, hop_length: int = 512
) -> np.ndarray:
    """Extract mel spectrogram from audio file.

    Args:
        file_path: Path to audio file (MP3, WAV, etc.).
        sr: Sample rate for loading.
        n_mels: Number of mel frequency bins.
        hop_length: Hop length for STFT.

    Returns:
        Mel spectrogram of shape [T, n_mels] as float32.
    """
    return await asyncio.to_thread(_extract_spectrogram_sync, file_path, sr, n_mels, hop_length)


def _extract_spectrogram_sync(
    file_path: str, sr: int, n_mels: int, hop_length: int
) -> np.ndarray:
    import librosa

    y, _ = librosa.load(file_path, sr=sr)
    mel_spec = librosa.feature.melspectrogram(y=y, sr=sr, n_mels=n_mels, hop_length=hop_length)
    mel_spec_db = librosa.power_to_db(mel_spec, ref=np.max)

    # Transpose to [T, n_mels] and normalize to [0, 1]
    spec = mel_spec_db.T.astype(np.float32)
    spec = (spec - spec.min()) / (spec.max() - spec.min() + 1e-8)

    logger.info("audio_spectrogram_extracted", path=file_path, shape=spec.shape)
    return spec


async def extract_audio_from_video(video_path: str, output_dir: str) -> str:
    """Extract audio track from video file using ffmpeg.

    Returns:
        Path to extracted audio WAV file.
    """
    output_path = str(Path(output_dir) / f"{Path(video_path).stem}_audio.wav")
    cmd = [
        "ffmpeg", "-i", video_path,
        "-vn", "-acodec", "pcm_s16le", "-ar", "22050", "-ac", "1",
        "-y", output_path,
    ]
    proc = await asyncio.create_subprocess_exec(
        *cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE
    )
    _, stderr = await proc.communicate()

    if proc.returncode != 0:
        logger.warning("audio_extraction_failed", video=video_path, error=stderr.decode())
        raise RuntimeError(f"ffmpeg audio extraction failed: {stderr.decode()}")

    logger.info("audio_extracted_from_video", video=video_path, output=output_path)
    return output_path
