# Validation Checklist

Quick reference for running validation and interpreting results.

## Pre-Validation Setup

- [ ] LoRA adapter trained and saved
- [ ] Adapter path verified (e.g., `adapters/kudbee-lyrics/`)
- [ ] Dependencies installed:
  ```bash
  pip install torch transformers peft pronouncing nltk
  ```
- [ ] GPU available (check `nvidia-smi`)
- [ ] Read: `VALIDATION_GUIDE.md` (technical overview)
- [ ] Read: `README_VALIDATION.md` (workflow guide)

## Running Validation

### Quick Run (5 minutes)
```bash
python validate_lora_adapter.py --adapter adapters/kudbee-lyrics
```
- [ ] Script starts without errors
- [ ] Generates 10 samples (shows progress: [1/10], [2/10], etc.)
- [ ] Produces `validation_report.json`
- [ ] View summary in console output

### Full Run (10 minutes)
```bash
./run_validation.sh adapters/kudbee-lyrics 20
```
- [ ] Script wraps validation
- [ ] 20 samples generated
- [ ] Report timestamped: `validation_report_YYYYMMDD_HHMMSS.json`

### Production Gate (15 minutes)
```bash
python validate_lora_adapter.py --adapter adapters/kudbee-lyrics --samples 30 \
  --output validation_production_gate.json
```
- [ ] 30 samples generated
- [ ] Check gate requirements (see "Reading Results" below)

## Reading Results

### Quick Summary (Console Output)

Look for this section:
```
====================================================================================
VALIDATION REPORT SUMMARY
====================================================================================
Adapter: /path/to/adapter
Samples: 10

Team Pass Rates:
  Pattern Linguists:       80.0%
  Phonetic Embeddors:      90.0%
  Semantic Cartographers:  85.0%
  Values Stewards:         100.0%

Overall Metrics:
  Average Score:  8.52/10
  Pass Rate (>=7): 85.0%
```

**Checklist**:
- [ ] Pattern Linguists ≥ 80%? (if < 70%, see "Fixing Low Rhyme Scores")
- [ ] Phonetic Embeddors ≥ 80%? (if < 70%, see "Fixing Low Phonetic Scores")
- [ ] Semantic Cartographers ≥ 75%? (if < 70%, see "Fixing Low Semantic Scores")
- [ ] Values Stewards = 100%? (if < 100%, see "Fixing Banned Words")
- [ ] Average Score ≥ 7.0? (if < 6.0, major issues)
- [ ] Pass Rate ≥ 70%? (if < 60%, requires retraining)

### Detailed Report (JSON)

```bash
cat validation_report.json | jq '.team_metrics'
```

**Checklist**:
- [ ] All team pass rates documented
- [ ] Average scores per team visible
- [ ] Banned words incidents = 0
- [ ] Errors array is empty (or documented)

### Per-Sample Breakdown

```bash
cat validation_report.json | jq '.sample_scores[] | {id: .sample_id, score: .overall_score, errors: .errors}'
```

**Checklist**:
- [ ] Most samples score ≥ 7.0
- [ ] Error patterns visible (e.g., all rhyme failures, or inconsistent)
- [ ] At least 70% of samples pass (score ≥ 7.0)

## Interpreting Scores

### Excellent Results ✅
- [ ] Average Score: 8.5+
- [ ] Pass Rate: 85%+
- [ ] All teams ≥ 80%
- [ ] Banned words: 0
- [ ] **Action**: Ready for production

### Good Results ✓
- [ ] Average Score: 8.0-8.4
- [ ] Pass Rate: 75-84%
- [ ] Most teams ≥ 75%
- [ ] Banned words: 0
- [ ] **Action**: Deploy with confidence, plan minor improvements

### Fair Results ⚠️
- [ ] Average Score: 7.0-7.9
- [ ] Pass Rate: 65-74%
- [ ] Some teams < 75%
- [ ] Banned words: 0-1
- [ ] **Action**: Monitor in production, prioritize improvements

### Poor Results ⚠️⚠️
- [ ] Average Score: 6.0-6.9
- [ ] Pass Rate: 50-64%
- [ ] Multiple teams < 70%
- [ ] Banned words: 2+
- [ ] **Action**: Retrain before production deployment

### Critical Failure ❌
- [ ] Average Score: < 6.0
- [ ] Pass Rate: < 50%
- [ ] Multiple teams < 60%
- [ ] Banned words: widespread
- [ ] **Action**: Investigate training data, model config, or LoRA settings immediately

## Fixing Issues

### Issue: Low Rhyme Scores (< 70%)

