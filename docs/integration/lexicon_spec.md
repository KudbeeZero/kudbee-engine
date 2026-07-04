# HERMES Brain Region: lexicon/core.json

**Integration specification for research findings → semantic vocabulary**

---

## Overview

`lexicon/core.json` is the semantic vocabulary that powers lyric generation. It contains:
- **Theme definitions** (what is "love"? what sub-concepts are within it?)
- **Word clusters** (which words convey which themes?)
- **Semantic relationships** (love ↔ loss, joy ↔ hope, etc.)
- **Authenticity markers** (what makes a theme feel genuine?)
- **Cross-cultural variants** (how does "love" express differently in different cultures?)

Research findings build this lexicon iteratively. By end of Phase 0, lexicon should contain 100+ themes with 500+ semantic relationships mapped.

---

## Structure Example

```json
{
  "version": "1.0",
  "lexicon": {
    "themes": [
      {
        "id": "theme_love_001",
        "name": "romantic-love",
        "description": "Affection and desire between partners",
        "confidence": 0.92,
        "word_clusters": ["theme_love_001:wc_desire", "theme_love_001:wc_commitment"],
        "related_themes": ["theme_love_002:loss", "theme_love_003:longing"],
        "authenticity_markers": ["pronoun_i > 0.3", "vulnerability_present"],
        "genres": ["pop", "r&b", "indie"],
        "era_evolution": {
          "pre_2015": { "style": "narrative", "emphasis": "commitment" },
          "post_2015": { "style": "reflective", "emphasis": "vulnerability" }
        },
        "source_findings": ["semantic-cartographer#finding_042"],
        "last_updated": "2026-01-18"
      }
    ],
    "word_clusters": [
      {
        "id": "theme_love_001:wc_desire",
        "theme_id": "theme_love_001",
        "name": "desire-language",
        "words": ["need", "want", "crave", "hunger", "ache", "burn"],
        "emotional_valence": 0.8,  // 0=negative, 1=positive
        "intensity": "high",
        "frequency_in_corpus": 0.34,
        "confidence": 0.88,
        "source_findings": ["semantic-cartographer#finding_042"]
      }
    ],
    "relationships": [
      {
        "id": "rel_001",
        "source_theme": "theme_love_001",
        "target_theme": "theme_love_002",
        "relation_type": "transforms_into",  // transforms_into, opposes, complements, requires
        "strength": 0.85,
        "narrative": "Romantic love often transforms into loss when relationship ends",
        "source_findings": ["semantic-cartographer#finding_045"]
      }
    ]
  }
}
```

---

## Finding-to-Lexicon Mapping Rules

### Rule 1: Semantic Clusters → Theme Definitions

**From**: Semantic-cartographers  
**Finding Type**: Theme cluster (e.g., "Love clusters into 7 sub-themes")

**Mapping**:
```
Finding: 
{
  "claim": "Love theme clusters: romantic, loss, longing, transformation, self-love, family, platonic",
  "corpus": 500 songs,
  "methodology": "semantic-embedding clustering (k=7)",
  "confidence": 0.92
}

       ↓ Create theme entry for each sub-theme

lexicon/core.json:
{
  "id": "theme_love_romantic_001",
  "name": "romantic-love",
  "description": "[auto-generate from finding context]",
  "confidence": 0.92,
  "parent_theme": "love",
  "source_findings": ["semantic-cartographer#finding_042"]
}
```

### Rule 2: Word Frequency Data → Word Clusters

**From**: Any team analyzing word usage  
**Finding Type**: Word frequency, vocabulary markers (e.g., "Love songs use 'need', 'want', 'ache' at 3-5x baseline")

