"""Brain region to voxel index mapping.

Maps 7 key brain regions to approximate voxel index ranges within the
70,000-voxel output tensor. These ranges are used by the interpreter
to compute business-relevant cognitive metrics.
"""

import numpy as np

BRAIN_REGIONS: dict[str, tuple[int, int]] = {
    "visual_cortex": (0, 10_000),           # V1-V4, LOC — visual processing
    "auditory_cortex": (10_000, 18_000),     # A1, belt — sound processing
    "prefrontal_cortex": (18_000, 28_000),   # dlPFC, vmPFC, OFC — executive function
    "amygdala": (28_000, 34_000),            # Emotional salience, valence
    "hippocampus": (34_000, 42_000),         # Memory encoding, novelty detection
    "anterior_cingulate": (42_000, 52_000),  # Attention, conflict monitoring
    "temporal_lobe": (52_000, 70_000),       # Language, semantic processing
}


def get_region_activation(voxels: np.ndarray, region: str) -> np.ndarray:
    """Get mean activation over time for a specific brain region.

    Args:
        voxels: Voxel tensor of shape [T, 70000].
        region: Region name from BRAIN_REGIONS.

    Returns:
        Mean activation per timestep as [T] array.
    """
    start, end = BRAIN_REGIONS[region]
    return np.mean(voxels[:, start:end], axis=1)


def get_all_region_activations(voxels: np.ndarray) -> dict[str, np.ndarray]:
    """Get mean activation curves for all brain regions.

    Returns:
        Dict mapping region name to [T] activation array.
    """
    return {name: get_region_activation(voxels, name) for name in BRAIN_REGIONS}


def get_region_summary(voxels: np.ndarray) -> dict[str, float]:
    """Get overall mean activation per region (single scalar).

    Returns:
        Dict mapping region name to mean activation (0-1 scale).
    """
    return {
        name: float(np.mean(get_region_activation(voxels, name)))
        for name in BRAIN_REGIONS
    }
