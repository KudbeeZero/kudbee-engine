# HERMES Brain Region: beliefs.json

**Integration specification for research findings → core beliefs**

---

## Overview

`beliefs.json` is the HERMES belief system — the foundational knowledge that shapes every lyric generation decision. Research findings flow here to update what the model *believes about* lyric generation.

**Structure**:
```json
{
  "version": "1.0",
  "beliefs": [
    {
      "id": "belief_001",
      "domain": "rhyme",
      "claim": "Feminine rhymes feel more playful than masculine rhymes",
      "confidence": 0.85,
      "evidence": ["semantic-cartographer#finding_042", "style-archaeologist#finding_018"],
      "applies_to": ["pop", "indie", "rap"],
      "contradicted_by": [],
      "last_updated": "2026-01-18",
      "source_teams": ["semantic-cartographers", "style-archeologists"]
    }
  ]
}
```

---

## Finding-to-Belief Mapping Rules

### Rule 1: Semantic Findings → Emotional Beliefs

**From**: Semantic-cartographers  
**Finding Type**: Semantic theme cluster (e.g., "Love clusters into 7 sub-themes")

**Mapping**:
```
Finding: "Love theme splits into: romantic, loss, longing, transformation, self-love, family, platonic"
       ↓ Extract semantic structure
Belief: "Love expressions have 7 distinct emotional sub-domains"
       ↓ Add confidence (from team's corpus size)
beliefs.json: 
{
  "domain": "theme",
  "claim": "Love expressions have 7 distinct emotional sub-domains: romantic, loss, longing, transformation, self-love, family, platonic",
  "confidence": 0.92,  // 500-song corpus
  "applies_to": ["all"]
}
```

### Rule 2: Phonetic Findings → Sound Beliefs

**From**: Phonetic-embeddors  
**Finding Type**: Phonetic constraint or pattern (e.g., "Vowel X fits rhyme Y")

**Mapping**:
```
Finding: "IPA /ɔɪ/ (oi sound) creates strongest rhyme with /aɪ/ (ai sound)"
       ↓ Extract phonetic relationship
Belief: "/ɔɪ/ rhymes strongest with /aɪ/ – use in same line pairs"
       ↓ Flag use-case (when does this matter?)
beliefs.json:
{
  "domain": "phonetic",
  "claim": "/ɔɪ/ rhymes strongest with /aɪ/ – use in same line pairs",
  "confidence": 0.78,
  "applies_to": ["love", "joy", "choice themes"],
  "constraints": {
    "syllables": "stressed syllable must be in rhyme position",
    "genres": ["pop", "rock"],
    "avoid": ["hip-hop with complex multisyllable rhymes"]
  }
}
```

### Rule 3: Pattern Findings → Structural Beliefs

**From**: Pattern-linguists  
**Finding Type**: Meter template, rhyme scheme, section structure

**Mapping**:
```
Finding: "AABB rhyme scheme in 80% of successful pop songs, ABAB in 70%"
       ↓ Extract preference + frequency
Belief: "AABB and ABAB rhyme schemes both high-success; AABB feels more direct"
       ↓ Add constraint on when each applies
beliefs.json:
{
  "domain": "structure",
  "claim": "AABB rhyme scheme creates stronger closing impact; ABAB creates flow",
  "confidence": 0.88,  // 80% / 70% frequency
  "applies_to": ["verse", "chorus"],
  "routing": {
    "if_context": "pop + emotional_climax",
    "then_prefer": "AABB"
  }
}
```

### Rule 4: Style Findings → Genre Beliefs

**From**: Style-archeologists  
**Finding Type**: Genre convention, historical evolution, era signature

**Mapping**:
```
Finding: "Chorus length evolved: 4 lines (pre-2015) → 8 lines (2015+)"
       ↓ Extract historical boundary + trend
Belief: "Modern choruses (2015+) use 8 lines; older songs use 4 lines"
       ↓ Add routing decision (when to apply which)
beliefs.json:
{
  "domain": "style",
  "claim": "Modern choruses (2015+) favor 8-line structure; pre-2015 used 4-line",
  "confidence": 0.82,
  "temporal_boundary": "2015-01-01",
  "applies_to": ["chorus"],
  "routing": {
    "if_context": "current_year >= 2015 and persona.period == 'modern'",
    "then_prefer": "8-line chorus"
  }
}
```

### Rule 5: Quality Findings → Quality Beliefs

**From**: Values-stewards  
**Finding Type**: Quality threshold, bias detection, authenticity marker

**Mapping**:
```
Finding: "Love songs with specific vulnerability markers (pronoun 'I', contrast words) feel more authentic"
       ↓ Extract quality signal
Belief: "Authentic love songs use high pronoun-to-line ratio and include contrast"
       ↓ Add as quality gate, not hard rule
beliefs.json:
{
  "domain": "quality",
  "claim": "Authentic love songs use high 'I' pronoun ratio and include semantic contrast",
  "confidence": 0.75,  // Quality metric, not hard pattern
  "is_quality_gate": true,
  "applies_to": ["love"],
  "metric": {
    "pronoun_i_ratio": "> 0.3",
    "contrast_words_present": true
  }
}
```

### Rule 6: Decision Findings → Decision Rules