**Mapping**:
```
Finding:
{
  "claim": "Desire-related words (need, want, crave, ache) appear 3.5x more in love songs",
  "words": ["need", "want", "crave", "ache", "burn", "hunger"],
  "frequency_ratio": 3.5,
  "corpus": 500 love songs vs 500 non-love songs
}

       ↓ Create word cluster

lexicon/core.json:
{
  "id": "theme_love_001:wc_desire",
  "theme_id": "theme_love_001",
  "name": "desire-language",
  "words": ["need", "want", "crave", "ache", "burn", "hunger"],
  "emotional_valence": 0.75,  // positive but intense
  "frequency_in_corpus": 3.5,
  "confidence": 0.88
}
```

### Rule 3: Thematic Transitions → Relationships

**From**: Any team observing theme sequences or dependencies  
**Finding Type**: Theme progression (e.g., "Love typically transitions to loss in song structure")

**Mapping**:
```
Finding:
{
  "claim": "Romantic love theme often transforms into loss or longing in song arc",
  "pattern": "verse1(romantic) -> bridge(longing) -> chorus(loss-acceptance)",
  "frequency": "65% of 500-song corpus",
  "confidence": 0.82
}

       ↓ Create relationship edge

lexicon/core.json:
{
  "id": "rel_001",
  "source_theme": "theme_love_romantic",
  "target_theme": "theme_loss",
  "relation_type": "transforms_into",
  "strength": 0.82,
  "narrative": "Romantic love often transitions to loss or longing in song structure",
  "typical_section": "verse→bridge→chorus arc",
  "source_findings": ["pattern-linguist#finding_017"]
}
```

### Rule 4: Authenticity Markers → Quality Filters

**From**: Values-stewards or semantic-cartographers analyzing what makes lyrics "feel real"  
**Finding Type**: Authenticity signals (e.g., "Genuine love songs have high vulnerability markers")

**Mapping**:
```
Finding:
{
  "claim": "Authentic love lyrics combine high pronoun 'I' ratio (>0.3) with emotional contrast words",
  "markers": ["pronoun_i_ratio > 0.3", "contrast_words present", "sensory_details present"],
  "corpus_analysis": "500 highly-rated songs",
  "confidence": 0.75
}

       ↓ Add to theme authenticity_markers

lexicon/core.json theme entry:
{
  "id": "theme_love_001",
  "authenticity_markers": [
    { "marker": "pronoun_i_ratio", "threshold": "> 0.3", "weight": 1.0 },
    { "marker": "contrast_words_present", "weight": 0.8 },
    { "marker": "sensory_details_present", "weight": 0.7 }
  ],
  "source_findings": ["values-steward#finding_008"]
}
```

### Rule 5: Genre & Era Variants → Evolution Tracking

**From**: Style-archeologists analyzing genre/temporal variation  
**Finding Type**: Genre convention, era evolution (e.g., "Love song vulnerability emphasis shifted 2015+")

**Mapping**:
```
Finding:
{
  "claim": "Pre-2015 love songs emphasize commitment; 2015+ emphasize vulnerability",
  "methodology": "analyzed 500 top songs per era",
  "metrics": {
    "pre_2015": { "commitment_ratio": 0.7, "vulnerability_ratio": 0.3 },
    "post_2015": { "commitment_ratio": 0.35, "vulnerability_ratio": 0.65 }
  },
  "confidence": 0.85
}

       ↓ Add era evolution to theme

lexicon/core.json theme entry:
{
  "id": "theme_love_001",
  "era_evolution": {
    "pre_2015": {
      "style": "narrative-commitment",
      "emphasis": "commitment-and-partnership",
      "word_preference": ["together", "forever", "promise"],
      "confidence": 0.82
    },
    "post_2015": {
      "style": "reflective-vulnerability",
      "emphasis": "emotional-honesty",
      "word_preference": ["broken", "scared", "alone", "real"],
      "confidence": 0.85
    }
  },
  "source_findings": ["style-archaeologist#finding_021"]
}
```

### Rule 6: Semantic Relationships → Cross-Domain Links

**From**: Latent-geometers or semantic-cartographers analyzing embedding space  
**Finding Type**: Semantic similarity (e.g., "Love and hope sit near each other in semantic space")

