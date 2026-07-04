# HERMES Brain Region: patternPacks.json

**Integration specification for research findings → reusable structural patterns**

---

## Overview

`patternPacks.json` stores **reusable structural patterns** discovered by research teams. These are templates for meter, rhyme scheme, section structure, and lyrical flow that the generator can deploy as building blocks.

Examples:
- **pop-verse-4-4-aabb**: 4-line verse, AABB rhyme, iambic tetrameter
- **love-song-bridge-pivot**: Bridge structure for emotional pivot in love songs
- **hip-hop-multisyllable-rhyme-pack**: Complex rhyme patterns for rap flows

---

## Structure Example

```json
{
  "version": "1.0",
  "patternPacks": [
    {
      "id": "pattern_pop_verse_4_4_aabb_001",
      "name": "pop-verse-4-4-aabb",
      "description": "4-line pop verse: AABB rhyme, iambic tetrameter, hook-adjacent",
      "confidence": 0.87,
      "structure": {
        "lines": 4,
        "rhyme_scheme": "AABB",
        "meter": "iambic tetrameter (8-9 syllables/line)",
        "stress_pattern": "da-DUM da-DUM da-DUM da-DUM",
        "line_length_mean": 8.5,
        "line_length_std": 0.8
      },
      "typical_themes": ["love", "loss", "joy"],
      "typical_genres": ["pop", "indie-pop"],
      "examples": ["Example song 1 verse 1", "Example song 2 verse 1"],
      "usage_frequency": 0.42,  // appears in 42% of pop songs
      "effectiveness_score": 0.89,  // rated by values-stewards
      "source_findings": ["pattern-linguist#finding_034"],
      "last_updated": "2026-01-18"
    }
  ]
}
```

---

## Finding-to-Pattern Mapping Rules

### Rule 1: Meter Templates

**From**: Pattern-linguists  
**Finding**: "Iambic tetrameter (8-9 syllables) dominates pop verse; stress pattern da-DUM repeated"

**Mapping**: Create pattern pack with meter specifications.

### Rule 2: Rhyme Scheme Signatures

**From**: Pattern-linguists  
**Finding**: "AABB in pop verse (42% of corpus), ABAB in folk (38%), ABCB in country (35%)"

**Mapping**: Create pattern packs for each scheme + genre combination.

### Rule 3: Section Structures

**From**: Style-archeologists  
**Finding**: "Modern song structure: intro → verse → pre-chorus → chorus → verse → bridge → chorus → outro"

**Mapping**: Create section-flow pattern packs.

### Rule 4: Effectiveness Rating

**From**: Values-stewards  
**Finding**: "AABB patterns in pop songs rated 0.89 effectiveness (listener rating); ABAB rates 0.76"

**Mapping**: Add effectiveness_score to pattern pack.

---

## Confidence Scoring

| Factor | Weight |
|--------|--------|
| Frequency in corpus (how common is this pattern?) | 0.4 |
| Measurability (how precisely can we define it?) | 0.3 |
| Cross-team confirmation | 0.2 |
| Effectiveness in generation | 0.1 |

---

## Using Pattern Packs During Generation

Generator can retrieve and instantiate patterns:

```python
# Example: Generate pop verse about love
pattern = patternPacks["pattern_pop_verse_4_4_aabb_001"]

# Use pattern as constraint:
# - Generate 4 lines
# - Rhyme: line1-line2, line3-line4 (AABB)
# - Target 8-9 syllables per line
# - Stress pattern: da-DUM da-DUM da-DUM da-DUM

# Fill with love-theme vocabulary...
```

---

## Timeline

- **Week 2**: 10-15 core patterns identified (pop, folk, rock, rap)
- **Week 3**: 40+ patterns with effectiveness ratings
- **Week 4+**: 80+ patterns, real-time generation validation

---

**Spec Version**: 1.0  
**Last Updated**: 2026-01-04  
**Status**: Ready for research teams
