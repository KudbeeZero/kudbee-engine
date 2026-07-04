# HERMES Brain Region: occasionPacks.json

**Integration specification for research findings → contextual generation templates**

---

## Overview

`occasionPacks.json` captures **occasion-specific generation templates**. Different contexts call for different lyric styles:

- **Wedding-song occasion**: Uplifting, celebratory, commitment-focused
- **Breakup-song occasion**: Emotional, reflective, closure-seeking
- **Club-banger occasion**: High energy, repetition, call-and-response
- **Lullaby occasion**: Gentle, rhyming, short lines

Research teams identify: What linguistic and thematic choices distinguish each occasion? What patterns work best for each context?

---

## Structure Example

```json
{
  "version": "1.0",
  "occasionPacks": [
    {
      "id": "occasion_breakup_song_001",
      "name": "breakup-song",
      "description": "Emotional processing of relationship ending: reflection, acceptance, growth",
      "confidence": 0.85,
      "context": {
        "emotion": "sadness → acceptance",
        "energy_level": "low to medium",
        "pace": "slow",
        "introspection_level": "high"
      },
      "theme_preferences": ["loss", "longing", "self-discovery", "growth"],
      "vocabulary_profile": {
        "emotional_words": ["broken", "alone", "numb", "cold"],
        "time_words": ["night", "alone", "remember", "before"],
        "avoidances": ["together", "forever", "always"]
      },
      "structural_guidance": {
        "verse_style": "narrative-reflective",
        "chorus_function": "emotional-truth",
        "bridge_role": "realization-moment",
        "overall_arc": "pain → acceptance → growth"
      },
      "typical_genres": ["pop", "r&b", "indie", "country"],
      "effectiveness_score": 0.88,
      "source_findings": ["style-archaeologist#finding_045"],
      "last_updated": "2026-01-18"
    }
  ]
}
```

---

## Finding-to-Occasion Mapping Rules

### Rule 1: Emotional Journey → Occasion Definition

**From**: Semantic-cartographers, style-archeologists  
**Finding**: "Breakup songs follow arc: denial → anger → sadness → acceptance; thematic words shift"

**Mapping**: Create occasion pack with emotional arc + vocabulary progression.

### Rule 2: Context-Specific Vocabulary

**From**: Semantic-cartographers analyzing occasion-specific word usage  
**Finding**: "Wedding songs use 'forever', 'together', 'promise' 10x more; avoid 'alone', 'broken'"

**Mapping**: Add to occasion pack as vocabulary_profile with preferences + avoidances.

### Rule 3: Structural Conventions

**From**: Pattern-linguists  
**Finding**: "Club bangers: short verses (<2 lines), long repetitive choruses, call-and-response"

**Mapping**: Add to structural_guidance in occasion pack.

### Rule 4: Genre Variation

**From**: Style-archeologists  
**Finding**: "Breakup songs: country emphasizes regret, pop emphasizes empowerment, r&b emphasizes vulnerability"

**Mapping**: Add genre-specific variants to occasion pack.

---

## Occasion Taxonomy (Week 2+ submission targets)

Research teams should characterize:

**Love & Relationship**
- wedding-song, love-declaration, anniversary-reflection
- breakup-song, heartbreak-lament, closure-song
- romantic-serenade, flirtation, admiration

**Personal Development**
- self-discovery, introspection, vulnerability
- triumph, overcoming-challenge, growth-narrative
- regret, reflection, hindsight

**Social & Collective**
- protest-song, social-commentary, rallying-cry
- party-anthem, celebration, unity
- lament, mourning, collective-grief

**Storytelling**
- narrative-journey, character-study, tale-telling
- fiction, fantasy, imagination
- memoir, autobiography, personal-story

---

## Confidence Scoring

| Factor | Weight |
|--------|--------|
| Frequency (how common this occasion in corpus) | 0.3 |
| Distinctiveness (how clear the pattern vs other occasions) | 0.3 |
| Effectiveness (user ratings, model success) | 0.2 |
| Cross-genre consistency | 0.2 |

---

## Using Occasion Packs During Generation

Generator selects occasion at request time:

```python
# Example: Generate breakup song
context = {
  "occasion": "breakup-song",
  "genre": "pop"
}

# Retrieves occasion pack:
occasion = occasionPacks["occasion_breakup_song_001"]

# Applies constraints:
# - Use vocabulary from emotional_words
# - Avoid words in avoidances
# - Structure: narrative-reflective verse → emotional-truth chorus
# - Emotional arc: pain → acceptance → growth
# - Theme: loss, longing, self-discovery

# Generate...
```

---

## Integration Checklist

- [ ] Occasion has unique ID
- [ ] Name and description clear
- [ ] Emotional context defined
- [ ] Theme preferences specified
- [ ] Vocabulary profile with preferences + avoidances
- [ ] Structural guidance provided
- [ ] Genre variations noted
- [ ] Effectiveness score from values-stewards
- [ ] Source findings linked
- [ ] Not duplicate of existing occasion

---

## Timeline

- **Week 2**: 8-10 core occasions identified
- **Week 3**: 20+ occasions with full specifications
- **Week 4+**: 40+ occasions, real-time validation

---

**Spec Version**: 1.0  
**Last Updated**: 2026-01-04  
**Status**: Ready for research teams