**Mapping**:
```
Finding:
{
  "claim": "Love and hope are semantically close (cosine_similarity=0.73) in embedding space",
  "method": "analyzed 384-dim semantic embeddings of 500 themes",
  "complementary_themes": [
    { "theme": "hope", "similarity": 0.73 },
    { "theme": "belief", "similarity": 0.68 }
  ]
}

       ↓ Add semantic neighbor links

lexicon/core.json theme entry:
{
  "id": "theme_love_001",
  "semantic_neighbors": [
    { "theme_id": "theme_hope", "similarity": 0.73, "relation": "complements" },
    { "theme_id": "theme_belief", "similarity": 0.68, "relation": "requires" }
  ],
  "source_findings": ["latent-geometer#finding_012"]
}
```

---

## Theme Confidence Scoring

When adding new themes to lexicon, confidence comes from:

| Factor | Weight | Scoring |
|--------|--------|---------|
| Corpus size | 0.3 | >500 songs = 0.9; <100 = 0.6 |
| Methodology rigor | 0.3 | Clustering = 0.8; keyword = 0.5 |
| Cross-team agreement | 0.2 | 2+ teams agree = +0.1 |
| Stability (cluster consistency) | 0.2 | >0.9 stability = 0.9; <0.7 = 0.6 |

**Example**: Love theme
- Corpus: 500 songs (0.9)
- Clustering methodology (0.8)
- 2 teams identified independently (+0.1)
- Cluster stability: 0.92 (0.9)
- **Final confidence**: 0.9*0.3 + 0.8*0.3 + 0.1*0.2 + 0.9*0.2 = 0.85

---

## Lexicon Building Timeline

### Week 2 (Jan 11-17) – Foundation
- Semantic-cartographers submit 7 love-related themes + 40 sub-themes
- Pattern-linguists submit 15+ structural themes (meter, rhyme scheme types)
- Style-archeologists submit 10+ genre themes
- **Target**: 60+ themes in lexicon, all unverified

### Week 3 (Jan 18-24) – Expansion
- All 8 teams contribute theme variations and relationships
- Values-stewards add authenticity markers
- Latent-geometers map semantic relationships
- **Target**: 120+ themes with relationships

### Week 4+ (Jan 25+) – Refinement
- Contradictions resolved, confidence scores updated
- Authenticity markers validated against real generations
- Era evolution tracked
- **Target**: 200+ themes, 60%+ verified

---

## Integration Checklist

When onboarding new themes:

- [ ] Theme has unique ID (format: `theme_[domain]_[name]_[index]`)
- [ ] Description auto-generated or manually written
- [ ] Confidence score justified by corpus size + methodology
- [ ] Source findings linked
- [ ] Word clusters defined (if applicable)
- [ ] Related themes identified
- [ ] Authenticity markers added (if applicable)
- [ ] Genre/era variants captured
- [ ] No duplicate themes (search existing by name)
- [ ] Contradiction check (conflicts with existing themes?)
- [ ] Added with `verified=false` (wait for weekly audit)

---

## Using Lexicon During Generation

Generator accesses lexicon at `/predict` time:

```python
# Example: Generate lyric about love with modern style
context = {
  "theme": "theme_love_romantic_001",
  "era": "post_2015",
  "authenticity": True
}

# Generator retrieves:
theme = lexicon["themes"]["theme_love_romantic_001"]
word_clusters = [theme["word_clusters"]]  # Get desired vocabulary
markers = theme["authenticity_markers"]  # Quality gates
era_style = theme["era_evolution"]["post_2015"]  # Modern style

# Generate with these constraints...
```

---

## Lexicon Versioning

- **Version 1.0**: Initial framework (Jan 2026)
- **Version 1.1**: First 60 themes + relationships (Week 2)
- **Version 1.2**: Expanded to 120 themes (Week 3)
- **Version 2.0**: Full HERMES integration + cross-regional linking (Week 4+)

---

**Spec Version**: 1.0  
**Last Updated**: 2026-01-04  
**Status**: Ready for research teams (Week 2 go-live)
