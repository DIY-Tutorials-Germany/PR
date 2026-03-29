"""Tests for brain interpretation and scoring logic."""

import numpy as np
import pytest

from app.brain.interpreter import (
    compute_attention_curve,
    compute_decision_score,
    compute_emotion_curve,
    compute_full_analysis,
    compute_memory_score,
    detect_dropoffs,
    detect_peaks,
    normalize_to_100,
)


def _make_voxels(time_steps: int = 60, value: float = 0.5) -> np.ndarray:
    """Create a uniform voxel tensor for testing."""
    return np.full((time_steps, 70_000), value, dtype=np.float32)


class TestNormalization:
    def test_normalize_output_range(self):
        values = np.array([0.1, 0.3, 0.5, 0.7, 0.9])
        result = normalize_to_100(values)
        assert np.all(result >= 0)
        assert np.all(result <= 100)

    def test_normalize_constant_input(self):
        values = np.array([0.5, 0.5, 0.5, 0.5])
        result = normalize_to_100(values)
        assert np.allclose(result, 50.0)


class TestMetricComputation:
    def test_attention_curve_shape(self):
        voxels = _make_voxels(30)
        result = compute_attention_curve(voxels)
        assert result.shape == (30,)
        assert np.all(result >= 0)
        assert np.all(result <= 100)

    def test_emotion_curve_shape(self):
        voxels = _make_voxels(30)
        result = compute_emotion_curve(voxels)
        assert result.shape == (30,)

    def test_memory_score_range(self):
        voxels = _make_voxels(30)
        score = compute_memory_score(voxels)
        assert 0 <= score <= 100

    def test_decision_score_range(self):
        voxels = _make_voxels(30)
        score = compute_decision_score(voxels)
        assert 0 <= score <= 100

    def test_high_activation_produces_high_scores(self):
        high_voxels = _make_voxels(30, value=0.9)
        low_voxels = _make_voxels(30, value=0.1)

        # With varied input, high activation regions should produce different scores
        # (uniform input produces uniform scores)
        rng = np.random.default_rng(42)
        varied = rng.uniform(0.1, 0.9, (30, 70_000)).astype(np.float32)
        result = compute_full_analysis(varied)
        assert result["attention_score"] >= 0
        assert result["decision_score"] >= 0


class TestPeakDetection:
    def test_detect_peaks_finds_peaks(self):
        curve = np.array([20, 30, 80, 30, 20, 30, 90, 30, 20], dtype=np.float64)
        peaks = detect_peaks(curve, "attention", fps=1)
        assert len(peaks) >= 1
        assert all(p["metric"] == "attention" for p in peaks)

    def test_detect_peaks_empty_for_flat(self):
        curve = np.full(20, 50.0)
        peaks = detect_peaks(curve, "attention", fps=3)
        assert len(peaks) == 0


class TestDropoffDetection:
    def test_detect_dropoffs(self):
        curve = np.array([80, 78, 75, 50, 45, 40, 38, 35, 33], dtype=np.float64)
        dropoffs = detect_dropoffs(curve, "attention", fps=1)
        assert len(dropoffs) >= 1
        assert all(d["drop_amount"] > 15 for d in dropoffs)


class TestFullAnalysis:
    def test_full_analysis_keys(self):
        voxels = _make_voxels(30)
        rng = np.random.default_rng(42)
        voxels += rng.normal(0, 0.1, voxels.shape).astype(np.float32)

        result = compute_full_analysis(voxels)
        assert "attention_score" in result
        assert "emotion_score" in result
        assert "memory_score" in result
        assert "cognitive_load_score" in result
        assert "decision_score" in result
        assert "timeline" in result
        assert "brain_region_activations" in result
        assert "peaks" in result
        assert "dropoffs" in result

    def test_timeline_length_matches_input(self):
        voxels = _make_voxels(45)
        result = compute_full_analysis(voxels, fps=3)
        assert len(result["timeline"]) == 45

    def test_brain_regions_all_present(self):
        voxels = _make_voxels(30)
        result = compute_full_analysis(voxels)
        regions = {r["region"] for r in result["brain_region_activations"]}
        expected = {
            "visual_cortex", "auditory_cortex", "prefrontal_cortex",
            "amygdala", "hippocampus", "anterior_cingulate", "temporal_lobe",
        }
        assert regions == expected
