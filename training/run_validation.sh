#!/bin/bash
# Quick-start script for LoRA adapter validation
#
# Usage:
#   ./run_validation.sh                    # Validate default adapter
#   ./run_validation.sh adapters/my-lora   # Validate specific adapter
#   ./run_validation.sh adapters/my-lora 20 # With 20 samples

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ADAPTER_PATH="${1:-.}"
NUM_SAMPLES="${2:-10}"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
OUTPUT_FILE="validation_report_${TIMESTAMP}.json"

echo "======================================================================"
echo "HERMES LoRA Adapter Validation"
echo "======================================================================"
echo "Adapter:       $ADAPTER_PATH"
echo "Samples:       $NUM_SAMPLES"
echo "Output:        $OUTPUT_FILE"
echo "======================================================================"
echo ""

cd "$SCRIPT_DIR"

# Check if adapter exists
if [ ! -d "$ADAPTER_PATH" ]; then
    echo "Error: Adapter path not found: $ADAPTER_PATH"
    echo "Usage: ./run_validation.sh <adapter_path> [num_samples]"
    exit 1
fi

# Run validation
python3 validate_lora_adapter.py \
    --adapter "$ADAPTER_PATH" \
    --samples "$NUM_SAMPLES" \
    --output "$OUTPUT_FILE"

echo ""
echo "======================================================================"
echo "Validation complete! Report saved to: $OUTPUT_FILE"
echo "======================================================================"
echo ""
echo "View report:"
echo "  cat $OUTPUT_FILE"
echo ""
echo "Extract summary:"
echo "  jq '.average_score, .pass_rate, .pattern_linguist_pass_rate' $OUTPUT_FILE"
echo ""
