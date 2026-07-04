# Quick Start: HERMES → LoRA Training Data

## 1-Minute Setup

```bash
cd /teamspace/studios/this_studio/hermes-lyric-server

# Generate 480+ training examples from HERMES research
python training/generate_training_data.py \
  --teams ../.claude/agents \
  --samples training/data/lyrics.sample.jsonl \
  --out training/data/training_data.jsonl \
  --report training/data/training_report.txt
```

**Output:** 
- `training_data.jsonl` — 480 examples ready for LoRA fine-tuning
- `training_report.txt` — Quality validation report

## What Happened?

The script converted research findings from **8 specialized teams** into a training dataset:

| Team | Findings | Used For |
|------|----------|----------|
| 🎵 Pattern Linguist | 54 rhyme patterns | Rhyme scheme constraints |
| 🎭 Semantic Cartographer | 15 themes | Emotional/narrative context |
| 🔤 Phonetic Embedder | 44 phoneme clusters | Sound pattern constraints |
| 🎨 Style Archaeologist | 13 archetypes | Genre/era authenticity |
| 🛣️ Decision Cartographer | 53 decision points | Narrative branching |
| 📐 Latent Geometer | 15 dimensions | Latent space positioning |
| 💎 Values Steward | 17 core values | Ethical constraints |

**Total input:** 211 research findings  
**Total output:** 480 training examples

## Next: Train Your Model

```bash
# Use the generated data to fine-tune Qwen2.5-14B
python training/lora_train.py \
  --data training/data/training_data.jsonl \
  --model Qwen2.5-14B-Instruct \
  --lora_rank 64 \
  --epochs 3 \
  --output adapter_lora
```

## Training Example Format

Each example teaches the model to generate lyrics under specific constraints:

```json
{
  "instruction": "Write a lyric verse with pattern AABB (~10 syllables) about 'dishonesty and bad timing' with emotion: cynicism",
  "input": "Pattern: AABB rhyme, Syllables: ~10, Theme: dishonesty and bad timing",
  "output": "[pre-hook]\ntalking circles like a worn-out tire,\nmessing with timing like a novice liar.\nevery line thrown feels more bizarre,\nguess honesty's never part of the play.",
  "source": {
    "pattern_linguist": "AABB-10syl",
    "semantic_cartographer": "dishonesty",
    "confidence": 0.945
  },
  "validation": {
    "rhyme_valid": true,
    "meter_valid": true,
    "theme_present": true,
    "authenticity_score": 0.92
  }
}
```

## Generation Strategy

The script combines research findings across **6 strategies**:

1. **Pattern-Based (20%)** — Pattern Linguist + Semantic Cartographer
2. **Phoneme+Pattern (20%)** — Phonetic Embedder + Pattern Linguist  
3. **Multi-Team Fusion (45%)** — 3+ teams combined
4. **Decision-Based (11%)** — Decision Cartographer + themes
5. **Value+Theme (3%)** — Values Steward + emotions
6. **Archetype-Based (2%)** — Style Archaeologist + patterns

## Quality Checks

Each example is validated on:

- ✅ **Rhyme Schemes** — Lines follow AABB/ABAB/etc. patterns
- ✅ **Meter** — Syllable counts stay consistent (±3 syllables)
- ✅ **Theme** — Output contains substantive lyric content
- ✅ **Authenticity** — Confidence score (0.65–0.92)

Result: **480 high-quality examples** (median confidence: 0.893)

## Customization

### Generate More Examples
```bash
python training/generate_training_data.py \
  --teams ../.claude/agents \
  --samples training/data/lyrics.sample.jsonl \
  --out training/data/training_data.jsonl \
  --target 1000  # ← increase target
  --min-confidence 0.70  # ← lower threshold
```

### Use Different Samples
```bash
python training/generate_training_data.py \
  --samples /path/to/your/lyrics.jsonl \
  --out training/data/training_data_v2.jsonl
```

## Files

- **Script:** `generate_training_data.py` (850+ lines, fully documented)
- **Output:** `training/data/training_data.jsonl` (480 examples)
- **Report:** `training/data/training_report.txt` (validation metrics)
- **Docs:** `TRAINING_DATA_GENERATION.md` (comprehensive guide)

## Questions?

See `TRAINING_DATA_GENERATION.md` for:
- Detailed validation logic
- Generation strategies explained
- Quality metrics breakdown
- Troubleshooting
- Implementation details

## What's Next?

After training, the **Recursive Loop** begins:

```
Train model → Generate lyrics → Route failures to research teams
    ↑                               ↓
    ← Discover new patterns ← Analyze failures
```

This continuous cycle improves HERMES and the model together.
