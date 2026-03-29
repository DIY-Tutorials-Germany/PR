"""Brain interpretation layer — voxel activations to business metrics.

Translates raw voxel tensor output from the brain model into actionable
marketing metrics: attention, emotion, memory, cognitive load, and decision.
"""

import numpy as np
from scipy.signal import find_peaks

from app.brain.regions import BRAIN_REGIONS, get_region_activation


def normalize_to_100(values: np.ndarray) -> np.ndarray:
    """Normalize values to 0-100 range using percentile-based scaling."""
    p5 = np.percentile(values, 5)
    p95 = np.percentile(values, 95)
    if p95 - p5 < 1e-8:
        return np.full_like(values, 50.0)
    normalized = (values - p5) / (p95 - p5) * 100
    return np.clip(normalized, 0, 100).astype(np.float64)


def compute_attention_curve(voxels: np.ndarray) -> np.ndarray:
    """Compute attention score over time (0-100).

    Weighted combination: anterior_cingulate (0.5) + prefrontal (0.3) + visual (0.2).
    """
    ac = get_region_activation(voxels, "anterior_cingulate")
    pfc = get_region_activation(voxels, "prefrontal_cortex")
    vis = get_region_activation(voxels, "visual_cortex")
    raw = 0.5 * ac + 0.3 * pfc + 0.2 * vis
    return normalize_to_100(raw)


def compute_emotion_curve(voxels: np.ndarray) -> np.ndarray:
    """Compute emotion score over time (0-100).

    Weighted: amygdala (0.6) + prefrontal (0.2) + temporal (0.2).
    """
    amy = get_region_activation(voxels, "amygdala")
    pfc = get_region_activation(voxels, "prefrontal_cortex")
    tmp = get_region_activation(voxels, "temporal_lobe")
    raw = 0.6 * amy + 0.2 * pfc + 0.2 * tmp
    return normalize_to_100(raw)


def compute_memory_score(voxels: np.ndarray) -> float:
    """Compute overall memory encoding score (0-100).

    Based on hippocampus activation with novelty signal boost.
    """
    hip = get_region_activation(voxels, "hippocampus")
    pfc = get_region_activation(voxels, "prefrontal_cortex")
    tmp = get_region_activation(voxels, "temporal_lobe")
    raw = 0.5 * hip + 0.3 * pfc + 0.2 * tmp
    return float(np.clip(np.mean(normalize_to_100(raw)), 0, 100))


def compute_cognitive_load_curve(voxels: np.ndarray) -> np.ndarray:
    """Compute cognitive load over time (0-100).

    High load = distributed high activation across executive regions.
    """
    pfc = get_region_activation(voxels, "prefrontal_cortex")
    ac = get_region_activation(voxels, "anterior_cingulate")
    tmp = get_region_activation(voxels, "temporal_lobe")
    raw = 0.4 * pfc + 0.3 * ac + 0.3 * tmp
    return normalize_to_100(raw)


def compute_decision_score(voxels: np.ndarray) -> float:
    """Compute decision likelihood score (0-100).

    PFC activation combined with emotional engagement.
    """
    pfc = get_region_activation(voxels, "prefrontal_cortex")
    amy = get_region_activation(voxels, "amygdala")
    ac = get_region_activation(voxels, "anterior_cingulate")
    raw = 0.5 * pfc + 0.3 * amy + 0.2 * ac
    return float(np.clip(np.mean(normalize_to_100(raw)), 0, 100))


def detect_peaks(curve: np.ndarray, metric_name: str, fps: int = 3) -> list[dict]:
    """Detect significant peaks in a metric curve.

    Args:
        curve: Metric values over time (0-100).
        metric_name: Name of the metric.
        fps: Frames per second for timestamp calculation.

    Returns:
        List of peak dicts with timestamp_ms, metric, score, label.
    """
    if len(curve) < 3:
        return []

    indices, properties = find_peaks(curve, prominence=15, distance=fps * 2)
    peaks = []
    for idx in indices:
        peaks.append({
            "timestamp_ms": int(idx / fps * 1000),
            "metric": metric_name,
            "score": float(curve[idx]),
            "label": f"Peak {metric_name} ({curve[idx]:.0f})",
        })
    return peaks


def detect_dropoffs(curve: np.ndarray, metric_name: str, fps: int = 3) -> list[dict]:
    """Detect significant drop-offs in a metric curve.

    A drop-off is a decrease of >15 points within a short window.

    Args:
        curve: Metric values over time (0-100).
        metric_name: Name of the metric.
        fps: Frames per second for timestamp calculation.

    Returns:
        List of dropoff dicts with timestamp_ms, metric, drop_amount, label.
    """
    window = max(fps, 3)
    dropoffs = []

    for i in range(window, len(curve)):
        drop = float(curve[i - window] - curve[i])
        if drop > 15:
            dropoffs.append({
                "timestamp_ms": int(i / fps * 1000),
                "metric": metric_name,
                "drop_amount": drop,
                "label": f"{metric_name} drop ({drop:.0f} pts)",
            })

    return dropoffs


def compute_full_analysis(voxels: np.ndarray, fps: int = 3) -> dict:
    """Run full brain interpretation pipeline on voxel tensor.

    Args:
        voxels: Voxel activation tensor [T, 70000].
        fps: Frames per second of the input content.

    Returns:
        Complete analysis result dict with scores, curves, peaks, dropoffs,
        and brain region activations.
    """
    attention = compute_attention_curve(voxels)
    emotion = compute_emotion_curve(voxels)
    cognitive_load = compute_cognitive_load_curve(voxels)
    memory = compute_memory_score(voxels)
    decision = compute_decision_score(voxels)

    # Build timeline
    timeline = []
    for i in range(len(attention)):
        timeline.append({
            "timestamp_ms": int(i / fps * 1000),
            "attention": float(attention[i]),
            "emotion": float(emotion[i]),
            "memory": float(memory),
            "cognitive_load": float(cognitive_load[i]),
            "decision": float(decision),
        })

    # Detect peaks and dropoffs
    all_peaks = []
    all_dropoffs = []
    for name, curve in [("attention", attention), ("emotion", emotion), ("cognitive_load", cognitive_load)]:
        all_peaks.extend(detect_peaks(curve, name, fps))
        all_dropoffs.extend(detect_dropoffs(curve, name, fps))

    # Brain region activations (normalized to 0-100)
    region_activations = []
    for region_name in BRAIN_REGIONS:
        activation = get_region_activation(voxels, region_name)
        mean_val = float(np.mean(activation))
        # Scale from 0-1 to 0-100
        region_activations.append({
            "region": region_name,
            "activation": min(100.0, max(0.0, mean_val * 100)),
        })

    return {
        "attention_score": float(np.mean(attention)),
        "emotion_score": float(np.mean(emotion)),
        "memory_score": memory,
        "cognitive_load_score": float(np.mean(cognitive_load)),
        "decision_score": decision,
        "attention_curve": attention.tolist(),
        "emotion_curve": emotion.tolist(),
        "cognitive_load_curve": cognitive_load.tolist(),
        "timeline": timeline,
        "brain_region_activations": region_activations,
        "peaks": sorted(all_peaks, key=lambda p: p["score"], reverse=True),
        "dropoffs": sorted(all_dropoffs, key=lambda d: d["drop_amount"], reverse=True),
    }
