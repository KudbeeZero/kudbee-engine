# HERMES Brain Region: personas.json

**Integration specification for research findings → generation personas**

---

## Overview

`personas.json` defines **generation personalities** — different modes the model can adopt when creating lyrics.

Examples:
- **poet-lyricist**: Emphasize literary devices, metaphor, complexity
- **pop-tunesmith**: Maximize hook appeal, simplicity, repetition
- **storyteller**: Narrative arc, character development, plot
- **experimental**: Break rules, use free verse, semantic innovation

Research teams contribute persona discovery findings: What makes a distinctive lyric voice? What linguistic choices define each persona?

---

## Structure Example

```json
{
  "version": "1.0",
  "personas": [
    {
      "id": "persona_pop_tunesmith_001",
      "name": "pop-tunesmith",
      "description": "Commercial pop sensibility: catchy hooks, repetition, simple vocabulary",
      "confidence": 0.88,
      "characteristics": {
        "vocabulary_complexity": "low",     // grade level 6-8
        "repetition_ratio": 0.35,           // 35% of lines repeat or echo
        "metaphor_density": "low",          // <0.1 metaphors per line
        "rhyme_scheme_preference": "AABB", 
        "hook_placement": "chorus + pre-chorus",
        "emotional_intensity": "medium"
      },
      "word_preferences": ["love", "night", "dance", "feel", "heart"],
      "word_avoidances": ["melancholy", "ambiguous", "philosophical"],
      "source_findings": ["style-archaeologist#finding_028"],
      "genres": ["pop", "teen-pop", "dance-pop"],
      "last_updated": "2026-01-18"
    }
  ]
}
```

---

## Finding-to-Persona Mapping Rules

### Rule 1: Style Analysis → Persona Definition

**From**: Style-archeologists, semantic-cartographers  
**Finding**: Distinctive linguistic patterns (e.g., "Poet-lyricist persona: high metaphor use, complex rhymes, literary allusions")

**Mapping**: Create persona entry with characteristics extracted from finding.

### Rule 2: Word Preference Data → Vocabulary Profile

**From**: Semantic-cartographers analyzing vocabulary clusters  
**Finding**: "Pop lyrics favor [love, night, dance, feel, heart]; avoid [ambiguous, philosophical]"

**Mapping**: Add to persona as `word_preferences` and `word_avoidances`.

### Rule 3: Structural Patterns → Style Rules

**From**: Pattern-linguists  
**Finding**: "Pop tunesmiths use AABB rhyme scheme 50% of the time, hook-forward structure"

**Mapping**: Add to persona as `rhyme_scheme_preference`, `hook_placement`, etc.

### Rule 4: Linguistic Fingerprint → Distinguishing Features

**From**: Any team identifying signature patterns  
**Finding**: "Experimental poets: free verse preference, enjambment > 50%, metaphor density > 0.4/line"

**Mapping**: Capture as measurable characteristics in persona.

---

## Persona Taxonomy (Week 2+ submission targets)

Research teams should identify and characterize:

1. **Commercial Personas** (Pop, Top 40, mainstream appeal)
   - pop-tunesmith, dance-pop-producer, teen-pop-writer
   - Characteristics: accessible vocabulary, repetition, catchy hooks

2. **Artistic Personas** (High creativity, literary quality)
   - poet-lyricist, storyteller, conceptual-artist
   - Characteristics: complex metaphor, narrative structure, sophisticated rhyme

3. **Genre Personas** (Specific genre signatures)
   - hip-hop-rapper, country-balladeer, r&b-crooner, metal-lyricist, indie-songwriter
   - Characteristics: genre-specific vocabulary, rhythm, emotional register

4. **Experimental Personas** (Rule-breaking, innovation)
   - avant-garde, experimental, abstract, sound-focused
   - Characteristics: non-linear structure, phonetic focus over meaning, rule violation

---

## Persona Confidence Scoring

Confidence = corpus size + consistency + distinctiveness

| Indicator | Weight |
|-----------|--------|
| Corpus (# songs analyzed) | 0.4 |
| Inter-rater agreement (2+ teams independently ID'd this persona) | 0.3 |
| Linguistic distinctiveness (vs baseline + vs other personas) | 0.2 |
| Cross-genre consistency (does this persona work in multiple genres?) | 0.1 |

---

## Using Personas During Generation

Generator selects persona at request time:

```python
# Example: Generate love lyric as pop-tunesmith
context = {
  "theme": "romantic-love",
  "persona": "pop-tunesmith"
}

# Generator retrieves persona definition
persona = personas["personas"]["persona_pop_tunesmith_001"]

# Applies constraints:
#  - Use vocabulary from word_preferences
#  - Avoid words in word_avoidances
#  - Target repetition_ratio=0.35
#  - Prefer AABB rhyme scheme
#  - Place hook in chorus
#  - Keep emotional_intensity=medium

# Generate...
```

---

## Integration Checklist

- [ ] Persona has unique ID
- [ ] Name and description clear and distinctive
- [ ] Characteristics measurable (vocabulary level, repetition ratio, etc.)
- [ ] Word preferences/avoidances specified
- [ ] Applicable genres listed
- [ ] Source findings linked
- [ ] Confidence score justified
- [ ] Not duplicate of existing persona
- [ ] Distinguishable from adjacent personas

---

## Timeline

- **Week 2**: 5-8 personas identified and characterized
- **Week 3**: 15+ personas with full specifications
- **Week 4**: 25+ personas, disambiguation complete

---

**Spec Version**: 1.0  
**Last Updated**: 2026-01-04  
**Status**: Ready for research teams
