"""Tests for brain model and region mapping."""

import numpy as np
import pytest

from app.brain.mock_model import MockModel
from app.brain.recommendations import generate_recommendations
from app.brain.regions import BRAIN_REGIONS, get_all_region_activations, get_region_summary


class TestMockModel:
    @pytest.mark.asyncio
    async def test_predict_shape_with_visual(self):
        model = MockModel()
        visual = np.random.randint(0, 255, (30, 224, 224, 3), dtype=np.uint8)
        result = await model.predict(visual_input=visual)
        assert result.shape == (30, 70_000)
        assert result.dtype == np.float32

    @pytest.mark.asyncio
    async def test_predict_shape_with_audio(self):
        model = MockModel()
        audio = np.random.rand(50, 128).astype(np.float32)
        result = await model.predict(audio_input=audio)
        assert result.shape == (50, 70_000)

    @pytest.mark.asyncio
    async def test_predict_shape_with_text(self):
        model = MockModel()
        tokens = list(range(100))
        result = await model.predict(text_input=tokens)
        assert result.shape[1] == 70_000
        assert result.shape[0] >= 10

    @pytest.mark.asyncio
    async def test_predict_default_no_input(self):
        model = MockModel()
        result = await model.predict()
        assert result.shape == (60, 70_000)

    @pytest.mark.asyncio
    async def test_values_in_valid_range(self):
        model = MockModel()
        result = await model.predict()
        assert np.all(result >= 0.0)
        assert np.all(result <= 1.0)

    def test_supported_modalities(self):
        model = MockModel()
        assert set(model.supported_modalities()) == {"visual", "audio", "text"}


class TestRegionMapping:
    def test_regions_cover_all_voxels(self):
        """Verify brain regions cover the full 0-70000 voxel range without gaps."""
        covered = set()
        for start, end in BRAIN_REGIONS.values():
            covered.update(range(start, end))
        assert len(covered) == 70_000
        assert min(covered) == 0
        assert max(covered) == 69_999

    def test_get_all_region_activations(self):
        voxels = np.random.rand(20, 70_000).astype(np.float32)
        activations = get_all_region_activations(voxels)
        assert len(activations) == 7
        for name, values in activations.items():
            assert values.shape == (20,)

    def test_get_region_summary(self):
        voxels = np.random.rand(20, 70_000).astype(np.float32)
        summary = get_region_summary(voxels)
        assert len(summary) == 7
        for name, value in summary.items():
            assert 0 <= value <= 1


class TestRecommendations:
    def test_generates_recommendations(self):
        """Test that recommendations are generated for concerning patterns."""
        result = {
            "attention_curve": [80, 75, 70, 30, 25, 20, 18, 15, 12, 10, 8, 6, 5, 4, 3, 2],
            "emotion_curve": [20, 22, 25, 20, 18, 15, 12, 10, 8, 6, 5, 4, 3, 2, 1, 0] * 2,
            "cognitive_load_curve": [90, 92, 88, 91, 93, 90, 88, 92, 91, 90, 89, 87, 86, 85, 84, 83],
            "memory_score": 20,
            "decision_score": 30,
        }
        recs = generate_recommendations(result)
        assert len(recs) > 0
        categories = {r["category"] for r in recs}
        assert "decision" in categories  # low decision score

    def test_no_recommendations_for_good_content(self):
        """Healthy metrics should produce fewer recommendations."""
        result = {
            "attention_curve": [70, 72, 75, 73, 71, 74, 76, 78, 80, 82, 85, 83, 81, 79, 77, 75] * 3,
            "emotion_curve": [60, 62, 65, 68, 70, 72, 75, 78, 80, 75, 70, 65, 60, 58, 55, 53] * 3,
            "cognitive_load_curve": [50, 52, 55, 53, 51, 54, 56, 58, 55, 52, 50, 48, 46, 45, 44, 43] * 3,
            "memory_score": 70,
            "decision_score": 75,
        }
        recs = generate_recommendations(result)
        critical = [r for r in recs if r["severity"] == "critical"]
        assert len(critical) == 0
