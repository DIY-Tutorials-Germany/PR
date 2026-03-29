"""Abstract brain model interface for model swappability."""

from abc import ABC, abstractmethod

import numpy as np


class BrainModel(ABC):
    """Abstract base for brain foundation models.

    Any model (TRIBE v2, future alternatives, or mocks) must implement this
    interface. The predict() method takes preprocessed inputs and returns
    voxel activation tensors.
    """

    NUM_VOXELS = 70_000

    @abstractmethod
    async def predict(
        self,
        visual_input: np.ndarray | None = None,
        audio_input: np.ndarray | None = None,
        text_input: list[int] | None = None,
    ) -> np.ndarray:
        """Run inference and return predicted voxel activations.

        Args:
            visual_input: Video frames as [T, H, W, C] uint8 array, or None.
            audio_input: Mel spectrogram as [T, n_mels] float32 array, or None.
            text_input: Token IDs as list of integers, or None.

        Returns:
            Voxel activation tensor of shape [time_steps, 70000] as float32.
        """
        ...

    @abstractmethod
    def supported_modalities(self) -> list[str]:
        """Return list of supported input modalities (e.g. ['visual', 'audio', 'text'])."""
        ...
