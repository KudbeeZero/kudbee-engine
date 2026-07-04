#!/bin/bash
# Run the Kudbee LoRA Training Data Pipeline
#
# This script converts HERMES brain files + 8 research teams' findings into
# 500+ LoRA training examples in JSONL format, ready for fine-tuning.
#
# Usage:
#   ./run_training_pipeline.sh [--min-confidence 0.75]

set -e

# Resolve absolute paths
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
STUDIO_ROOT="$(cd "${PROJECT_ROOT}/.." && pwd)"

# Paths
HERMES_PATH="${STUDIO_ROOT}/kudbee-music-reference"
AGENTS_PATH="${STUDIO_ROOT}/.claude/agents"
SAMPLES_FILE="${SCRIPT_DIR}/data/lyrics.sample.jsonl"
OUTPUT_JSONL="${SCRIPT_DIR}/data/training_data.jsonl"
OUTPUT_REPORT="${SCRIPT_DIR}/data/training_report.json"

# Parse arguments
MIN_CONFIDENCE=0.75
while [[ $# -gt 0 ]]; do
    case $1 in
        --min-confidence)
            MIN_CONFIDENCE="$2"
            shift 2
            ;;
        *)
            echo "Unknown option: $1"
            exit 1
            ;;
    esac
done

echo "=========================================="
echo "Kudbee LoRA Training Data Pipeline"
echo "=========================================="
echo ""
echo "Paths:"
echo "  HERMES:       $HERMES_PATH"
echo "  AGENTS:       $AGENTS_PATH"
echo "  SAMPLES:      $SAMPLES_FILE"
echo "  OUTPUT:       $OUTPUT_JSONL"
echo "  REPORT:       $OUTPUT_REPORT"
echo "  MIN CONF:     $MIN_CONFIDENCE"
echo ""

# Verify paths
if [ ! -d "$HERMES_PATH" ]; then
    echo "ERROR: HERMES path not found: $HERMES_PATH"
    exit 1
fi

if [ ! -d "$AGENTS_PATH" ]; then
    echo "ERROR: AGENTS path not found: $AGENTS_PATH"
    exit 1
fi

if [ ! -f "$SAMPLES_FILE" ]; then
    echo "WARNING: Samples file not found: $SAMPLES_FILE"
    echo "         Pipeline will continue without sample augmentation"
fi

# Ensure data directory exists
mkdir -p "${SCRIPT_DIR}/data"

# Run pipeline
cd "$SCRIPT_DIR"
python3 training_data_pipeline.py \
    --hermes "$HERMES_PATH" \
    --agents "$AGENTS_PATH" \
    --samples "$SAMPLES_FILE" \
    --out "$OUTPUT_JSONL" \
    --report "$OUTPUT_REPORT" \
    --min-confidence "$MIN_CONFIDENCE"

echo ""
echo "=========================================="
echo "Pipeline Complete!"
echo "=========================================="

# Print summary
if [ -f "$OUTPUT_REPORT" ]; then
    echo ""
    echo "Report Summary:"
    python3 -c "
import json
with open('$OUTPUT_REPORT') as f:
    report = json.load(f)
    stats = report.get('statistics', {})
    print(f\"  Total examples:   {stats.get('total_examples', 0)}\")
    print(f\"  Valid examples:   {stats.get('valid_examples', 0)}\")
    print(f\"  Validity rate:    {stats.get('validity_rate', 0):.1%}\")
    print(f\"  Avg confidence:   {stats.get('avg_confidence', 0):.3f}\")
    print()
    print(f\"  Examples by team:\")
    for team, count in sorted(stats.get('examples_by_team', {}).items()):
        print(f\"    {team:30s} {count:4d}\")
"
fi

echo ""
echo "Files:"
echo "  Output JSONL:  $OUTPUT_JSONL"
echo "  Report:        $OUTPUT_REPORT"
echo "  Log:           training_examples.log"
echo ""
