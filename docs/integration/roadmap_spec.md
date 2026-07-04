# HERMES Brain Region: roadmap.json

**Integration specification for research findings → future generation planning**

---

## Overview

`roadmap.json` tracks **knowledge gaps and generation growth paths**. It answers: "What do we still need to learn to improve lyric generation? Which findings should we prioritize next?"

This region feeds the research teams' planning — telling them where their discoveries will have the most impact.

Example entries:
- "We understand love themes well (92% coverage), but joy themes poorly (34%). Priority: Joy sub-theme discovery"
- "Emotional authenticity ratings are improving (0.72 → 0.78), but story coherence declining. Action: Investigate narrative constraint impact"
- "Hip-hop generation at 0.65 effectiveness; need decision-cartographer rules for flow + rhyme trade-off"

---

## Structure Example

```json
{
  "version": "1.0",
  "roadmap": {
    "coverage_gaps": [
      {
        "id": "gap_joy_subdomain_001",
        "domain": "theme",
        "finding": "Joy theme coverage only 34% (3/9 sub-themes characterized)",
        "priority": "high",
        "impact": "Generator struggles with uplifting lyrics; fallback to love/celebration",
        "assigned_team": "semantic-cartographers",
        "target_week": 2,
        "target_metric": "joy_theme_coverage > 80%",
        "status": "awaiting_week_2_submission"
      }
    ],
    "quality_improvements": [
      {
        "id": "qual_story_coherence_001",
        "metric": "narrative_coherence_score",
        "current": 0.62,
        "target": 0.80,
        "hypothesis": "Longer-form lyrics need decision rules connecting verses to chorus semantically",
        "assigned_team": "decision-cartographers",
        "target_week": 3,
        "status": "research_in_progress"
      }
    ],
    "generation_effectiveness": [
      {
        "id": "eff_hiphop_001",
        "genre": "hip-hop",
        "current_score": 0.65,
        "target_score": 0.85,
        "bottleneck": "Flow + rhyme complexity trade-off not yet modeled",
        "assigned_team": "decision-cartographers + phonetic-embeddors",
        "target_week": 4,
        "status": "awaiting_phonetic_findings"
      }
    ],
    "discovered_opportunities": [
      {
        "id": "opp_cross_cultural_001",
        "opportunity": "Love expressions vary significantly by culture/region (preliminary finding)",
        "potential_impact": "Unlock localized generation for 10+ languages/cultures",
        "current_status": "early_exploration",
        "assigned_team": "semantic-cartographers + style-archeologists",
        "target_week": 5,
        "confidence": "medium"
      }
    ]
  }
}
```

---

## Finding-to-Roadmap Mapping Rules

### Rule 1: Coverage Gaps

**From**: Any team identifying underrepresented categories  
**Finding**: "We've characterized love, loss, longing themes well. Joy theme has only 3/9 sub-themes defined"

**Mapping**:
```
→ Add to roadmap.coverage_gaps:
{
  "domain": "theme",
  "finding": "Joy theme coverage 34% (3/9 sub-themes)",
  "priority": "high",
  "impact": "Generator struggles with uplifting lyrics",
  "assigned_team": "semantic-cartographers",
  "target_metric": "joy_theme_coverage > 80%"
}
```

### Rule 2: Quality Degradation Signals

**From**: Librarian system running weekly audits  
**Finding**: "Narrative coherence score dropped from 0.72 (week 2) → 0.62 (week 3); story-to-chorus connections failing"

**Mapping**:
```
→ Add to roadmap.quality_improvements:
{
  "metric": "narrative_coherence_score",
  "current": 0.62,
  "target": 0.80,
  "hypothesis": "Longer-form lyrics need semantic bridges",
  "assigned_team": "decision-cartographers",
  "target_week": 4
}
```

### Rule 3: Genre/Persona Effectiveness Gaps

**From**: Generation logs showing low scores in specific contexts  
**Finding**: "Hip-hop generation scores 0.65 (below target 0.85). Root cause: Flow-rhyme trade-off not modeled"

**Mapping**:
```
→ Add to roadmap.generation_effectiveness:
{
  "genre": "hip-hop",
  "current_score": 0.65,
  "target_score": 0.85,
  "bottleneck": "Flow + rhyme complexity trade-off",
  "assigned_team": "decision-cartographers + phonetic-embeddors"
}
```

### Rule 4: Research Opportunities

**From**: Teams discovering patterns with wider potential  
**Finding**: "Preliminary: Love expressions vary significantly by culture. This could unlock localized generation"

**Mapping**:
```
→ Add to roadmap.discovered_opportunities:
{
  "opportunity": "Love expressions vary by culture/region",
  "potential_impact": "Localized generation for 10+ languages",
  "assigned_team": "semantic-cartographers + style-archeologists",
  "confidence": "medium"
}
```

---

## Roadmap Planning Cycle

### Weekly (Monday AM)

**Librarian system generates report**:
1. Calculate theme coverage % (how many sub-themes characterized?)
2. Measure quality metrics (authenticity, coherence, effectiveness per genre)
3. Identify gaps (themes < 70% coverage, metrics < target)
4. Compute impact (how much would closing gap help generation?)
5. Assign priorities + teams + target weeks

