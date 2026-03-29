"""Inference runner — factory for selecting the brain model."""

from functools import lru_cache

import numpy as np

from app.brain.base import BrainModel
from app.config import get_settings


@lru_cache
def get_brain_model() -> BrainModel:
    """Return the appropriate brain model based on configuration."""
    settings = get_settings()

    if settings.USE_MOCK_MODEL:
        from app.brain.mock_model import MockModel

        return MockModel()
    else:
        from app.brain.tribe_v2 import TribeV2Model

        return TribeV2Model(
            model_path=settings.TRIBE_MODEL_PATH,
            device=settings.GPU_DEVICE,
        )


async def run_inference(
    visual_input: np.ndarray | None = None,
    audio_input: np.ndarray | None = None,
    text_input: list[int] | None = None,
) -> np.ndarray:
    """Run brain model inference and return voxel activations.

    Returns:
        Voxel activation tensor of shape [time_steps, 70000].
    """
    model = get_brain_model()
    return await model.predict(
        visual_input=visual_input,
        audio_input=audio_input,
        text_input=text_input,
    )
