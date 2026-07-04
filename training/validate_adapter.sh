#!/bin/bash
# Convenience script to run model validation on a trained LoRA adapter
# Usage: ./validate_adapter.sh /path/to/adapter [output_file]

set -e

ADAPTER_PATH="${1:-.}"
OUTPUT_FILE="${2:-validation_report.json}"

if [ ! -d "$ADAPTER_PATH" ]; then
    echo "Error: Adapter path does not exist: $ADAPTER_PATH" >&2
    exit 1
fi

if [ ! -f "$ADAPTER_PATH/adapter_config.json" ]; then
    echo "Error: No adapter_config.json found in $ADAPTER_PATH" >&2
    echo "       Make sure you point to the LoRA adapter directory" >&2
    exit 1
fi

echo "=========================================="
echo "Model Validation"
echo "=========================================="
echo "Adapter:  $ADAPTER_PATH"
echo "Output:   $OUTPUT_FILE"
echo ""

python3 model_validation.py \
    --adapter "$ADAPTER_PATH" \
    --base-model Qwen/Qwen2.5-14B-Instruct \
    --output "$OUTPUT_FILE" \
    --device cuda

EXIT_CODE=$?

if [ $EXIT_CODE -eq 0 ]; then
    echo ""
    echo "✓ Validation complete. Results saved to: $OUTPUT_FILE"
    echo ""
    echo "Quick summary:"
    jq '.team_metrics' "$OUTPUT_FILE"
else
    echo ""
    echo "✗ Validation failed or encountered an error (exit code: $EXIT_CODE)"
fi

exit $EXIT_CODE