**Example output**:
```
COVERAGE GAPS:
  Joy theme: 34% coverage → HIGH priority → semantic-cartographers, target week 3

QUALITY GAPS:
  Story coherence: 0.62 vs target 0.80 → MEDIUM priority → decision-cartographers, target week 4
  Hip-hop effectiveness: 0.65 vs target 0.85 → HIGH priority → mixed team, target week 4

OPPORTUNITIES:
  Cross-cultural love variations (early exploration) → MEDIUM priority, weeks 5+
```

### Weekly Team Sync (Tuesday)

Teams review roadmap assignments:
- What gaps was I assigned to close?
- What's my target metric / week?
- What findings do I need from other teams to complete this?
- Am I on track?

### Weekly Audit (Wed-Thu)

Librarian cross-checks:
- Are assigned teams making progress?
- Are new gaps emerging?
- Do priorities need updating?
- Update roadmap status to: `research_in_progress`, `awaiting_findings`, `on_track`, `at_risk`

---

## Roadmap Metrics to Track

### Coverage

```
Coverage % = (# sub-themes / features characterized) / (# expected)

Theme coverage:
  Love: 100% (7/7 sub-themes)
  Loss: 85% (6/7)
  Joy: 34% (3/9)  ← GAPS HERE

Genre coverage:
  Pop: 95%
  Hip-hop: 60%  ← GAPS HERE
  Country: 72%

Persona coverage:
  pop-tunesmith: 100%
  poet-lyricist: 80%
  experimental: 40%  ← GAPS HERE
```

### Quality Trends

```
Metric: authenticity_score (how "real" do generated lyrics feel?)
  Week 2: 0.68
  Week 3: 0.72 ← IMPROVING
  Target: 0.85

Metric: narrative_coherence_score
  Week 2: 0.72
  Week 3: 0.62 ← DEGRADING
  Target: 0.80
  Action: Investigate
```

### Effectiveness by Genre/Persona

```
Genre/Persona pairs ranked by generation quality:

1. Love + pop-tunesmith: 0.91 (excellent)
2. Love + poet-lyricist: 0.87 (good)
3. Loss + poet-lyricist: 0.84 (good)
...
15. Joy + any persona: 0.56 (poor) ← PRIORITY
16. Hip-hop + storyteller: 0.65 (poor) ← PRIORITY
```

---

## Impact Calculation

When assigning work, roadmap estimates impact:

```
Impact Score = (# of generation attempts using this finding)
             × (quality gain if finding exists)
             × (ease of improvement)

Example: Joy sub-theme discovery
  # attempts/week in joy context: 50
  Quality gain if exists: +0.25 (0.56 → 0.81)
  Ease: moderate (semantic-cartographers know how)
  → Impact Score: 50 × 0.25 × 0.8 = 10 quality-points-per-week gained
  
  → HIGH PRIORITY
```

---

## Roadmap Evolution Timeline

### Week 2 (Jan 11-17)
- Initial roadmap built on schema + baseline coverage
- All 8 teams assigned initial research directions
- Quality baseline established (week 2 metrics become reference)

### Week 3 (Jan 18-24)
- Gaps emerging: joy, experimental persona, hip-hop
- Quality alert: narrative coherence dropping
- Teams adjust: semantic-cartographers focus on joy, decision-cartographers on story rules

### Week 4 (Jan 25-31)
- Coverage improving: joy theme reaches 80%, hip-hop effectiveness 0.78
- New opportunity identified: cross-cultural variations
- Roadmap extends to week 5+

### Week 5+ (Feb 1+)
- Continuous refinement: chase bottlenecks, capture opportunities
- Monthly roadmap reviews: what did we learn? Adjust next month's priorities

---

## Roadmap Integration Points

Roadmap is **north star for team planning**:

```
Roadmap says: "Joy theme coverage too low"
       ↓
Semantic-cartographers submit findings
       ↓
Librarian ingests + indexes findings
       ↓
Weekly audit: joy coverage now 65% (was 34%), trending toward target
       ↓
Update roadmap: "Joy coverage 65% → MEDIUM priority (was HIGH)" 
       ↓
Roadmap surfaces next gap (e.g., "experimental persona not yet characterized")
```

---

## Integration Checklist

- [ ] Coverage gaps identified (theme, genre, persona, occasion)
- [ ] Quality metrics tracked (authenticity, coherence, effectiveness)
- [ ] Priority levels assigned (HIGH/MEDIUM/LOW)
- [ ] Impact estimated (how much will closing this help overall?)
- [ ] Team + week assigned
- [ ] Target metric defined (e.g., "joy_coverage > 80%")
- [ ] Status tracked (awaiting_findings, research_in_progress, on_track, at_risk)
- [ ] Opportunities logged (future research areas)

---

## Key Outputs

This region feeds:
- **Weekly team briefs** (what to research this week)
- **Quarterly roadmap planning** (multi-month research strategy)
- **Monthly steering reviews** (are we on track to full HERMES integration?)

---

**Spec Version**: 1.0  
**Last Updated**: 2026-01-04  
**Status**: Ready to track research progress (Week 2 go-live)
