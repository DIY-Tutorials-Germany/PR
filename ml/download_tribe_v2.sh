#!/usr/bin/env bash
# Download TRIBE v2 weights from HuggingFace
# License: CC BY-NC (Non-Commercial)
# Source: https://huggingface.co/facebook/tribev2

set -euo pipefail

WEIGHTS_DIR="$(dirname "$0")/tribe_v2/weights"
mkdir -p "$WEIGHTS_DIR"

echo "=== TRIBE v2 Weight Download ==="
echo ""
echo "IMPORTANT: TRIBE v2 is licensed under CC BY-NC."
echo "It may only be used for non-commercial/research purposes."
echo ""
echo "To download, you need:"
echo "  1. A HuggingFace account"
echo "  2. Accepted the model license at https://huggingface.co/facebook/tribev2"
echo "  3. huggingface-cli installed (pip install huggingface_hub)"
echo ""
echo "Downloading to: $WEIGHTS_DIR"
echo ""

# Uncomment when model is available:
# huggingface-cli download facebook/tribev2 --local-dir "$WEIGHTS_DIR"

echo "NOTE: Automatic download is currently a placeholder."
echo "Please download weights manually from HuggingFace."
echo "Place files in: $WEIGHTS_DIR"
