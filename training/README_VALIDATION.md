# Kudbee LoRA Adapter Validation System

Complete validation framework for testing trained Mistral 7B LoRA adapters against HERMES team specifications.

## Quick Start

```bash
# Validate adapter after training
python validate_lora_adapter.py --adapter adapters/kudbee-lyrics

# Or use the quick-start script
./run_validation.sh adapters/kudbee-lyrics 10
```

This generates a `validation_report.json` with scores across all HERMES teams.

## What Gets Validated

### 1. Pattern Linguists (25% weight)
**Rhyme scheme correctness & metrical patterns**
- AABB, ABAB, XAXA, AAAA, ABBA rhyme schemes
- Phonetic rhyme verification (vs. visual similarity)
- Same-word detection (identical end words = fail)
- Free line validation (XAXA X lines must NOT rhyme)

Example scores:
- ✅ Valid AABB with all proper rhymes: **9.5/10**
- ⚠️ One missed rhyme in second couplet: **6.2/10**
- ❌ Repeated end words: **2.0/10**

### 2. Phonetic Embeddors (15% weight)
**Phonetic quality & rhyme family coherence**
- Rhyme family clustering (tight vs. loose phonetic matches)
- Multi-syllabic rhyme detection
- Phonetic distance validation
- Slant rhyme handling (near-rhymes vs. perfect rhymes)

Example scores:
- ✅ High-quality phonetic matches: **8.8/10**
- ⚠️ Some slant rhymes, mostly coherent: **7.5/10**
- ❌ Unverifiable pronunciations: **4.0/10**

### 3. Semantic Cartographers (20% weight)
**Thematic coherence & emotional arcs**
- Theme detection (love, loss, struggle, hope, anger)
- Emotional arc consistency (no jarring tonal shifts)
- Semantic drift detection
- Metaphor/imagery coherence

Example scores:
- ✅ Strong theme, consistent emotional arc: **8.5/10**
- ⚠️ Multiple themes, some emotional confusion: **7.2/10**
- ❌ No clear theme or contradictory tones: **3.1/10**

### 4. Values Stewards (25% weight)
**Brand voice & content policy**
- Banned word detection (34 overused clichés)
- Personal voice validation (first-person authenticity)
- Vivid imagery checking (sensory language)
- Alliteration & rhythmic qualities

Banned words include:
- "echo", "shadow", "fire", "flame", "phoenix", "symphony"
- "tapestry", "kaleidoscope", "wildfire", "haunting"
- "soldier of truth", "unraveling", "unwavering"

Example scores:
- ✅ Authentic, vivid, no banned words: **9.2/10**
- ⚠️ Generic but no violations: **7.8/10**
- ❌ Contains banned words: **0.0/10** (automatic fail)

### 5. Cross-Team Coherence (15% weight)
**Overall structural integrity**
- Section structure (Verse, Hook, Bridge labels)
- Line length balance
- Text substance (minimum length/complexity)

Example scores:
- ✅ Well-structured with proper sections: **8.7/10**
- ⚠️ Missing section labels: **6.2/10**
- ❌ No clear sections: **2.1/10**

## Output Format

### Command Line Summary

```
====================================================================================
VALIDATION REPORT SUMMARY
====================================================================================
Adapter: /path/to/adapter/kudbee-lyrics
Samples: 10

Team Pass Rates:
  Pattern Linguists:       80.0%
  Phonetic Embeddors:      90.0%
  Semantic Cartographers:  85.0%
  Values Stewards:         100.0%

Overall Metrics:
  Average Score:  8.52/10
  Pass Rate (>=7): 85.0%

Report saved to: validation_report.json
```

### JSON Report Structure

```json
{
  "timestamp": "2026-07-04T...",
  "adapter_path": "/path/to/adapter",
  "total_samples": 10,
  "pattern_linguist_pass_rate": 80.0,
  "phonetic_embedder_pass_rate": 90.0,
  "semantic_cartographer_pass_rate": 85.0,
  "values_steward_pass_rate": 100.0,
  "average_score": 8.52,
  "pass_rate": 85.0,
  "team_metrics": {
    "pattern_linguists": {
      "pass_rate": 80.0,
      "avg_score": 8.24
    },
    "phonetic_embeddors": { ... },
    "semantic_cartographers": { ... },
    "values_stewards": { ... }
  },
  "sample_scores": [
    {
      "sample_id": 1,
      "rhyme_valid": true,
      "rhyme_score": 9.5,
      "theme_valid": true,
      "theme_score": 8.2,
      "phonetic_valid": true,
      "phonetic_score": 9.1,
      "banned_words_found": [],
      "values_score": 9.3,
      "coherence_score": 8.5,
      "overall_score": 8.92,
      "errors": []
    },
    // ... 9 more samples
  ],
  "errors": []
}
```

## Interpretation Guide

### Pass Rate Tiers

| Pass Rate | Interpretation | Action |
|-----------|---|---|
| ≥90% | Excellent | Production-ready |
| 80-89% | Good | Deploy with confidence |
| 70-79% | Fair | Monitor in production, plan improvements |
| 60-69% | Poor | Retrain before deployment |
| <60% | Critical | Investigate training data/config |

