# HERMES LoRA Adapter Validation System — Index

**Status**: ✅ Production Ready  
**Created**: 2026-07-04  
**Version**: 1.0  

---

## Quick Navigation

### I'm new. Where do I start?
→ Read **VALIDATION_SUMMARY.md** (5 min overview)  
→ Read **VALIDATION_CHECKLIST.md** (step-by-step guide)

### I want to run validation right now
→ Use **run_validation.sh**:
```bash
./run_validation.sh adapters/kudbee-lyrics 10
```

### I want technical details
→ Read **VALIDATION_GUIDE.md** (deep-dive on all validators)

### I want workflow/best practices
→ Read **README_VALIDATION.md** (complete workflow guide)

### I want to understand the scoring
→ **VALIDATION_SUMMARY.md** → "Scoring Examples"

### My validation scores are low. Help!
→ **README_VALIDATION.md** → "Common Issues & Fixes"  
→ Or **VALIDATION_CHECKLIST.md** → "Fixing Issues"

---

## File Inventory

### Executable Scripts

| File | Purpose | Runtime |
|------|---------|---------|
| `validate_lora_adapter.py` | Main validation engine (28 KB) | 2-5 min for 10 samples |
| `run_validation.sh` | Quick-start wrapper | <1 min |

### Documentation

| File | Purpose | Length | Read Time |
|------|---------|--------|-----------|
| **VALIDATION_SUMMARY.md** | High-level overview & scoring guide | 12 KB | 5-10 min |
| **VALIDATION_CHECKLIST.md** | Step-by-step checklist & troubleshooting | 12 KB | 10-15 min |
| **README_VALIDATION.md** | Complete workflow & common issues | 14 KB | 15-20 min |
| **VALIDATION_GUIDE.md** | Technical deep-dive on all validators | 10 KB | 20-30 min |
| **example_validation_report.json** | Sample output (10 samples) | 5 KB | 2-3 min |
| **VALIDATION_INDEX.md** | This file (quick nav) | 3 KB | 2 min |

---

## What Gets Validated (5 HERMES Teams)

### 1. 🎵 Pattern Linguists (25% weight)
**Rhyme scheme & meter validation**
- AABB, ABAB, XAXA, AAAA, ABBA patterns
- Phonetic rhyme verification (CMU Pronouncing Dict)
- Same-word detection, free line constraints

**Fail examples**: "night/night", "lines/times don't rhyme", missing sections

**Pass rate**: 80-90% = Good, <70% = Needs retraining

---

### 2. 🔊 Phonetic Embeddors (15% weight)
**Phonetic quality & rhyme family coherence**
- Rhyme family clustering & phonetic distance
- Multi-syllabic rhyme detection
- Slant/near-rhyme handling

**Fail examples**: Unverifiable pronunciations, incoherent rhyme families

**Pass rate**: 85-95% = Good, <75% = Investigate slang/rare words

---

### 3. 📖 Semantic Cartographers (20% weight)
**Thematic coherence & emotional arcs**
- Theme detection: love, loss, struggle, hope, anger
- Emotional consistency, semantic drift detection
- Metaphor/imagery coherence

**Fail examples**: "No clear themes", "Abrupt emotional shift", multiple disparate themes

**Pass rate**: 75-85% = Good, <70% = Add theme labels to training

---

### 4. ✨ Values Stewards (25% weight)
**Brand voice & content policy**
- Banned word detection (34 clichés: "echo", "phoenix", "symphony", etc.)
- Personal voice validation (first-person pronouns)
- Vivid imagery, alliteration

**Fail examples**: Banned words = 0.0 score (hard fail), generic language

**Pass rate**: 100% = Required for production

---

### 5. 🏗️ Cross-Team Coherence (15% weight)
**Overall structural integrity**
- Section structure (Verse, Hook, Bridge labels)
- Line length balance
- Text substance

**Fail examples**: No sections, single line, <100 characters

**Pass rate**: 80-90% = Good, <70% = Fix output formatting

---

## Typical Results

### Baseline (Initial Training)
```
Pattern Linguists:        65% (rhyme learning phase)
Phonetic Embeddors:       80% (phonetic rules learned)
Semantic Cartographers:   70% (theme learning weak)
Values Stewards:          95% (banned word filtering works)
Overall Average:          7.1/10 (70% pass rate)
```
**Action**: Retrain with more rhyme examples & semantic labels

---

### Optimized (After Improvements)
```
Pattern Linguists:        85% (rhyme scheme solid)
Phonetic Embeddors:       90% (phonetic quality high)
Semantic Cartographers:   85% (themes consistent)
Values Stewards:          100% (zero banned words)
Overall Average:          8.5/10 (85% pass rate)
```
**Action**: Production ready

---

## Quick Usage Examples

### Example 1: Validate After Training
```bash
python lora_train.py --output-dir adapters/v1
python validate_lora_adapter.py --adapter adapters/v1
# Watch progress, read console summary
```

