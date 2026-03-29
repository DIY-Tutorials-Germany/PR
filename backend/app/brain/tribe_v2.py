"""TRIBE v2 concrete implementation stub.

IMPORTANT: Meta's TRIBE v2 is licensed under CC BY-NC (non-commercial).
This implementation requires GPU (A100/H100 recommended) and the model weights
downloaded from HuggingFace (facebook/tribev2).

The BrainModel abstraction layer allows swapping this for any future model.
"""

import numpy as np

from app.brain.base import BrainModel


class TribeV2Model(BrainModel):
    """TRIBE v2 brain foundation model wrapper.

    Requires:
    - GPU with sufficient VRAM (A100 40GB+ recommended)
    - Model weights at TRIBE_MODEL_PATH
    - PyTorch with CUDA support
    """

    def __init__(self, model_path: str, device: str = "cuda:0") -> None:
        self.model_path = model_path
        self.device = device
        self._model = None

    def supported_modalities(self) -> list[str]:
        return ["visual", "audio", "text"]

    async def predict(
        self,
        visual_input: np.ndarray | None = None,
        audio_input: np.ndarray | None = None,
        text_input: list[int] | None = None,
    ) -> np.ndarray:
        """Run TRIBE v2 inference on GPU.

        This is a stub — full implementation requires the TRIBE v2 weights
        and PyTorch with CUDA. Set USE_MOCK_MODEL=true for development.
        """
        raise NotImplementedError(
            "TRIBE v2 inference requires GPU and model weights. "
            "Set USE_MOCK_MODEL=true in your .env for development. "
            "See ml/README.md for TRIBE v2 setup instructions."
        )