**Symptoms** (in report):
- `"Rhyme: lines [1,2] don't rhyme (night / time)"`
- `"Rhyme: lines [3,4] repeat end word (love / love)"`
- Rhyme score per sample: 4.0-6.0

**Root Cause Check**:
- [ ] Training data not validated
- [ ] LoRA rank too low
- [ ] Insufficient rhyme examples

**Fix Sequence**:

1. **Validate training data**:
   ```bash
   python distill/validate.py training_data.jsonl | grep FAILED
   ```
   - [ ] If >20% failures, rebuild training data

2. **Increase LoRA rank**:
   ```python
   # In lora_train.py, change:
   lora_rank = 32  # was 16
   lora_alpha = 64  # was 32
   ```
   - [ ] Retrain: `python lora_train.py --output-dir adapters/v2`
   - [ ] Re-validate

3. **Add rhyme focus**:
   ```bash
   # Use AABB-heavy training data
   python lora_train.py --training-focus rhyme --output-dir adapters/v2
   ```

4. **Re-validate**:
   ```bash
   python validate_lora_adapter.py --adapter adapters/v2 --samples 10
   ```
   - [ ] Rhyme score improved to ≥ 7.0?

---

### Issue: Low Phonetic Scores (< 75%)

**Symptoms** (in report):
- `"Phonetic: lines [1,2] unverifiable (slangy / word)"`
- Phonetic score: 5.0-7.0

**Root Cause Check**:
- [ ] Slang/new words not in CMU dict
- [ ] Rare pronunciations
- [ ] Model not learning phonetic alignment

**Fix Sequence**:

1. **Extend CMU dictionary** (optional):
   ```python
   # Add to validate_lora_adapter.py
   PHONEME_OVERRIDES = {
       "drake": "D R EY K",
       "yay": "Y EY",
   }
   ```

2. **Use clean training data**:
   ```bash
   # Filter slang from training data
   python distill/validate.py training_data.jsonl | grep "unverifiable" | wc -l
   ```
   - [ ] If >10%, filter data

3. **Allow slant rhymes**:
   ```python
   # In validate_lora_adapter.py
   # Adjust phonetic distance threshold (currently strict)
   ```

4. **Re-validate**:
   ```bash
   python validate_lora_adapter.py --adapter adapters/v2 --samples 10
   ```

---

### Issue: Low Semantic Scores (< 75%)

**Symptoms** (in report):
- `"Semantic: no clear themes detected"`
- `"Semantic: abrupt emotional shift"`
- Theme found: "none" or empty

**Root Cause Check**:
- [ ] Training data lacks thematic labels
- [ ] Model hallucinating random sentiment
- [ ] Semantic supervision too weak

**Fix Sequence**:

1. **Add theme labels to training data**:
   ```json
   {
     "theme": "love",
     "output": "[Verse]\nI've been thinking about you...",
     "emotional_valence": 0.7
   }
   ```

2. **Use Semantic Cartographer findings**:
   - [ ] Read: `docs/teams/semantic_cartographers.md`
   - [ ] Extract theme clusters
   - [ ] Add to training examples

3. **Retrain**:
   ```bash
   python lora_train.py --semantic-weight 2.0 --output-dir adapters/v2
   ```

4. **Re-validate**:
   ```bash
   python validate_lora_adapter.py --adapter adapters/v2 --samples 10
   ```

---

### Issue: Banned Words Detected (Values = 0%)

**Symptoms** (in report):
- `"Brand: contains banned words: ['echo', 'phantom']"`
- Values score: 0.0 (automatic fail)
- Banned words incidents: 1+

**Root Cause Check**:
- [ ] Training data contains banned words
- [ ] Model learned clichéd phrases
- [ ] Banned word filter not applied

**Fix Sequence**:

1. **Filter training data**:
   ```bash
   python distill/validate.py training_data.jsonl | grep "banned"
   ```
   - [ ] Check which banned words are present

2. **Remove banned words**:
   ```python
   # In distill/validate.py or data prep
   from distill.validate import find_banned
   
   # Filter out examples with banned words
   with open('training_data.jsonl') as f:
       clean_data = [l for l in f if not find_banned(json.loads(l)['output'])]
   ```

3. **Retrain**:
   ```bash
   python lora_train.py --output-dir adapters/v2
   ```

4. **Re-validate**:
   ```bash
   python validate_lora_adapter.py --adapter adapters/v2 --samples 10
   ```
   - [ ] Banned words incidents = 0?

---

### Issue: Low Coherence Scores (< 70%)

**Symptoms** (in report):
- `"no rhymed sections found"`
- `"missing section labels"`
- Coherence score: 4.0-6.0

