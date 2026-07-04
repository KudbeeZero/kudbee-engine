# Kudbee LoRA Training Data Pipeline

## Overview

The **training_data_pipeline.py** script automates the conversion of HERMES brain files and 8 research teams' findings into **500+ LoRA fine-tuning examples**. It generates structured `{instruction, input, output}` triplets that teach Qwen2.5-14B-Instruct the Kudbee lyric generation process.

## What It Does

### Input Sources

The pipeline loads data from:

1. **HERMES Brain** (kudbee-music-reference)
   - `brain/beliefs.json` — Core values (authenticity, craft, storytelling, etc.)
   - `brain/personas.json` — Artist archetypes (Dom Shady, etc.)
   - `brain/patternPacks.json` — Rhyme & meter templates
   - `brain/crossroads.json` — Narrative decision points

2. **8 Research Teams** (.claude/agents/agent-*/memory/)
   - **Semantic Cartographer** (themes-bootstrap.jsonl) — thematic domains, mood vectors
   - **Phonetic Embedder** (phonemes-bootstrap.jsonl) — phonemic families, rhyme tables
   - **Latent Geometer** (latent-dims-bootstrap.jsonl) — semantic dimensions
   - **Pattern Linguist** (patterns-bootstrap.jsonl) — rhyme schemes, syllable counts
   - **Values Steward** (values-bootstrap.jsonl) — ethical principles, brand voice
   - **Style Archaeologist** (archetypes-bootstrap.jsonl) — archetypes, voice traits
   - **Decision Cartographer** (decisions-bootstrap.jsonl) — narrative branches, choices
   - **Librarian** (index_cards.jsonl) — corpus indexing

3. **Sample Lyrics** (training/data/lyrics.sample.jsonl)
   - Existing high-quality lyric examples for augmentation

### Generation Strategies

The pipeline generates training examples via **7 parallel strategies**:

#### 1. Theme × Style × Pattern Combinations
```
instruction: "Write a verse in the style of [archetype], using [pattern], with theme: [theme]"
input: "Theme: paranoia | Style: paranoid-outsider | Pattern: AABB-11syl | Markers: whisper, clock, liar"
output: "[Verse exemplifying the combination]"
```

#### 2. Persona × Archetype Matching
```
instruction: "Write a hook as the [Persona] persona, matching the [Archetype] archetype"
input: "Persona: Dom Shady | Traits: [...] | Archetype: paranoid-outsider | Markers: [...]"
output: "[Lyric in that persona/archetype combination]"
```

#### 3. Decision Point Resolution
```
instruction: "Write a verse exploring the decision: [decision]. Context: [context]"
input: "Decision: acknowledge-paranoia-or-dismiss-it | Theme: [...] | Branch A: [a] | Branch B: [b]"
output: "[Verse that narratively resolves the decision]"
```

#### 4. Phonetically-Grounded Verses
```
instruction: "Write a couplet using phoneme family [phoneme]. Example words: [words]"
input: "Phoneme: AY1 | Rhyme Key: [...] | Example Words: I, rhyme, time"
output: "[Verse with phonetically consistent rhymes]"
```

#### 5. Value-Driven Instruction
```
instruction: "Write lyrics embodying the value: [value]. Definition: [definition]"
input: "Value: authenticity | Definition: genuine expression of lived experience"
output: "[Verse exemplifying the value]"
```

#### 6. Latent Dimension Exploration
```
instruction: "Write a verse exploring the latent dimension: [dimension]. Range from [pole_a] to [pole_b]"
input: "Dimension: intimacy-distance | Pole A: vulnerability | Pole B: detachment"
output: "[Verse exploring that semantic range]"
```

#### 7. Sample Lyric Augmentation
```
instruction: "[Original instruction] (Theme: [research theme])"
input: "[Original input] | Research Theme: [...] | Theme Markers: [...]"
output: "[Original lyric, now grounded in research findings]"
```

## Quick Start

### Standard Usage

```bash
cd /teamspace/studios/this_studio/hermes-lyric-server/training

# Run with default parameters (min-confidence 0.75)
./run_training_pipeline.sh

# Or run with custom confidence threshold
./run_training_pipeline.sh --min-confidence 0.80
```

### Direct Python Usage

```bash
python3 training_data_pipeline.py \
    --hermes /teamspace/studios/this_studio/kudbee-music-reference \
    --agents /teamspace/studios/this_studio/.claude/agents \
    --samples data/lyrics.sample.jsonl \
    --out data/training_data.jsonl \
    --report data/training_report.json \
    --min-confidence 0.75
```

## Output Files

### 1. training_data.jsonl
**500+ training examples in JSONL format**, one per line:

```json
{
  "instruction": "Write a verse in the style of paranoid-outsider, using AABB-11syl, with theme: paranoia-about-neighbors",
  "input": "Theme: paranoia-about-neighbors\nStyle: paranoid-outsider\nPattern: AABB-11syl\nMarkers: whisper, clock, liar",
  "output": "Neighbors whisper like they're part of a cast,\nEvery curtain twitch says the die is cast.\nI wave real friendly, keep the mask on tight,\nSmiling through my teeth in the porch-lamp light.",
  "source": {
    "teams": ["semantic-cartographer", "style-archaeologist", "pattern-linguist"],
    "confidence": 0.91,
    "theme": "paranoia-about-neighbors",
    "archetype": "paranoid-outsider"
  },
  "validation": {
    "rhyme_valid": true,
    "meter_valid": true,
    "theme_present": true,
    "authenticity_score": 0.87,
    "issues": []
  }
}
```

### 2. training_report.json
**Validation and statistics report**:

```json
{
  "timestamp": "2026-07-04T12:00:00.000000",
  "statistics": {
    "total_examples": 547,
    "valid_examples": 512,
    "validity_rate": 0.936,
    "avg_confidence": 0.89,
    "examples_by_team": {
      "semantic-cartographer": 84,
      "style-archaeologist": 76,
      "pattern-linguist": 68,
      "decision-cartographer": 72,
      "values-steward": 65,
      "phonetic-embedder": 48,
      "latent-geometer": 42,
      "hermes": 38
    }
  },
  "parameters": { ... },
  "teams_loaded": [...]
}
```

### 3. training_examples.log
**Detailed generation log** with:
- Data loading progress
- Example generation by strategy
- Validation results
- Confidence filtering
- Team statistics

## Example Output Walkthrough

### Example 1: Theme-driven instruction

```
INSTRUCTION:
Write a verse in the style of blue-collar-poet, using AABB-10syl, with theme: city pride and where you're from. 
Voice trait: Respectful, grounded, authentic

INPUT:
Theme: city pride and where you're from
Style: blue-collar-poet
Pattern: AABB-10syl
Markers: wrench, brick, truck, driveway

OUTPUT:
[Verse]
Grew up off Route 9 by the tire shop sign,
Counted freight cars slow on the Norfolk line.
My grandfather laid brick on the courthouse square,
Now I walk that block and I still feel him there.

SOURCE CONFIDENCE: 0.91 (from semantic-cartographer, style-archaeologist, pattern-linguist blend)

VALIDATION:
✓ Rhyme scheme: AABB valid
✓ Meter: 10-syllable lines consistent
✓ Theme present: "Route 9", "wrench" markers present
✓ Authenticity: 0.88 (specific imagery, no clichés)
```

### Example 2: Decision-point instruction

```
INSTRUCTION:
Write a verse exploring the decision: acknowledge-paranoia-or-dismiss-it. 
Context: Narrator is being watched by neighbors and has choice to admit fear or pretend everything is fine

INPUT:
Decision: acknowledge-paranoia-or-dismiss-it
Theme: paranoia-about-neighbors
Branch A: acknowledge paranoia
Branch B: maintain false cheerfulness
Outcomes A: spiral into isolation, seek community help, expose vulnerability
Outcomes B: deeper alienation, internal pressure builds, eventual explosive confrontation

OUTPUT:
[Verse]
Neighbors whisper like they're part of a cast,
Every curtain twitch says the die is cast.
I wave real friendly, keep the mask on tight,
Smiling through my teeth in the porch-lamp light.

SOURCE CONFIDENCE: 0.92 (decision-cartographer)

VALIDATION:
✓ Rhyme: AABB consistent
✓ Meter: 11-syllable average, tight variance
✓ Theme: Decision narrative clearly explored
✓ Authenticity: 0.89 (internal conflict, specific gestures)
```

## Configuration

### Confidence Threshold

Control minimum confidence for included examples:

```bash
# Strict (only high-confidence examples)
./run_training_pipeline.sh --min-confidence 0.85

# Moderate (default)
./run_training_pipeline.sh --min-confidence 0.75

# Permissive (include exploratory findings)
./run_training_pipeline.sh --min-confidence 0.60
```

**Confidence** is blended from:
- Individual team confidence (0.60–0.96)
- Cross-team alignment (higher when multiple teams contribute)
- Validation success (rhyme + meter + theme checks)

### Filtering by Team

Edit the pipeline to limit to specific teams:

```python
# In TrainingDataGenerator methods, adjust slice limits:
themes = self.teams_data.get('agent-semantic-cartographer', [])[:25]  # Was [:15]
```

## Validation Logic

Each example is validated on:

### 1. Rhyme Scheme
- Detects last-word ending patterns
- Checks for phonetic similarity (simplified)
- Ensures at least 1/3 of lines have rhyming pairs

### 2. Meter/Syllable Count
- Estimates syllables via vowel group counting
- Calculates line-to-line variance
- Passes if variance < 4.0 syllables

### 3. Theme Presence
- Scans for explicit theme keywords
- Falls back to semantic word matching
- Passes if ≥50% of theme words present

### 4. Authenticity Score
- Base: 0.75
- Bonus for concrete imagery (+0.05 per concrete word, max 3)
- Bonus for specificity keywords (+0.05 per keyword, max 2)
- Bonus for punctuation variety (+0.05)
- Penalty for clichés (-0.15)
- **Final range: 0.0–1.0**

Only examples with all validation checks passing are included in output.

## Integration with LoRA Training

The generated JSONL is ready for direct use with `lora_train.py`:

```bash
# Step 1: Generate training data (this script)
cd hermes-lyric-server/training
./run_training_pipeline.sh

# Step 2: Prep data for training
python3 prep_data.py --input data/training_data.jsonl --output data/training_prepared.jsonl

# Step 3: Run LoRA training
python3 lora_train.py \
    --model_name_or_path Qwen/Qwen2.5-14B-Instruct \
    --data_path data/training_prepared.jsonl \
    --output_dir ./adapter_weights \
    --num_train_epochs 3 \
    --per_device_train_batch_size 4 \
    --learning_rate 5e-4
```

## Troubleshooting

### No examples generated

**Cause**: Research teams' findings not found or confidence threshold too high.

**Solution**:
```bash
# Lower confidence threshold
./run_training_pipeline.sh --min-confidence 0.60

# Verify paths in log
tail -20 training_examples.log | grep -i "warning\|error"
```

### Low validity rate (<80%)

**Cause**: Validation rules too strict or sample lyrics don't match patterns.

**Solution**:
- Review validation results in training_report.json
- Lower confidence threshold for exploratory examples
- Add more diverse sample lyrics to data/lyrics.sample.jsonl

### Low average confidence

**Cause**: Research teams' individual confidence scores low or limited alignment.

**Solution**:
- Check which teams contribute most in training_report.json
- Run teams' re-bootstrapping for low-confidence findings
- Manually review and score findings with higher confidence

### Missing team data

**Cause**: Agent memory files not found or wrong format.

**Solution**:
```bash
# Verify team files exist
find /teamspace/studios/this_studio/.claude/agents -name "*bootstrap.jsonl" -o -name "index_cards.jsonl"

# Check JSONL format (one object per line)
head -3 /path/to/findings-bootstrap.jsonl | jq .
```

## Performance Notes

- **Execution time**: ~30–60s (depends on team data size and confidence threshold)
- **Memory**: ~200MB (JSON loading + processing)
- **Output size**: ~5–10MB (500+ examples at ~10KB each)

## Extending the Pipeline

### Add a New Generation Strategy

```python
def generate_my_strategy(self):
    """Custom generation strategy."""
    my_data = self.teams_data.get('my-team', [])
    
    for item in my_data:
        instruction = f"Custom instruction: {item['field']}"
        input_text = f"Custom input: {item['data']}"
        output_text = f"Custom output: ..."
        
        validation = self.validator.validate(output_text, [item['theme']])
        
        example = TrainingExample(
            instruction=instruction,
            input=input_text,
            output=output_text,
            source={
                'teams': ['my-team'],
                'confidence': item.get('confidence', 0.8),
            },
            validation=validation if validation.is_valid() else None,
        )
        
        if validation.is_valid():
            self.examples.append(example)

# Then call it in generate_all():
self.generate_my_strategy()
```

### Improve Validation

Override `LyricValidator` methods:

```python
def validate_rhyme_scheme(self, lyric_text: str) -> bool:
    # Custom rhyme detection logic
    ...

def calculate_authenticity_score(self, lyric_text: str, specificity_keywords: List[str]) -> float:
    # Custom scoring
    ...
```

## Files

- **training_data_pipeline.py** — Main pipeline script (2,200 lines)
- **run_training_pipeline.sh** — Bash wrapper with path resolution
- **training_examples.log** — Detailed execution log
- **data/training_data.jsonl** — Output training examples (500+)
- **data/training_report.json** — Validation report + statistics

## Author Notes

This pipeline embodies the Kudbee principle: **research + structure → training signal**. Every example is:
- **Grounded** in HERMES beliefs and research findings
- **Validated** on craft principles (rhyme, meter, theme coherence)
- **Attributed** to source teams (confidence + provenance)
- **Ready** for immediate LoRA fine-tuning

The goal is to encode not just lyric patterns, but the **reasoning and values** behind them.
