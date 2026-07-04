# HERMES Brain Region: crossroads.json

**Integration specification for research findings → generation decision routing**

---

## Overview

`crossroads.json` is the **decision logic layer**. It answers: "Given this context (theme, persona, occasion, genre), which beliefs/patterns/lexicon should guide generation?"

It's not data storage—it's **routing rules** that wire together all the other brain regions into coherent decision flows.

Example decisions:
- "If theme=love AND persona=pop-tunesmith AND occasion=love-declaration → use high repetition + simple rhymes"
- "If genre=rap AND persona=storyteller → use metaphor-dense vocabulary + complex rhyme schemes"
- "If occasion=breakup-song AND genre=country → emphasize regret + nostalgia themes"

**Decision-cartographers** own this region. They synthesize findings from all teams into decision rules.

---

## Structure Example

```json
{
  "version": "1.0",
  "decisions": [
    {
      "id": "decision_love_pop_tunesmith_001",
      "name": "love-pop-tunesmith-declaration",
      "description": "Generate upbeat love declaration as commercial pop",
      "confidence": 0.88,
      "conditions": {
        "theme": ["romantic-love"],
        "persona": ["pop-tunesmith"],
        "occasion": ["love-declaration"],
        "genres": ["pop", "teen-pop", "dance-pop"],
        "optional_emotion": "celebratory"
      },
      "routing": {
        "lexicon_theme": "theme_love_romantic_001",
        "lexicon_word_clusters": ["desire-language", "commitment-language"],
        "belief_rhyme_scheme": "belief_002:AABB-preference",
        "pattern_pack": "pattern_pop_verse_4_4_aabb_001",
        "authenticity_override": false,  // Commercial pop ≠ authentic vulnerability
        "repetition_target": 0.35,
        "metaphor_density": 0.05,
        "emotional_intensity": "medium-high"
      },
      "source_findings": [
        "decision-cartographer#finding_012",
        "style-archaeologist#finding_028"
      ],
      "contradictions_resolved": [],
      "quality_gate": "pop_effectiveness_threshold_0.8+",
      "last_updated": "2026-01-18"
    }
  ]
}
```

---

## Finding-to-Decision Mapping Rules

### Rule 1: Theme × Persona × Occasion → Decision Node

**From**: Decision-cartographers synthesizing all team findings  
**What**: Each combination of (theme, persona, occasion, genre) needs 1+ decision rules

**Mapping**:
```
Finding: "Love-pop-tunesmith pairs should use high repetition (0.35), simple vocabulary (grade 7),
          AABB rhyme scheme, and strong hooks"

       ↓ Create decision rule

crossroads.json:
{
  "id": "decision_love_pop_tunesmith_001",
  "conditions": {
    "theme": ["romantic-love"],
    "persona": ["pop-tunesmith"],
    "occasion": ["love-declaration"]
  },
  "routing": {
    "repetition_target": 0.35,
    "vocabulary_grade_level": 7,
    "rhyme_scheme": "AABB",
    "hook_emphasis": "high"
  }
}
```

### Rule 2: Contradiction Resolution → Decision Choices

**From**: When teams contradict, decision-cartographers design choice logic  
**What**: Route by context instead of picking one "winner"

**Example**:
```
Contradiction: 
  - Semantic-cartographer: "Authentic love songs need vulnerability markers"
  - Style-archaeologist: "Commercial pop emphasizes perfect production, not raw emotion"

       ↓ Create decision rule for each use-case

crossroads.json:
{
  "id": "decision_love_authentic_vs_commercial",
  "name": "authenticity-vs-commercial-routing",
  "conditions": {
    "theme": ["romantic-love"]
  },
  "routing": {
    "if_persona_is_poet_lyricist": {
      "authenticity_override": true,
      "use_vulnerability_markers": true,
      "rejection_tolerance": 0.2  // Allow more failed generations in pursuit of authenticity
    },
    "if_persona_is_pop_tunesmith": {
      "authenticity_override": false,
      "use_vulnerability_markers": false,  // Paradoxically, this feels MORE authentic to pop listeners
      "polish_emphasis": "high",
      "quality_gate": "commercial_appeal_threshold_0.85+"
    }
  }
}
```

### Rule 3: Quality Gates

**From**: Values-stewards identifying quality thresholds  
**What**: When should generation accept vs reject output?

**Mapping**:
```
Finding: "Love songs with strong vulnerability markers (pronoun_i > 0.3, contrast present) 
          are rated 0.88 authenticity; without markers, 0.52"

       ↓ Add quality gate to decisions

crossroads.json decision routing:
{
  "quality_gate": "authenticity_threshold_0.70+",
  "gate_rules": [
    { "metric": "pronoun_i_ratio", "target": "> 0.3", "weight": 0.5 },
    { "metric": "contrast_words", "target": "present", "weight": 0.3 },
    { "metric": "sensory_details", "target": "present", "weight": 0.2 }
  ]
}
```

### Rule 4: Multi-Modal Routing

