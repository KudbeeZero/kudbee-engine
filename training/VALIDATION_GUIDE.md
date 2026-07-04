# HERMES LoRA Adapter Validation Guide

## Overview

`validate_lora_adapter.py` is a comprehensive validation script that tests a trained Mistral 7B LoRA adapter against all HERMES team rules and constraints. It generates 10 sample lyrics and evaluates them across 5 independent research teams' specifications, producing a detailed `validation_report.json`.

## What It Validates

### 1. Pattern Linguists (Rhyme Scheme & Meter)
- **Rhyme Scheme Compliance**: Validates AABB, ABAB, XAXA, AAAA, and ABBA patterns
- **Phonetic Rhyming**: Uses CMU Pronouncing Dictionary to verify actual phonetic rhymes (not just visual similarity)
- **Same-Word Detection**: Rejects identical end words (e.g., "home/home" is not a rhyme)
- **Free Line Validation**: Ensures XAXA "free" lines don't accidentally rhyme with the A-group

**Scoring**: 0-10 based on rhyme validity and pattern adherence

### 2. Phonetic Embeddors (Phonetic Constraints)
- **Rhyme Family Coherence**: Checks that rhyming words belong to natural phonetic families
- **Phonetic Distance**: Validates tight phonetic matches for quality rhyming
- **Multi-Syllabic Rhymes**: Recognizes rhymes spanning multiple syllables (e.g., "butter/gutter")

**Scoring**: 0-10 based on phonetic quality and consistency

### 3. Semantic Cartographers (Theme & Coherence)
- **Theme Detection**: Identifies common themes (love, loss, struggle, hope, anger)
- **Semantic Coherence**: Detects abrupt emotional/tonal shifts
- **Emotional Consistency**: Ensures positive/negative sentiment doesn't whipsaw across sections
- **Theme Diversity**: Validates that themes cluster naturally (not too many disparate concepts)

**Scoring**: 0-10 based on thematic consistency and emotional arc

### 4. Values Stewards (Brand Voice & Policy)
- **Banned Word Detection**: Scans against curated list of overused/clichéd words (e.g., "echo", "shadow", "phoenix")
- **Personal Voice**: Checks for authentic first-person narrative (personal pronouns)
- **Vivid Imagery**: Validates presence of sensory language (see, hear, feel, light, color, sound)
- **Alliteration Detection**: Recognizes rhythmic qualities through consonant repetition

**Scoring**: 0-10 based on brand authenticity; 0 if any banned words found

### 5. Cross-Team Coherence
- **Section Structure**: Validates proper labeling and section count (Verse, Hook, Bridge)
- **Line Consistency**: Checks that line lengths are relatively balanced
- **Text Substance**: Ensures generated output has adequate length/complexity

**Scoring**: 0-10 based on overall structural coherence

## Output Format

### Sample Score Entry

```json
{
  "sample_id": 1,
  "rhyme_valid": true,
  "rhyme_scheme": "AABB",
  "rhyme_score": 9.5,
  "theme_valid": true,
  "theme_found": "love",
  "theme_score": 8.2,
  "phonetic_valid": true,
  "phonetic_score": 8.8,
  "banned_words_found": [],
  "values_score": 9.1,
  "coherence_score": 8.4,
  "overall_score": 8.8,
  "errors": []
}
```

### Summary Report

```json
{
  "timestamp": "2026-07-04T...",
  "adapter_path": "/path/to/adapter",
  "base_model": "Qwen/Qwen2.5-14B-Instruct",
  "total_samples": 10,
  "pattern_linguist_pass_rate": 80.0,
  "phonetic_embedder_pass_rate": 90.0,
  "semantic_cartographer_pass_rate": 85.0,
  "values_steward_pass_rate": 100.0,
  "average_score": 8.5,
  "pass_rate": 85.0,
  "team_metrics": {
    "pattern_linguists": {
      "pass_rate": 80.0,
      "avg_score": 8.2
    },
    "phonetic_embeddors": {
      "pass_rate": 90.0,
      "avg_score": 8.6
    },
    "semantic_cartographers": {
      "pass_rate": 85.0,
      "avg_score": 8.1
    },
    "values_stewards": {
      "pass_rate": 100.0,
      "avg_score": 8.9,
      "banned_words_incidents": 0
    }
  },
  "sample_scores": [/* 10 samples */],
  "errors": []
}
```

## Usage

### Basic Usage

```bash
python validate_lora_adapter.py \
  --adapter /path/to/adapter \
  --output validation_report.json
```

### With Custom Parameters

```bash
python validate_lora_adapter.py \
  --adapter adapters/kudbee-lyrics \
  --base Qwen/Qwen2.5-14B-Instruct \
  --samples 20 \
  --output my_validation_report.json
```

### Arguments

| Argument | Default | Description |
|----------|---------|-------------|
| `--adapter` | Required | Path to trained LoRA adapter directory |
| `--base` | `Qwen/Qwen2.5-14B-Instruct` | Base model name from HuggingFace |
| `--output` | `validation_report.json` | Path to output JSON report |
| `--samples` | `10` | Number of test samples to generate |

## Interpretation Guide

### Pass Rates

- **90-100%**: Excellent — adapter meets team specifications
- **80-89%**: Good — minor issues, likely fixable
- **70-79%**: Fair — noticeable gaps, requires investigation
- **Below 70%**: Concerning — fundamental issues with training or data

### Average Scores