### Example 2: Quick Test (5 samples)
```bash
python validate_lora_adapter.py --adapter adapters/v1 --samples 5
# Fast feedback on major issues
```

### Example 3: Production Gate (30 samples)
```bash
python validate_lora_adapter.py --adapter adapters/v1 --samples 30 \
  --output validation_final.json
jq '.average_score, .pass_rate' validation_final.json
# Must be: 8.0+ average, 85%+ pass rate
```

### Example 4: Batch Validate Multiple Adapters
```bash
for v in adapters/v{1,2,3}; do
  echo "Testing $v..."
  python validate_lora_adapter.py --adapter $v --samples 10
done
# Compare all results
```

---

## Scoring: What You'll See

### Per-Sample Scores (0-10 each)

| Team | Score | Interpretation |
|------|-------|---|
| Rhyme | 9.5 | Excellent (all rhymes valid) |
| Phonetic | 8.1 | Good (minor phonetic issues) |
| Semantic | 7.2 | Acceptable (theme wandering) |
| Values | 8.9 | Good (authentic voice) |
| Coherence | 8.5 | Good (well-structured) |

**Overall**: (9.5 × 0.25) + (8.1 × 0.15) + (7.2 × 0.20) + (8.9 × 0.25) + (8.5 × 0.15) = **8.52/10**

---

### Aggregate Metrics

| Metric | Excellent | Good | Fair | Poor |
|--------|-----------|------|------|------|
| **Pass Rate** | 90%+ | 80-89% | 70-79% | <70% |
| **Avg Score** | 8.5+ | 8.0-8.4 | 7.0-7.9 | <7.0 |
| **Action** | Deploy | Deploy | Monitor | Retrain |

---

## Problem-Solving Map

**Symptom** → **Root Cause** → **Fix** → **Verify**

### Low Rhyme Scores (< 70%)
- **Cause**: Model not learning rhyme schemes
- **Fix**: Validate training data, increase LoRA rank, add rhyme examples
- **Verify**: Re-run validation, rhyme score should ≥ 8.0
- **Doc**: VALIDATION_CHECKLIST.md → "Fixing Low Rhyme Scores"

### Banned Words (0% on Values)
- **Cause**: Training data includes clichés
- **Fix**: Filter training data through `distill/validate.py`
- **Verify**: Re-run, Values score should = 100%
- **Doc**: VALIDATION_CHECKLIST.md → "Fixing Banned Words"

### Low Semantic (< 70%)
- **Cause**: Insufficient theme labels in training
- **Fix**: Add theme annotations to training examples
- **Verify**: Re-run, semantic score should ≥ 8.0
- **Doc**: README_VALIDATION.md → "Low Semantic Scores"

### No Sections Found
- **Cause**: Output formatting inconsistent
- **Fix**: Ensure training data has `[Verse]`/`[Hook]` tags
- **Verify**: Test manually with `infer_adapter.py`
- **Doc**: VALIDATION_CHECKLIST.md → "Fixing Low Coherence"

---

## Command Reference

### Core Validation
```bash
# Default: 10 samples
python validate_lora_adapter.py --adapter /path/to/adapter

# Custom samples & output
python validate_lora_adapter.py --adapter /path/to/adapter \
  --samples 20 \
  --output my_report.json
```

### Quick-Start Wrapper
```bash
# With defaults (10 samples, timestamped output)
./run_validation.sh adapters/kudbee-lyrics

# With custom sample count
./run_validation.sh adapters/kudbee-lyrics 20
```

### Parse Results
```bash
# Summary metrics
jq '.average_score, .pass_rate' validation_report.json

# Team breakdown
jq '.team_metrics' validation_report.json

# All errors
jq '.sample_scores[] | select(.errors | length > 0)' validation_report.json

# Export to CSV
jq -r '.sample_scores[] | [.sample_id, .rhyme_score, .theme_score, .overall_score] | @csv' \
  validation_report.json > results.csv
```

### Manual Inference (Debug)
```bash
python infer_adapter.py --adapter adapters/kudbee-lyrics \
  --prompt "Write a verse about love"
```

### Validate Training Data
```bash
python distill/validate.py training_data.jsonl | grep FAILED
```

---

## Dependencies

### Required
- `torch` — deep learning framework
- `transformers` — HuggingFace transformers
- `peft` — Parameter-Efficient Fine-Tuning

### Optional (Strongly Recommended)
- `pronouncing` — CMU Pronouncing Dictionary (required for phonetic validation)
- `nltk` — Natural Language Toolkit (for sentence tokenization)

### Install All
```bash
pip install torch transformers peft pronouncing nltk
```

---

## Performance Expectations

| Config | Runtime | GPU Memory | Notes |
|--------|---------|-----------|-------|
| 10 samples (14B base) | 2-3 min | ~50GB | Typical (RTX PRO 6000) |
| 20 samples (14B base) | 4-6 min | ~50GB | Production gate |
| 30 samples (14B base) | 6-10 min | ~50GB | Final gate |
| 10 samples (7B base) | 1-2 min | ~35GB | Fast testing |