**From**: Decision-cartographers  
**Finding Type**: Model routing decision (when to use which strategy)

**Mapping**:
```
Finding: "When generating for persona='experimental', use 30% free verse, 70% structured"
       ↓ Extract decision rule directly
Belief: "Experimental personas prefer free verse with structural flexibility"
       ↓ Store as routing rule
beliefs.json:
{
  "domain": "decision",
  "claim": "Experimental personas prefer 30% free verse with 70% structural anchors",
  "confidence": 0.80,
  "routing": {
    "if_context": "persona.type == 'experimental'",
    "then_action": "use_free_verse_probability=0.3"
  }
}
```

### Rule 7: Mathematical Findings → Geometric Beliefs

**From**: Latent-geometers  
**Finding Type**: Vector space property, cluster stability, embedding geometry

**Mapping**:
```
Finding: "Semantic vector space has 42 stable clusters; 'love' cluster is 98% stable across models"
       ↓ Extract geometric property
Belief: "Semantic space has 42 stable clusters; love is most stable (0.98)"
       ↓ Use for query routing optimization
beliefs.json:
{
  "domain": "geometry",
  "claim": "Semantic vector space has 42 stable clusters; love cluster most stable (0.98)",
  "confidence": 0.92,
  "applies_to": ["semantic_search"],
  "optimization": {
    "n_clusters": 42,
    "most_stable_cluster": "love",
    "stability_score": 0.98
  }
}
```

---

## Belief Confidence Scoring

Confidence comes from research team's corpus size and methodology:

| Team Corpus Size | Confidence Score |
|------------------|------------------|
| < 100 examples | 0.6 – 0.7 (exploratory) |
| 100–500 examples | 0.75 – 0.85 (solid) |
| 500–1000 examples | 0.85 – 0.92 (high confidence) |
| > 1000 examples | 0.92 – 0.98 (very high) |
| Consensus (2+ teams) | +0.05 to +0.10 boost |
| Contradicted by other belief | -0.05 to -0.15 penalty |

---

## Belief Lifecycle

### Creation (Week 2+)
- Research team submits finding
- Librarian maps to belief template
- Assigned unique ID + initial confidence
- Added to beliefs.json with `verified=false`

### Validation (Weekly audit)
- Contradiction detection: does this contradict existing beliefs?
- Quality check: is confidence level justified?
- HERMES mapping: which generation context uses this belief?
- Result: `verified=true` or escalated to decision-cartographers

### Use (Generation time)
- Generator queries beliefs.json for context
- Routes by confidence + context + persona
- Logs which beliefs were consulted
- Feeds back to optimizer

### Evolution (Monthly review)
- Accumulate usage data
- Adjust confidence based on real-world generation quality
- Merge redundant beliefs
- Retire contradicted beliefs

---

## Integration Checklist

When onboarding a new team's findings to beliefs.json:

- [ ] All findings parsed and assigned IDs
- [ ] Mapped to belief template using rules above
- [ ] Confidence scores justified (corpus size + methodology)
- [ ] No duplicates with existing beliefs
- [ ] Contradictions flagged (logged in DECISIONS.md)
- [ ] Cross-team validation (does this align with other teams?)
- [ ] HERMES routing rules defined (when to use this belief)
- [ ] Quality audit passed (values-stewards sign-off)
- [ ] Added to beliefs.json with `verified=false` or `verified=true`

---

## Example beliefs.json (Week 2+)

```json
{
  "version": "1.0",
  "created": "2026-01-04",
  "beliefs": [
    {
      "id": "belief_001",
      "domain": "theme",
      "claim": "Love expressions have 7 distinct emotional sub-domains",
      "confidence": 0.92,
      "verified": false,
      "evidence": ["semantic-cartographer#finding_042"],
      "applies_to": ["all"],
      "contradicted_by": [],
      "sub_domains": ["romantic", "loss", "longing", "transformation", "self-love", "family", "platonic"],
      "source_teams": ["semantic-cartographers"],
      "last_updated": "2026-01-15"
    },
    {
      "id": "belief_002",
      "domain": "phonetic",
      "claim": "/ɔɪ/ rhymes strongest with /aɪ/ – use in same line pairs",
      "confidence": 0.78,
      "verified": false,
      "evidence": ["phonetic-embedder#finding_018"],
      "applies_to": ["love", "joy", "choice themes"],
      "routing": {
        "genres": ["pop", "rock"],
        "avoid": ["hip-hop with complex multisyllable rhymes"]
      },
      "source_teams": ["phonetic-embeddors"],
      "last_updated": "2026-01-15"
    }
  ],
  "metadata": {
    "total_beliefs": 2,
    "verified_beliefs": 0,
    "last_audit": "2026-01-15",
    "last_update": "2026-01-15"
  }
}
```

---

## Next Steps

- **Week 2** (Jan 11-17): First findings from semantic-cartographers and pattern-linguists
- **Week 3** (Jan 18-24): Full team submissions; beliefs.json reaches 50-100 entries
- **Weekly audits** (Monday AM): Verify new beliefs, detect contradictions, update routing
- **Generator integration** (Week 3+): beliefs.json actively used in `/predict` context

---

**Spec Version**: 1.0  
**Last Updated**: 2026-01-04  
**Status**: Ready for research teams (Week 2 go-live)