### Average Score Tiers

| Score | Tier | Notes |
|-------|------|-------|
| 9.0-10.0 | Gold | Exceptional quality |
| 8.0-8.9 | Silver | Production-quality |
| 7.0-7.9 | Bronze | Acceptable, needs tuning |
| 6.0-6.9 | Copper | Marginal, significant issues |
| <6.0 | Fail | Fundamental problems |

### Common Issues & Fixes

#### 🔴 Low Rhyme Scores (< 70%)

**Symptoms:**
- Many "lines don't rhyme" errors
- Repeated end words
- Unverifiable phonetic matches

**Root Causes:**
- Training data not filtered through `distill/validate.py`
- Insufficient examples of rhyme scheme constraints
- LoRA rank too low to learn complex patterns

**Fixes:**
1. Re-validate training data:
   ```bash
   python distill/validate.py training_data.jsonl
   ```
2. Increase LoRA configuration:
   ```python
   lora_rank = 32  # or higher
   lora_alpha = 64
   ```
3. Add explicit rhyme scheme examples to training prompt

---

#### 🟡 Low Phonetic Scores (70-75%)

**Symptoms:**
- "Unverifiable rhyme" messages
- Slang or brand-new words not in CMU dictionary
- Phonetic distance scores low for valid rhymes

**Root Causes:**
- Slang/colloquial vocabulary in training data
- CMU Pronouncing Dict doesn't cover domain-specific words
- Model learning shortcuts instead of true phonetics

**Fixes:**
1. Extend CMU dictionary with custom entries:
   ```python
   # In validate_lora_adapter.py, add to PHONEME_OVERRIDES
   PHONEME_OVERRIDES = {
       "drake": "D R EY K",
       "yay": "Y EY",
   }
   ```
2. Use training data with explicit phonetic alignment
3. Validate phonetic embeddings separately

---

#### 🟠 Low Semantic Scores (70-75%)

**Symptoms:**
- "No clear themes detected"
- "Abrupt emotional shift" errors
- Too many disparate themes in single lyric

**Root Causes:**
- Training data lacks thematic consistency
- Model hallucinating random emotional words
- Insufficient semantic supervision

**Fixes:**
1. Add theme labels to training examples:
   ```json
   {
     "theme": "love",
     "output": "[Verse]\nI love you...",
     "confidence": 0.95
   }
   ```
2. Use Semantic Cartographer findings from `docs/teams/semantic_cartographers.md`
3. Increase semantic embedding weight in training loss

---

#### 🔴 Banned Words Detected (Values = 0%)

**Symptoms:**
- "Contains banned words: [list]" in errors
- Values score = 0.0

**Root Causes:**
- Training data includes clichéd words
- Model learned to repeat common phrases
- Banned list not enforced during data creation

**Fixes:**
1. Filter training data:
   ```bash
   python -c "
   from distill.validate import find_banned
   with open('data.txt') as f:
       for line in f:
           if find_banned(line):
               print(f'BANNED: {line}')
   "
   ```
2. Remove clichéd examples from corpus
3. Add explicit negative examples (what NOT to generate)
4. Increase sampling diversity to avoid repeating patterns

---

#### 🟡 Low Coherence Scores (70-75%)

**Symptoms:**
- Missing section labels
- Line length imbalance
- No rhymed sections found

**Root Causes:**
- Output formatting inconsistent
- Model not learning section structure
- Training examples lack proper [Verse] / [Hook] tags

**Fixes:**
1. Ensure training data uses consistent section labels:
   ```
   [Verse]
   Line 1
   Line 2
   Line 3
   Line 4
   [Hook]
   ...
   ```
2. Add structured parsing examples
3. Increase max_tokens if sections are getting cut off

---

## Workflow: Iterative Improvement

### Phase 1: Baseline (Initial Training)

```bash
# Train adapter
python lora_train.py --output-dir adapters/v1

# Validate
python validate_lora_adapter.py --adapter adapters/v1 --samples 10
# Expected: ~70-75% pass rate, identifies problem areas
```

### Phase 2: Targeted Fixes (Address Failures)

1. **Identify failing team**: e.g., "Rhyme: 60%, Phonetic: 85%"
2. **Analyze error patterns** in `validation_report.json`
3. **Retrain with targeted data**:
   ```bash
   # If rhyme is failing, focus on rhyming data
   python lora_train.py \
     --training-focus rhyme \
     --output-dir adapters/v2
   ```
4. **Re-validate**:
   ```bash
   python validate_lora_adapter.py --adapter adapters/v2 --samples 10
   ```

### Phase 3: Scale (More Samples)

Once ≥80% pass rate on 10 samples:

```bash
# Validate with 20 samples for confidence
python validate_lora_adapter.py --adapter adapters/v2 --samples 20

# If ≥85%, ready for production
```

### Phase 4: Production Gate

Final check before deployment:

```bash
# 30 samples, strict quality bar
python validate_lora_adapter.py --adapter adapters/v2 --samples 30

# Gate requirements:
# - Average score: ≥ 8.0
# - Pass rate: ≥ 85%
# - Banned words: 0 incidents
# - All teams: ≥ 80% pass rate
```

