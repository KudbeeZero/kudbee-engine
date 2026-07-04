# Model Validation Guide — `model_validation.py`

## Overview

`model_validation.py` is a comprehensive validation framework that tests a trained Mistral 7B LoRA adapter against **HERMES quality standards** from all 8 research teams. It generates 10 diverse lyric samples and evaluates each against team-specific rules, producing a detailed JSON report with pass/fail metrics and actionable recommendations.

**Key feature**: Validates not just the model's output, but its adherence to HERMES principles — rhyme craft, emotional coherence, phonetic quality, brand values, and narrative integrity.

---

## Quick Start

### Basic Usage

```bash
# Validate a trained adapter
python model_validation.py \
    --adapter /path/to/adapter/checkpoint \
    --base-model Qwen/Qwen2.5-14B-Instruct \
    --output validation_report.json

# With CPU (slower, but no GPU needed)
python model_validation.py \
    --adapter ./adapters/kudbee-v1 \
    --device cpu \
    --output my_report.json
```

### Exit Codes

| Code | Meaning | Action |
|------|---------|--------|
| 0 | Success | Report generated; review recommendations |
| 1 | Argument/file error | Check adapter path and arguments |
| 2 | Model/GPU error | Check CUDA, memory, or model availability |
| 3 | Validation failed | Scores too low; review report recommendations |

---

## What It Validates

The script validates generated lyrics across **5 major HERMES dimensions**, each corresponding to a research team:

### 1. **Pattern Linguists** — Rhyme Scheme & Meter
- ✓ Detects rhyme schemes: AABB, ABAB, ABBA, AAAA, ABCD, ABCA, AABC, XAXA
- ✓ Validates phonetic rhyming (not just visual similarity)
- ✓ Rejects same-word "rhymes" (e.g., "home/home")
- ✓ Penalizes inconsistent line structure

**Output**: `rhyme_valid`, `rhyme_scheme`, `rhyme_score` (0-10)

### 2. **Semantic Cartographers** — Theme & Emotional Coherence
- ✓ Identifies themes: dishonesty, exhaustion, paranoia, introspection, identity, friendship, struggle, hope, loss, love
- ✓ Detects theme markers in text
- ✓ Validates emotional consistency across sections
- ✓ Checks for abrupt tone shifts

**Output**: `theme_valid`, `theme_found`, `theme_score` (0-10)

### 3. **Phonetic Embeddors** — Phonetic Quality
- ✓ Analyzes phonetic endings using CMU Pronouncing Dictionary
- ✓ Validates phoneme coherence (no jarring phonetic clashes)
- ✓ Recognizes multi-syllabic rhymes
- ✓ Scores based on acoustic signature consistency

**Output**: `phonetic_valid`, `phonetic_score` (0-10)

### 4. **Values Steward** — Brand Voice & Policy
- ✓ Scans for banned/overused words (echo, shadow, phoenix, etc.)
- ✓ Validates authentic first-person narrative (personal pronouns)
- ✓ Checks for vivid imagery (sensory language)
- ✓ Detects alliteration and rhythmic qualities

**Output**: `values_score` (0-10), `banned_words_found` (list)

### 5. **Librarian** — Cross-Team Coherence
- ✓ Validates section structure ([Verse], [Hook], [Bridge])
- ✓ Checks line length consistency
- ✓ Ensures text substance (minimum word count)
- ✓ Verifies structural labeling

**Output**: `coherence_score` (0-10)

---

## Output Format

### JSON Report Structure

```json
{
  "timestamp": "2026-07-04T12:34:56.789000",
  "adapter_path": "/path/to/adapter",
  "base_model": "Qwen/Qwen2.5-14B-Instruct",
  "total_samples": 10,
  
  "pattern_linguist_pass_rate": 85.0,
  "semantic_cartographer_pass_rate": 90.0,
  "phonetic_embedder_pass_rate": 80.0,
  "values_steward_pass_rate": 95.0,
  
  "average_score": 8.67,
  "overall_pass_rate": 88.0,
  
  "team_metrics": {
    "pattern_linguists": {
      "pass_rate": 85.0,
      "avg_score": 8.42
    },
    "semantic_cartographers": {
      "pass_rate": 90.0,
      "avg_score": 8.91
    },
    "phonetic_embeddors": {
      "pass_rate": 80.0,
      "avg_score": 8.15
    },
    "values_stewards": {
      "pass_rate": 95.0,
      "avg_score": 8.88,
      "banned_words_incidents": 1
    }
  },
  
  "sample_scores": [
    {
      "sample_id": 1,
      "prompt": "Write a verse about leaving a small town...",
      "rhyme_valid": true,
      "rhyme_scheme": "AABB",
      "rhyme_score": 9.2,
      "rhyme_errors": [],
      
      "theme_valid": true,
      "theme_found": "love",
      "theme_score": 8.5,
      
      "phonetic_valid": true,
      "phonetic_score": 8.8,
      
      "values_score": 9.1,
      "banned_words_found": [],
      "coherence_score": 8.6,
      
      "overall_score": 8.84,
      "pass_status": true,
      
      "line_analyses": [
        {
          "line_number": 1,
          "text": "Grew up off Route 9 by the tire shop sign",
          "theme_markers": ["struggle"],
          "issues": []
        },
        ...
      ]
    },
    ...
  ],
  
  "recommendations": [
    "Pattern Linguist: Improve rhyme scheme consistency...",
    ...
  ],
  
  "errors": []
}
```