- **8.5+**: Strong performance
- **7.0-8.4**: Acceptable, but room for improvement
- **6.0-6.9**: Marginal, needs work
- **Below 6.0**: Failing — requires retraining

### Common Issues & Fixes

#### Low Rhyme Scores
- **Cause**: Model not learning rhyme scheme constraints
- **Fix**: 
  - Increase training samples with explicit rhyme scheme labels
  - Verify training data validation (see `distill/validate.py`)
  - Increase LoRA rank or learning rate

#### High Phonetic Errors
- **Cause**: Slang/novel words not in CMU dictionary
- **Fix**:
  - Expand CMU dictionary with domain-specific words
  - Use slant rhymes (near-rhymes) explicitly in training
  - Validate phonetic embeddings against actual pronunciations

#### Low Theme Scores
- **Cause**: Model generating incoherent or theme-wandering lyrics
- **Fix**:
  - Increase semantic supervision in training data
  - Add explicit theme labels to training examples
  - Use Semantic Cartographer findings to guide training

#### Banned Word Incidents
- **Cause**: Overused clichés in training data
- **Fix**:
  - Filter training data through `distill/validate.py` banned-word check
  - Penalize or remove high-frequency clichés from training corpus
  - Use negative examples to teach the model what to avoid

## Technical Details

### Test Prompts

The script uses 10 diverse test prompts covering different themes and styles:

```python
TEST_PROMPTS = [
    "Write a verse about late-night city lights. Use AABB rhyme scheme.",
    "Create a hook about summer love. Make it memorable and catchy.",
    "Write a bridge expressing resilience through struggle.",
    # ... 7 more
]
```

### Scoring Weights

Final overall score is computed as:
```
overall_score = (
    rhyme_score * 0.25 +           # 25% — Pattern Linguists
    phonetic_score * 0.15 +        # 15% — Phonetic Embeddors
    semantic_score * 0.20 +        # 20% — Semantic Cartographers
    brand_score * 0.25 +           # 25% — Values Stewards
    coherence_score * 0.15         # 15% — Cross-team Coherence
)
```

**Pass Threshold**: ≥ 7.0 / 10.0

### Dependencies

```
torch
transformers
peft
pronouncing (optional, for phonetic validation)
nltk (optional, for sentence tokenization)
```

If `pronouncing` is not available, phonetic scoring is reduced (score = 5.0, no detailed rhyme validation).

## Workflow Integration

### 1. Post-Training Validation

After running `lora_train.py`, validate the adapter:

```bash
python validate_lora_adapter.py \
  --adapter adapters/kudbee-lyrics-v2 \
  --samples 10
```

### 2. Iterative Improvement

If scores are below target:
1. Analyze `validation_report.json` for which teams are failing
2. Use failures to identify training data gaps
3. Retrain with corrected data or higher LoRA rank
4. Re-validate to confirm improvement

### 3. Before Production Deployment

Run validation with 20+ samples before pushing to production:

```bash
python validate_lora_adapter.py \
  --adapter adapters/kudbee-lyrics-final \
  --samples 20 \
  --output validation_production_gate.json
```

**Gate**: Require ≥ 85% pass rate and ≥ 8.0 average score.

## Extension Points

### Adding Custom Validators

Each team validator is a separate class. Add new teams by:

```python
class MyTeamValidator:
    @staticmethod
    def validate_something(text: str) -> Tuple[bool, float, str]:
        """
        Returns (is_valid, score 0-10, reason_string).
        """
        pass

# In run_validation():
my_score = MyTeamValidator.validate_something(lyric_text)
overall_score += my_score * weight
```

### Custom Test Prompts

Edit `TEST_PROMPTS` to include domain-specific or style-specific prompts:

```python
TEST_PROMPTS = [
    "Write a verse in Drake's storytelling style",
    "Create a hook with internal rhymes (Nicki Minaj style)",
    # ...
]
```

### Adjusting Scoring Weights

Modify weights in `run_validation()` to prioritize certain teams:

```python
overall_score = (
    rhyme_score * 0.35 +      # Increase to 35% if rhyming is critical
    phonetic_score * 0.10 +
    semantic_score * 0.15 +
    brand_score * 0.25 +
    coherence_score * 0.15
)
```

## Troubleshooting

### "No pronounced found for word"

This warning appears when a generated word isn't in the CMU Pronouncing Dictionary. It's safe to ignore unless it's frequent, which suggests:
- Model is hallucinating non-words
- Training data includes rare/slang terms not in CMU dict

### Memory Issues

If you hit OOM during generation:
- Reduce `--samples` to 5
- Use smaller base model (7B instead of 14B)
- Enable gradient checkpointing (edit `infer_adapter.py`)

### Slow Generation

If validation takes >10 minutes for 10 samples:
- Verify GPU is in use (check `nvidia-smi`)
- Reduce `max_tokens` in `generate_sample()` (default 300)
- Use `--samples 5` for quick tests

## References

- **Pattern Linguists**: `/docs/teams/pattern_linguists.md`
- **Phonetic Embeddors**: `/docs/teams/phonetic_embeddors.md`
- **Semantic Cartographers**: `/docs/teams/semantic_cartographers.md`
- **Values Stewards**: `/docs/teams/values_stewards.md`
- **Training Data Validation**: `distill/validate.py`
- **Inference**: `infer_adapter.py`

## See Also

- `lora_train.py` — Training pipeline
- `distill/validate.py` — Training data validation (rhyme + banned words)
- `distill/generate.py` — Generation pipeline for training data creation
- `distill/packs.py` — Rhyme scheme & structure definitions
