"""Mock brain model for development — no GPU required.

Generates realistic-looking synthetic voxel data using temporal patterns
that produce demo-worthy outputs in the dashboard.
"""

import numpy as np

from app.brain.base import BrainModel

# Region index ranges matching regions.py
_VISUAL = (0, 10_000)
_AUDITORY = (10_000, 18_000)
_PREFRONTAL = (18_000, 28_000)
_AMYGDALA = (28_000, 34_000)
_HIPPOCAMPUS = (34_000, 42_000)
_ANTERIOR_CINGULATE = (42_000, 52_000)
_TEMPORAL = (52_000, 70_000)


class MockModel(BrainModel):
    """Generates synthetic voxel activations with realistic temporal dynamics.

    Patterns:
    - Initial attention spike (first 2s), gradual decay, periodic re-engagement
    - Modality-responsive regions (visual input → visual cortex activation, etc.)
    - Emotional arc with mid-point peak
    - Memory encoding bursts at novelty transitions
    """

    def supported_modalities(self) -> list[str]:
        return ["visual", "audio", "text"]

    async def predict(
        self,
        visual_input: np.ndarray | None = None,
        audio_input: np.ndarray | None = None,
        text_input: list[int] | None = None,
    ) -> np.ndarray:
        """Generate synthetic voxel activations based on input characteristics."""
        time_steps = self._infer_time_steps(visual_input, audio_input, text_input)
        rng = np.random.default_rng(seed=42)

        voxels = np.zeros((time_steps, self.NUM_VOXELS), dtype=np.float32)

        t = np.linspace(0, 1, time_steps)

        # Base activation patterns per region
        voxels[:, _VISUAL[0]:_VISUAL[1]] = self._visual_pattern(t, rng, visual_input)
        voxels[:, _AUDITORY[0]:_AUDITORY[1]] = self._auditory_pattern(t, rng, audio_input)
        voxels[:, _PREFRONTAL[0]:_PREFRONTAL[1]] = self._prefrontal_pattern(t, rng)
        voxels[:, _AMYGDALA[0]:_AMYGDALA[1]] = self._amygdala_pattern(t, rng)
        voxels[:, _HIPPOCAMPUS[0]:_HIPPOCAMPUS[1]] = self._hippocampus_pattern(t, rng)
        voxels[:, _ANTERIOR_CINGULATE[0]:_ANTERIOR_CINGULATE[1]] = self._attention_pattern(
            t, rng
        )
        voxels[:, _TEMPORAL[0]:_TEMPORAL[1]] = self._temporal_pattern(t, rng, text_input)

        # Add global noise
        voxels += rng.normal(0, 0.05, voxels.shape).astype(np.float32)

        return np.clip(voxels, 0.0, 1.0)

    def _infer_time_steps(
        self,
        visual: np.ndarray | None,
        audio: np.ndarray | None,
        text: list[int] | None,
    ) -> int:
        """Determine number of output time steps from inputs."""
        if visual is not None:
            return visual.shape[0]
        if audio is not None:
            return audio.shape[0]
        if text is not None:
            return max(len(text) // 10, 30)
        return 60  # Default ~20 seconds at 3fps

    def _visual_pattern(
        self, t: np.ndarray, rng: np.random.Generator, visual: np.ndarray | None
    ) -> np.ndarray:
        """Visual cortex: responds to visual input with motion-correlated activation."""
        n_steps = len(t)
        n_voxels = _VISUAL[1] - _VISUAL[0]
        base = 0.3 + 0.4 * np.sin(2 * np.pi * t * 3) ** 2

        if visual is not None and len(visual) > 1:
            # Compute frame differences as motion proxy
            diffs = np.mean(np.abs(np.diff(visual.astype(np.float32), axis=0)), axis=(1, 2, 3))
            diffs = np.concatenate([[diffs[0]], diffs])
            diffs = diffs / (diffs.max() + 1e-8)
            motion = np.interp(np.linspace(0, 1, n_steps), np.linspace(0, 1, len(diffs)), diffs)
            base = base + 0.3 * motion

        pattern = np.tile(base[:, None], (1, n_voxels))
        pattern += rng.normal(0, 0.08, pattern.shape).astype(np.float32)
        return pattern

    def _auditory_pattern(
        self, t: np.ndarray, rng: np.random.Generator, audio: np.ndarray | None
    ) -> np.ndarray:
        """Auditory cortex: responds to audio energy."""
        n_voxels = _AUDITORY[1] - _AUDITORY[0]
        base = 0.25 + 0.2 * np.sin(2 * np.pi * t * 5)

        if audio is not None:
            energy = np.mean(audio, axis=1)
            energy = energy / (energy.max() + 1e-8)
            energy_interp = np.interp(
                np.linspace(0, 1, len(t)), np.linspace(0, 1, len(energy)), energy
            )
            base = base + 0.4 * energy_interp

        pattern = np.tile(base[:, None], (1, n_voxels))
        pattern += rng.normal(0, 0.06, pattern.shape).astype(np.float32)
        return pattern

    def _prefrontal_pattern(self, t: np.ndarray, rng: np.random.Generator) -> np.ndarray:
        """Prefrontal cortex: decision-making, builds toward end (CTA)."""
        n_voxels = _PREFRONTAL[1] - _PREFRONTAL[0]
        # Gradual increase with acceleration near the end
        base = 0.2 + 0.5 * t**1.5 + 0.15 * np.sin(2 * np.pi * t * 2)
        pattern = np.tile(base[:, None], (1, n_voxels))
        pattern += rng.normal(0, 0.07, pattern.shape).astype(np.float32)
        return pattern

    def _amygdala_pattern(self, t: np.ndarray, rng: np.random.Generator) -> np.ndarray:
        """Amygdala: emotional response with mid-point peak and end spike."""
        n_voxels = _AMYGDALA[1] - _AMYGDALA[0]
        # Two emotional peaks: one mid-point, one near end
        peak1 = np.exp(-((t - 0.4) ** 2) / 0.02)
        peak2 = np.exp(-((t - 0.85) ** 2) / 0.01)
        base = 0.2 + 0.5 * peak1 + 0.4 * peak2 + 0.1 * np.sin(2 * np.pi * t * 4)
        pattern = np.tile(base[:, None], (1, n_voxels))
        pattern += rng.normal(0, 0.08, pattern.shape).astype(np.float32)
        return pattern

    def _hippocampus_pattern(self, t: np.ndarray, rng: np.random.Generator) -> np.ndarray:
        """Hippocampus: memory encoding with novelty bursts."""
        n_voxels = _HIPPOCAMPUS[1] - _HIPPOCAMPUS[0]
        # Novelty bursts at transitions (0.15, 0.4, 0.7, 0.9)
        transitions = [0.15, 0.4, 0.7, 0.9]
        base = np.full_like(t, 0.2)
        for tr in transitions:
            base += 0.4 * np.exp(-((t - tr) ** 2) / 0.005)
        pattern = np.tile(base[:, None], (1, n_voxels))
        pattern += rng.normal(0, 0.06, pattern.shape).astype(np.float32)
        return pattern

    def _attention_pattern(self, t: np.ndarray, rng: np.random.Generator) -> np.ndarray:
        """Anterior cingulate: attention with initial spike, decay, and re-engagement."""
        n_voxels = _ANTERIOR_CINGULATE[1] - _ANTERIOR_CINGULATE[0]
        # High initial attention, decay, re-engagement pulses
        initial = 0.8 * np.exp(-5 * t)
        sustained = 0.3 * (1 + np.sin(2 * np.pi * t * 2)) / 2
        # Re-engagement peaks
        reengagement = 0.3 * np.exp(-((t - 0.3) ** 2) / 0.01) + 0.25 * np.exp(
            -((t - 0.65) ** 2) / 0.01
        )
        base = initial + sustained + reengagement
        pattern = np.tile(base[:, None], (1, n_voxels))
        pattern += rng.normal(0, 0.07, pattern.shape).astype(np.float32)
        return pattern

    def _temporal_pattern(
        self, t: np.ndarray, rng: np.random.Generator, text: list[int] | None
    ) -> np.ndarray:
        """Temporal lobe: language/semantic processing, enhanced by text input."""
        n_voxels = _TEMPORAL[1] - _TEMPORAL[0]
        base = 0.25 + 0.2 * np.sin(2 * np.pi * t * 3)

        if text is not None:
            # More text tokens → more sustained temporal activation
            intensity = min(len(text) / 200, 1.0)
            base = base + 0.3 * intensity

        pattern = np.tile(base[:, None], (1, n_voxels))
        pattern += rng.normal(0, 0.06, pattern.shape).astype(np.float32)
        return pattern