### Scoring Breakdown

**Overall Score** = Weighted average of 5 team scores:
- Pattern Linguists (Rhyme):        20%
- Semantic Cartographers (Theme):   20%
- Phonetic Embeddors:               20%
- Values Steward:                   25%
- Librarian (Coherence):            15%

**Pass Threshold**: ≥ 7.0/10 per sample; ≥ 85% overall pass rate for "validation passed"

---

## Common Workflows

### 1. Post-Training Validation

After training your LoRA adapter:

```bash
# Train the adapter
python lora_train.py --output-dir ./adapters/kudbee-v1

# Immediately validate
python model_validation.py \
    --adapter ./adapters/kudbee-v1 \
    --output validation_kudbee_v1.json

# Review the report
cat validation_kudbee_v1.json | jq '.team_metrics'
```

### 2. Comparing Multiple Adapters

```bash
# Validate multiple versions
for adapter in ./adapters/v1 ./adapters/v2 ./adapters/v3; do
    python model_validation.py \
        --adapter "$adapter" \
        --output "${adapter}/validation_report.json"
done

# Compare average scores
jq '.average_score' ./adapters/*/validation_report.json
```

### 3. Integration Testing (CI/CD)

```bash
# In your training pipeline
python model_validation.py \
    --adapter "$ADAPTER_PATH" \
    --output validation_report.json

# Exit code 3 = fail the build
if [ $? -eq 3 ]; then
    echo "Validation failed; model does not meet quality threshold"
    exit 1
fi
```

### 4. Debugging Low Scores

If a team has a low pass rate, check the report:

```bash
# Pattern Linguists low → check rhyme patterns
jq '.sample_scores[] | select(.rhyme_valid == false)' validation_report.json

# Values Steward low → check banned words
jq '.sample_scores[] | .banned_words_found' validation_report.json

# Semantic Cartographers low → check themes
jq '.sample_scores[] | select(.theme_score < 7) | .theme_found' validation_report.json
```

---

## Requirements & Dependencies

### Python Packages

```bash
torch>=2.0
transformers>=4.35.0
peft>=0.7.0
pronouncing  # Optional; improves rhyme validation
nltk         # Optional; for sentence tokenization
```

### Install

```bash
pip install torch transformers peft pronouncing nltk

# Alternatively, use the repo's setup
cd hermes-lyric-server
pip install -r requirements.txt
```

### Hardware

- **GPU (CUDA)**: 40GB+ VRAM (Qwen2.5-14B loads ~29GB per worker; dual-worker setup)
- **CPU**: Works but ~5-10x slower
- **Storage**: ~10GB for base model + adapter

### HERMES Bootstrap Data

The script loads validation rules from HERMES agent memory:
- `/.../.claude/agents/agent-pattern-linguist/memory/patterns-bootstrap.jsonl`
- `/.../.claude/agents/agent-semantic-cartographer/memory/themes-bootstrap.jsonl`
- `/.../.claude/agents/agent-phonetic-embedder/memory/phonemes-bootstrap.jsonl`
- `/.../.claude/agents/agent-values-steward/memory/values-bootstrap.jsonl`

If any are missing, the script continues with fallback rules.

---

## Command-Line Reference

### Required Arguments

```
--adapter PATH
  Path to trained LoRA adapter checkpoint (e.g., ./adapters/kudbee-v1)
  Must exist; typically output from lora_train.py
```

### Optional Arguments

```
--base-model NAME
  Base model name or path (default: Qwen/Qwen2.5-14B-Instruct)
  Supports Hugging Face model IDs and local paths

--output FILE
  Output file for validation report (default: validation_report.json)
  Will be created if it doesn't exist; parent directories created as needed

--device {cuda,cpu}
  Compute device (default: cuda)
  Falls back to cpu if CUDA unavailable
```

### Examples

```bash
# Minimal (uses defaults)
python model_validation.py --adapter ./adapters/latest

# Full specification
python model_validation.py \
    --adapter /mnt/models/kudbee-v2 \
    --base-model Qwen/Qwen2.5-14B-Instruct \
    --output ./reports/validation_v2.json \
    --device cuda

# For testing/debugging on CPU
python model_validation.py \
    --adapter ./adapters/test \
    --device cpu \
    --output test_report.json
```

---

## Interpreting Results

### Green Flags

| Metric | Target | Interpretation |
|--------|--------|-----------------|
| `average_score` | ≥ 8.5 | Model is high-quality |
| `overall_pass_rate` | ≥ 90% | Consistent quality across samples |
| `pattern_linguist_pass_rate` | ≥ 85% | Rhyme scheme mastery |
| `values_steward_pass_rate` | 100% | No banned words, authentic voice |
| `phonetic_embedder_pass_rate` | ≥ 80% | Good phonetic consistency |

