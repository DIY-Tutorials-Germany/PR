# TRIBE v2 — Brain Foundation Model Integration

## Overview

Neurolytics uses Meta's TRIBE v2 (Tri-modal Brain Foundation Model) for predicting
neural responses to visual, auditory, and textual content.

**License:** TRIBE v2 is released under **CC BY-NC** (Creative Commons Attribution
Non-Commercial). This means it can be used for research and non-commercial purposes.
For commercial deployment, contact Meta for licensing or use an alternative model.

## Hardware Requirements

- GPU: NVIDIA A100 40GB+ (recommended) or H100
- RAM: 32GB+
- Storage: ~15GB for model weights

## Downloading Weights

```bash
# Option 1: Use the download script
./download_tribe_v2.sh

# Option 2: Manual download from HuggingFace
# Visit: https://huggingface.co/facebook/tribev2
# Download weights to: ml/tribe_v2/weights/
```

## Development Without GPU

Set `USE_MOCK_MODEL=true` in your `.env` file. The mock model generates
realistic synthetic voxel data based on input characteristics, suitable for
full pipeline testing and demo purposes.

## Architecture

```
Input (video/audio/text)
    |
    v
Preprocessing (frames, spectrogram, tokens)
    |
    v
BrainModel.predict() --> [T, 70000] voxel tensor
    |
    v
BrainInterpreter --> scores, timeline, peaks
    |
    v
RecommendationEngine --> actionable insights
```

The `BrainModel` abstract class (`backend/app/brain/base.py`) defines the
interface. Any model that can return a `[T, 70000]` voxel activation tensor
can be plugged in by implementing the `predict()` method.