**From**: When multiple routes equally valid, choose by priority  
**What**: Rank which constraints matter most

**Example**:
```
Finding: "When topic=love in hip-hop, rappers prioritize:
  1. Rhyme complexity (multisyllable, internal rhymes)
  2. Flow authenticity (match rapper's natural cadence)
  3. Theme authenticity (personal vulnerability)
  4. Genre-specific vocabulary (use hip-hop lexicon)"

       ↓ Encode as priority-weighted decision

crossroads.json:
{
  "id": "decision_love_hiphop_rappers",
  "routing": {
    "priority": [
      { "weight": 0.4, "constraint": "rhyme_complexity_high" },
      { "weight": 0.3, "constraint": "flow_authenticity" },
      { "weight": 0.2, "constraint": "theme_vulnerability" },
      { "weight": 0.1, "constraint": "genre_vocabulary" }
    ]
  }
}
```

---

## Decision Taxonomy

Decision-cartographers should create rules for:

### By Theme
- Love (romantic, loss, longing, self-love, family, platonic)
- Joy (celebration, pride, achievement, gratitude)
- Sadness (grief, regret, nostalgia, loneliness)
- Anger (protest, frustration, betrayal)
- Growth (self-discovery, overcoming, transformation)
- [etc. for all 7+ themes]

### By Persona
- pop-tunesmith, poet-lyricist, storyteller, experimental
- hip-hop-rapper, country-balladeer, r&b-crooner, metal-lyricist
- [etc. all personas from personas.json]

### By Occasion
- wedding-song, breakup-song, party-anthem, protest-song
- love-declaration, introspection, self-discovery, triumph
- [etc. all occasions from occasionPacks.json]

### By Genre
- pop, rock, hip-hop, r&b, country, indie, electronic, metal

### By Combination
- love + pop-tunesmith + love-declaration + pop
- loss + poet-lyricist + breakup-song + indie
- social-justice + rapper + protest-song + hip-hop
- [etc. combinations where all 4 dimensions defined]

---

## Confidence Scoring

Decision confidence = how well does this routing actually produce good lyrics?

| Factor | Weight |
|--------|--------|
| Team agreement (how many teams support this routing?) | 0.3 |
| Real-world effectiveness (generation success rate) | 0.3 |
| Contradiction-free (is this routing conflict-free?) | 0.2 |
| Coverage (does this combination occur in real data?) | 0.2 |

---

## Using Decisions During Generation

Generator selects decision at `/predict` time:

```python
# Example: Generate breakup song as poet-lyricist in indie genre
context = {
  "theme": "loss",
  "persona": "poet-lyricist",
  "occasion": "breakup-song",
  "genre": "indie"
}

# Finds matching decision:
decision = crossroads.find_decision(
  theme=context["theme"],
  persona=context["persona"],
  occasion=context["occasion"],
  genre=context["genre"]
)

# Applies routing:
# - Use lexicon themes: loss, vulnerability, self-discovery
# - Use beliefs: authentic love songs need vulnerability markers
# - Use word_preferences from poet-lyricist persona
# - Use patterns from indie genre
# - Target authenticity_score > 0.80
# - Emphasize metaphor and literary devices

# Generate with these routing rules in force...
```

---

## Handling Decision Ambiguity

When multiple decisions apply or none match exactly:

1. **Exact match** (all 4 dimensions): Use that decision, highest confidence
2. **Partial match** (3 dimensions): Use, but lower confidence; alert on ambiguity
3. **Subset match** (2 dimensions): Use + cascade to more specific dimensions
4. **No match**: Use default fallback decision + escalate to decision-cartographers

---

## Integration Checklist

- [ ] Decision has unique ID
- [ ] Conditions clearly defined (theme, persona, occasion, genre)
- [ ] Routing rules specific + measurable
- [ ] Quality gates defined (when to reject vs accept output)
- [ ] Contradictions resolved (or logged with resolution strategy)
- [ ] Source findings linked
- [ ] Confidence score from team agreement + effectiveness data
- [ ] Priority weights clear (when multiple constraints conflict)
- [ ] Not redundant with existing decision

---

## Timeline

- **Week 2**: 10-15 core decisions (love × pop-tunesmith, love × poet, etc.)
- **Week 3**: 40+ decisions covering major theme × persona × occasion combos
- **Week 4**: 100+ decisions, full decision tree operational
- **Week 4+**: Real-time refinement as generation data accumulates

---

## Escalation Path

If a decision produces bad results in real generation:

1. **Log** the failure: what decision fired, what output, why it failed
2. **Analyze** root cause: Is the decision logic wrong, or the underlying beliefs/patterns?
3. **Propose fix**: Decision-cartographer + relevant team (e.g., values-stewards if authenticity failed)
4. **A/B test**: New decision vs old decision on real user data
5. **Update** and redeploy

---

**Spec Version**: 1.0  
**Last Updated**: 2026-01-04  
**Status**: Ready for decision-cartographers to synthesize findings