**Root Cause Check**:
- [ ] Output formatting inconsistent
- [ ] Model not learning section structure
- [ ] Section parsing failing

**Fix Sequence**:

1. **Verify output format**:
   ```bash
   python infer_adapter.py --adapter adapters/kudbee-lyrics \
     --prompt "Write a verse about love"
   ```
   - [ ] Output has `[Verse]` and `[Hook]` tags?
   - [ ] Has 4 lines per section?

2. **Fix training data format**:
   ```
   [Verse]
   Line 1 with rhyme A
   Line 2 with rhyme A
   Line 3 with rhyme B
   Line 4 with rhyme B
   
   [Hook]
   Line 1 with rhyme C
   Line 2 with rhyme C
   Line 3 with rhyme D
   Line 4 with rhyme D
   ```

3. **Retrain with structured data**:
   ```bash
   python lora_train.py --output-dir adapters/v2
   ```

4. **Re-validate**:
   ```bash
   python validate_lora_adapter.py --adapter adapters/v2 --samples 10
   ```

---

## Production Gate Checklist

**Before deploying to production, verify**:

- [ ] Run validation with 30 samples:
  ```bash
  python validate_lora_adapter.py --adapter adapters/kudbee-lyrics \
    --samples 30 --output validation_final.json
  ```

- [ ] Check summary metrics:
  ```bash
  jq '.average_score, .pass_rate' validation_final.json
  ```

**Gate Criteria**:
- [ ] Average Score: ≥ 8.0 ✓
- [ ] Pass Rate: ≥ 85% ✓
- [ ] Pattern Linguists: ≥ 80% ✓
- [ ] Phonetic Embeddors: ≥ 80% ✓
- [ ] Semantic Cartographers: ≥ 75% ✓
- [ ] Values Stewards: 100% (zero banned words) ✓
- [ ] Errors: 0 critical issues ✓

**If any gate fails**:
- [ ] Return to appropriate "Fixing Issues" section
- [ ] Retrain
- [ ] Re-validate
- [ ] Repeat until all gates pass

---

## Batch Validation Checklist

If validating multiple adapters:

```bash
for adapter in adapters/v*; do
  echo "Validating $adapter..."
  python validate_lora_adapter.py --adapter $adapter --samples 10
done
```

**Summary** (after all complete):
```bash
jq -s 'map({adapter: .adapter_path, score: .average_score, pass_rate: .pass_rate})' \
  validation_report*.json
```

- [ ] Scores increasing across versions?
- [ ] Pass rates improving?
- [ ] Best adapter identified?

---

## Documentation Quick Links

| Question | Document |
|---|---|
| "How do I use the script?" | README_VALIDATION.md → "Quick Start" |
| "What do my scores mean?" | VALIDATION_SUMMARY.md → "Interpretation Guide" |
| "How do I fix low scores?" | README_VALIDATION.md → "Common Issues & Fixes" |
| "What's the technical detail?" | VALIDATION_GUIDE.md → Full spec |
| "What's the workflow?" | README_VALIDATION.md → "Workflow: Iterative Improvement" |
| "What are the teams?" | VALIDATION_SUMMARY.md → "Validation Teams & Metrics" |

---

## Status Tracking

After each validation run, update:

| Date | Adapter | Samples | Avg Score | Pass Rate | Notes |
|------|---------|---------|-----------|-----------|-------|
| 2026-07-04 | v1 | 10 | 7.2 | 65% | Low rhymes, retrain |
| 2026-07-04 | v2 | 10 | 8.1 | 80% | Better, scale to 20 |
| 2026-07-04 | v2 | 20 | 8.2 | 82% | Ready for production gate |
| 2026-07-04 | v2-final | 30 | 8.3 | 85% | ✅ PRODUCTION READY |

---

## Support

**Script won't run?**
- [ ] Check dependencies: `pip list | grep -E 'torch|transformers|peft'`
- [ ] Check GPU: `nvidia-smi`
- [ ] Try CPU: `CUDA_VISIBLE_DEVICES="" python validate...`

**Scores unexpectedly low?**
- [ ] Check training data: `python distill/validate.py training_data.jsonl`
- [ ] Test inference manually: `python infer_adapter.py --adapter adapters/...`
- [ ] Review validation logic: `VALIDATION_GUIDE.md` → "Validation Functions"

**Report format wrong?**
- [ ] Compare to: `example_validation_report.json`
- [ ] Check JSON validity: `jq . validation_report.json`
- [ ] Verify adapter path: `ls -la adapters/kudbee-lyrics/`

---

**Last Updated**: 2026-07-04  
**Version**: 1.0  