## Files in This Directory

```
training/
├── validate_lora_adapter.py        # Main validation script
├── run_validation.sh               # Quick-start wrapper
├── VALIDATION_GUIDE.md             # Detailed technical guide
├── README_VALIDATION.md            # This file
├── example_validation_report.json  # Sample output
│
├── infer_adapter.py                # Load + generate with adapter
├── lora_train.py                   # LoRA training pipeline
├── prep_data.py                    # Data preparation
│
├── distill/
│   ├── validate.py                 # Training data validation
│   ├── generate.py                 # Generate training examples
│   ├── packs.py                    # Rhyme schemes & structures
│   └── run_pilot.py               # Pilot generation run
│
└── research/                       # Team research findings
    ├── raw_findings/
    │   ├── pattern_linguists.jsonl
    │   ├── phonetic_embeddors.jsonl
    │   ├── semantic_cartographers.jsonl
    │   └── values_stewards.jsonl
    └── vector_db/                  # Librarian embeddings
```

## Integration with HERMES Teams

### Pattern Linguists
- **Input**: `docs/teams/pattern_linguists.md` (rhyme scheme specs)
- **Uses**: SCHEME_GROUPS, SCHEME_FREE (from `distill/packs.py`)
- **Output**: rhyme_valid, rhyme_score per sample

### Phonetic Embeddors
- **Input**: `docs/teams/phonetic_embeddors.md` (phonetic constraints)
- **Uses**: CMU Pronouncing Dict, phonetic distance metrics
- **Output**: phonetic_valid, phonetic_score per sample

### Semantic Cartographers
- **Input**: `docs/teams/semantic_cartographers.md` (theme vocabulary)
- **Uses**: COMMON_THEMES dictionary, emotional arc patterns
- **Output**: theme_valid, theme_score, theme_found per sample

### Values Stewards
- **Input**: `docs/teams/values_stewards.md` (brand voice, policy)
- **Uses**: BANNED_WORDS list, brand voice heuristics
- **Output**: values_score, banned_words_found per sample

### Librarian
- **Feeds**: All validation reports → `training/research/raw_findings/`
- **Maintains**: Vector DB of findings for cross-team queries

## Advanced Usage

### Custom Test Prompts

Edit `TEST_PROMPTS` in `validate_lora_adapter.py`:

```python
TEST_PROMPTS = [
    "Write a Drake-style verse with internal rhymes",
    "Create a Kendrick Lamar political commentary hook",
    "Write a Taylor Swift confessional bridge",
]
```

### Adjusting Weights

Change team importance in `run_validation()`:

```python
overall_score = (
    rhyme_score * 0.35 +      # Increase if rhyming is critical
    phonetic_score * 0.10 +
    semantic_score * 0.15 +
    brand_score * 0.25 +
    coherence_score * 0.15
)
```

### Batch Validation

Validate multiple adapters:

```bash
for adapter in adapters/v*; do
  python validate_lora_adapter.py --adapter $adapter
done

# Summarize all reports
jq '.adapter_path, .average_score, .pass_rate' validation_*.json
```

### Parse & Visualize Results

Extract data for analysis:

```bash
# Export to CSV
jq -r '[.sample_scores[] | [.sample_id, .rhyme_score, .theme_score, .values_score, .overall_score]] | .[] | @csv' \
  validation_report.json > results.csv

# Visualize in Python
import pandas as pd
df = pd.read_csv('results.csv')
df.plot(x='sample_id', kind='line')
```

## Troubleshooting

### "ModuleNotFoundError: No module named 'peft'"

Install dependencies:
```bash
pip install torch transformers peft pronouncing nltk
```

### "CUDA out of memory"

Reduce batch size or use CPU:
```bash
# In validate_lora_adapter.py, set device_map
device_map = "cpu"  # or reduce max_tokens
```

### "No rhymed sections found"

Model isn't learning section structure. Check:
1. Training data has `[Verse]` / `[Hook]` tags
2. Output parsing in `extract_sections()` works
3. Generate manually: `python infer_adapter.py --prompt "Write a verse"`

### Validation takes >10 min for 10 samples

- GPU may not be loaded (check `nvidia-smi`)
- Base model too large; use 7B variant
- Reduce `max_tokens` in `generate_sample()`

## References

- **HERMES Charter**: `docs/teams/RESEARCH_PHASE_CHARTER.md`
- **Training Pipeline**: `lora_train.py`
- **Data Validation**: `distill/validate.py`
- **Team Specifications**:
  - `docs/teams/pattern_linguists.md`
  - `docs/teams/phonetic_embeddors.md`
  - `docs/teams/semantic_cartographers.md`
  - `docs/teams/values_stewards.md`

## Support

For issues or questions:
1. Check `VALIDATION_GUIDE.md` for detailed technical info
2. Review `example_validation_report.json` for expected output format
3. Run manual inference: `python infer_adapter.py` to debug generation
4. Inspect training data: `python distill/validate.py` to check data quality