**Tips**:
- Use smaller model for quick iterations (7B)
- Use larger model (14B) for final production gate
- GPU recommended; CPU works but slow (30+ min per 10 samples)

---

## Integration Roadmap

### Week 1: Setup & Baseline
- [ ] Read documentation (SUMMARY, CHECKLIST)
- [ ] Train first adapter
- [ ] Run validation (10 samples)
- [ ] Analyze failures

### Week 2: Targeted Fixes
- [ ] Identify failing team(s)
- [ ] Apply fixes from VALIDATION_CHECKLIST.md
- [ ] Retrain adapted data
- [ ] Re-validate (10 samples)

### Week 3: Scale Testing
- [ ] Validate with 20 samples
- [ ] Achieve ≥ 80% pass rate
- [ ] Plan production gate

### Week 4: Production Gate
- [ ] Validate with 30 samples
- [ ] Achieve ≥ 85% pass rate, ≥ 8.0 avg score
- [ ] Deploy to production

---

## FAQ

**Q: How long does validation take?**  
A: ~3 minutes for 10 samples on RTX PRO 6000 (includes model loading + generation)

**Q: Can I validate on CPU?**  
A: Yes, but it's slow (~30 min for 10 samples). GPU highly recommended.

**Q: What's a "good" score?**  
A: 8.0+/10 average, 80%+ pass rate. See VALIDATION_SUMMARY.md → "Interpretation Guide"

**Q: My scores are low. What do I do?**  
A: Follow VALIDATION_CHECKLIST.md → "Fixing Issues" for your specific problem.

**Q: How do I know which team is failing?**  
A: Look at console output team breakdown, or use: `jq '.team_metrics' validation_report.json`

**Q: Can I customize scoring weights?**  
A: Yes. Edit `run_validation()` in `validate_lora_adapter.py`. See VALIDATION_GUIDE.md → "Extension Points"

**Q: What's the banned word list?**  
A: 34 words: "echo", "shadow", "fire", "phoenix", etc. Full list in VALIDATION_GUIDE.md or `validate_lora_adapter.py`

---

## Support & Documentation Map

| Need | Document | Section |
|------|----------|---------|
| Overview | VALIDATION_SUMMARY.md | "What Was Created" |
| Getting Started | VALIDATION_CHECKLIST.md | "Running Validation" |
| Interpretation | VALIDATION_SUMMARY.md | "Interpretation Guide" |
| Workflow | README_VALIDATION.md | "Workflow" |
| Troubleshooting | VALIDATION_CHECKLIST.md | "Fixing Issues" |
| Technical Details | VALIDATION_GUIDE.md | Full file |
| Examples | example_validation_report.json | JSON structure |

---

## Files at a Glance

```
training/
├── validate_lora_adapter.py          ← Main script (28 KB, executable)
├── run_validation.sh                 ← Quick-start wrapper (executable)
│
├── VALIDATION_INDEX.md               ← This file (quick nav)
├── VALIDATION_SUMMARY.md             ← High-level overview
├── VALIDATION_CHECKLIST.md           ← Step-by-step guide
├── README_VALIDATION.md              ← Complete workflow
├── VALIDATION_GUIDE.md               ← Technical deep-dive
├── example_validation_report.json    ← Sample output
│
├── infer_adapter.py                  ← Manual inference (existing)
├── lora_train.py                     ← Training pipeline (existing)
├── distill/validate.py               ← Training data validation (existing)
└── distill/packs.py                  ← Rhyme schemes (existing)
```

---

## Recommended Reading Order

**For Immediate Use** (15 minutes):
1. This file (VALIDATION_INDEX.md) — 2 min
2. VALIDATION_SUMMARY.md — 5 min
3. VALIDATION_CHECKLIST.md → "Running Validation" — 8 min

**For Complete Understanding** (1 hour):
1. VALIDATION_SUMMARY.md — 10 min
2. VALIDATION_CHECKLIST.md — 20 min
3. README_VALIDATION.md — 20 min
4. VALIDATION_GUIDE.md — 10 min

**For Troubleshooting** (30 minutes):
1. Identify problem (VALIDATION_CHECKLIST.md → "Interpreting Scores")
2. Find fix (VALIDATION_CHECKLIST.md → "Fixing Issues")
3. Execute & re-validate (VALIDATION_CHECKLIST.md → "Verification")

---

## Next Steps

1. **Start Here**: Read VALIDATION_SUMMARY.md (5 min)
2. **Quick Setup**: Run `./run_validation.sh adapters/kudbee-lyrics` (3 min)
3. **Interpret**: Check results using VALIDATION_CHECKLIST.md (5 min)
4. **Improve**: Follow fixes for any low scores (varies)
5. **Iterate**: Retrain and re-validate until production ready

---

**Created**: 2026-07-04  
**Last Updated**: 2026-07-04  
**Status**: ✅ Complete & Production Ready  
