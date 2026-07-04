# Research Contradiction Resolution Log

**When research teams contradict each other, how we resolve and why**

---

## Overview

As the 8 research teams discover findings about lyric generation, contradictions will emerge:

- Pattern-linguists say "meter X is optimal for love songs"
- Phonetic-embeddors say "meter X causes pronunciation issues"
- Style-archeologists say "meter X went out of style in 2010"

**This document tracks**:
1. What contradictions were found
2. Which teams disagreed
3. How we resolved it (priority, weighted blend, or domain split)
4. Why that decision serves the model better
5. Audit trail for future reference

---

## Resolution Strategies

### Strategy 1: Domain Specialization

**When**: Teams have non-overlapping expertise domains.

**Example**: 
- Pattern-linguist finding: "AABB rhyme scheme in 80% of pop songs"
- Phonetic-embedder finding: "AABB requires vowel constraint X"
- **Resolution**: Both true; phonetic-embedder finds the *how*, pattern-linguist finds the *what*.
- **Decision**: Store both; model uses phonetic constraint + pattern frequency together.
- **Confidence**: High (no real contradiction)

### Strategy 2: Recency Wins

**When**: Teams contradict on *current* vs *historical* state.

**Example**:
- Style-archaeologist: "Chorus typically 4 lines pre-2015"
- Modern semantic-cartographer: "Chorus now typically 8 lines (2020+)"
- **Resolution**: Both valid; genre shifted.
- **Decision**: Weigh recent findings 3x; keep historical for context.
- **Confidence**: High (clear temporal boundary)

### Strategy 3: Use-Case Routing

**When**: Both findings are correct, but apply to different model use-cases.

**Example**:
- Decision-cartographer (writing for 13yo audience): "Use 6-syllable lines, simple rhymes"
- Decision-cartographer (writing for 25yo audience): "Use 8-10 syllable lines, complex rhymes"
- **Resolution**: Both valid; model routes by *persona context*.
- **Decision**: Store both; crossroads.json decides which to activate.
- **Confidence**: High (clear routing rule)

### Strategy 4: Quality Threshold

**When**: One finding is lower confidence or from smaller corpus.

**Example**:
- Semantic-cartographer (500-song corpus): "Love theme clusters into 7 sub-themes"
- Values-steward (auditing the 500-song corpus): "The 7 sub-themes are driven by 12% bias toward male artists"
- **Resolution**: Both true; but bias must be corrected.
- **Decision**: Accept 7 sub-themes; add bias correction weight in lexicon/core.json.
- **Confidence**: Medium (requires validation on larger corpus)

### Strategy 5: Weighted Blend

**When**: Both findings are equally valid, but differ in degree.

**Example**:
- Latent-geometer: "Semantic vector space has 42 stable clusters"
- Latent-geometer (different model): "Semantic vector space has 38 stable clusters"
- **Resolution**: Both methods valid; small N differences expected.
- **Decision**: Use 40 as consensus; weight first finding 0.6, second 0.4.
- **Confidence**: High (statistical uncertainty captured)

### Strategy 6: Escalate to Decision-Cartographers

**When**: Contradiction is fundamental and requires model design choice.

**Example**:
- Pattern-linguist: "Quatrain structure enables better rhyme flow"
- Semantic-cartographer: "Free verse enables better semantic depth"
- **Resolution**: Can't be both 100% true for all songs.
- **Decision**: Flag for decision-cartographers; create routing rule in crossroads.json.
  - "If persona='experimental' → free verse bias"
  - "If persona='classic' → quatrain bias"
- **Confidence**: Medium (requires designer input)

---

## Resolution Log Template

```
### [Date] – [Finding A Title] vs [Finding B Title]

**Teams Involved**: [Team 1], [Team 2]

**Finding A** (Team 1):
- Claim: [specific claim]
- Source/Confidence: [confidence level, size of corpus, method]
- Impact: [how this affects lyric generation]

**Finding B** (Team 2):
- Claim: [specific claim]
- Source/Confidence: [confidence level, size of corpus, method]
- Impact: [how this affects lyric generation]

**Contradiction**: [Explain the core disagreement]

**Resolution Strategy**: [Choose from above: Domain Specialization / Recency / Use-Case / Quality / Weighted Blend / Escalate]

**Decision**: 
- Accept: [which finding(s)]
- Reject: [which finding(s)]
- Blend: [how they're weighted/combined]
- Route: [if use-case split: which use-case gets which finding]

**Justification**: [Why this serves the model best]

**Implementation**:
- Update to: [which JSON region(s): beliefs, crossroads, lexicon, etc.]
- Audit check: [what validation confirms this works]

**Resolved**: [date], **Confidence**: [Low / Medium / High]
```

---

## Active Resolutions

*(None yet — waiting for first research findings Week 2)*

---

## Historical Resolutions

### 2026-01-04 – Infrastructure Initialization

**Status**: Complete

All 8 research teams briefed on:
- Output format (findings.jsonl, fields required)
- Contradiction expectations (will happen, is normal)
- Resolution process (this document, weekly audits)
- HERMES integration mapping (which findings feed which brain regions)

**Key Decisions Made**:
1. Contradiction graph will be built automatically during ingestion
2. Librarian system flags contradictions for weekly audit
3. Values-stewards have veto on quality/bias concerns
4. Decision-cartographers have final say on routing logic
5. All resolutions logged here + findings.db for audit trail

**Confidence**: High (all teams aligned)

---

## Decision Authority Hierarchy

When a contradiction needs resolution:

1. **Automatic Resolution** (no human needed)
   - Domain specialization: both findings valid, different domains → store both
   - Recency clear: temporal boundary obvious → weight recent finding higher
   - Quality clear: one source much smaller/lower confidence → accept higher confidence

2. **Audit Review** (weekly, librarian system)
   - Flag contradictions with unclear domain split
   - Check for bias/quality concerns
   - Recommend strategy to decision-cartographers

3. **Decision-Cartographers** (design authority)
   - Resolve contradictions that require model design choice
   - Create routing rules (crossroads.json)
   - Decide confidence weights

4. **Values-Stewards** (quality authority)
   - Veto any decision that introduces bias
   - Challenge corpus size / sampling methodology
   - Request re-validation of high-impact findings

5. **Librarian System** (executive summary)
   - Document all resolutions
   - Track decision confidence
   - Alert if pattern of contradictions suggests deeper issue

---

## Monthly Review

**First Review**: Week 3 (after Week 2 findings arrive)

Each month, Librarian system will review:
- How many contradictions emerged
- Which teams contributed to most contradictions
- Which resolution strategies worked best
- Confidence trends (improving or degrading?)
- Recommend adjustments to team briefs or integration specs

---

## When Resolution Fails

If a contradiction cannot be resolved (teams equally confident, no routing rule possible):

1. **Freeze both findings** in vector DB but mark `resolved=false`
2. **Escalate** to kudbee-music steering committee
3. **Option A**: Commission new research (larger corpus, different methodology)
4. **Option B**: Accept permanent ambiguity, document in crossroads.json
5. **Option C**: Choose one direction, document the tradeoff

---

## Lessons Learned

*(To be filled as resolutions accumulate)*

- Pattern observed: [Description]
- How we adapted: [What changed in process]
- Result: [Outcome]

---

**Last Updated**: 2026-01-04 (Infrastructure initialization)
**Next Audit**: 2026-01-11 (Week 2 go-live, first contradictions expected)