### Red Flags & Fixes

| Issue | Cause | Fix |
|-------|-------|-----|
| Low rhyme scores | Poor rhyme pattern learning | Re-train with rhyme-annotated data; increase LoRA rank |
| High banned words | Model defaults to clichés | Add banned-word filter to training data; use instruction-tuning |
| Low theme coherence | Weak semantic understanding | Review training data; ensure clear emotional arcs per sample |
| Inconsistent line lengths | Poor structure modeling | Add section-tag annotations to training data |
| Low overall score | Fundamental model mismatch | Check base model compatibility; adjust gen hyperparams (temperature) |

---

## Integration with Training Pipeline

### Typical Workflow

```bash
# 1. Prepare data
python prep_data.py --input lyrics.jsonl --output training_data.jsonl

# 2. Train LoRA adapter
python lora_train.py \
    --train-file training_data.jsonl \
    --output-dir ./adapters/kudbee-v1 \
    --num-train-epochs 3 \
    --lora-rank 16

# 3. Validate immediately (this script)
python model_validation.py \
    --adapter ./adapters/kudbee-v1 \
    --output validation_kudbee_v1.json

# 4. Review report
cat validation_kudbee_v1.json | jq '.recommendations'

# 5. If validation fails, iterate:
#    - Refine training data
#    - Adjust hyperparams
#    - Retrain and re-validate
```

### Integration with `run_validation.sh`

The existing `run_validation.sh` script may call `validate_lora_adapter.py` (the older version). To use `model_validation.py` instead:

```bash
# Update run_validation.sh or create a new wrapper
python model_validation.py \
    --adapter "$ADAPTER_PATH" \
    --output validation_report.json
```

---

## Troubleshooting

### "ModuleNotFoundError: No module named 'peft'"

```bash
pip install peft
```

### "CUDA out of memory" during generation

- Reduce `max_length` in `generate_lyric()` (currently 256)
- Use `--device cpu` (slower but uses RAM instead)
- Ensure no other GPU processes are running

### Bootstrap files not found

```bash
# The script will warn but continue with fallback rules
# If you want full validation, ensure HERMES agents ran
# Check .claude/agents/ directory structure
```

### Very low scores on all samples

**Likely cause**: Adapter is not properly trained or incompatible with base model.

**Check**:
1. Adapter path exists and contains `adapter_config.json` + weight files
2. Base model name matches what was used during training
3. Training data was loaded correctly (check `train_lora.py` logs)

**Fix**: Re-run training with validated data:
```bash
python prep_data.py --validate
python lora_train.py --train-file validated_data.jsonl
```

---

## Advanced Customization

### Adjusting Scoring Weights

Edit the `calculate_overall_score()` function:

```python
weights = {
    "rhyme": 0.25,      # Increase if rhyme is critical
    "theme": 0.20,
    "phonetic": 0.15,
    "values": 0.30,     # Increase to penalize banned words more
    "coherence": 0.10,
}
```

### Adding Custom Themes

Edit `COMMON_THEMES` dict:

```python
COMMON_THEMES = {
    "heartbreak": ["heart", "broken", "hurt", "alone"],
    "rebellion": ["rebel", "fight", "defy", "break free"],
    ...
}
```

### Adjusting Banned Words

Edit `BANNED_WORDS` list:

```python
BANNED_WORDS = [
    "echo", "shadow",  # Remove these if you want to allow them
    "my_new_banned_word",
    ...
]
```

### Changing Pass Threshold

Edit `PASS_THRESHOLD`:

```python
PASS_THRESHOLD = 7.5  # Higher = stricter, lower = more permissive
```

---

## Performance Notes

- **Per-sample generation**: ~30-60 seconds on CUDA, ~2-3 min on CPU (depends on model)
- **Total validation time**: ~5-10 minutes for 10 samples on CUDA
- **Memory**: Peak ~60GB VRAM for Qwen2.5-14B + LoRA
- **Report file size**: ~50-100KB JSON

---

## FAQ

**Q: Can I validate without the bootstrap data?**  
A: Yes, the script uses fallback rules. Bootstrap data just adds more context.

**Q: Does validation modify the adapter?**  
A: No, it's read-only. The adapter is loaded in eval mode.

**Q: Can I use a different base model?**  
A: Yes, with `--base-model` flag. But the adapter must have been trained on that model.

**Q: How do I use the report for model improvement?**  
A: Check the `recommendations` field. It identifies the weakest team and suggests fixes.

**Q: Can I parallelize validation across multiple adapters?**  
A: Yes, run multiple instances with different `--adapter` and `--output` paths. Each uses its own GPU if available.

---

## License & Attribution

Part of the HERMES lyric generation system. Uses Qwen2.5, PEFT, and Transformers libraries.

See `/teamspace/studios/this_studio/hermes-lyric-server/README.md` for full project context.

---

**Last Updated**: 2026-07-04  
**Maintained By**: Kudbee Training Pipeline  
**Status**: Production-Ready
