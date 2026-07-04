# Research Phase Charter — Weeks 2-8

**8 Research Teams → Direct HERMES Integration**

---

## Team Definitions & Deliverables

| Team | Domain | HERMES Target | W2-3 Goal | W4-6 Goal | W7-8 Goal |
|------|--------|---|-----------|-----------|-----------|
| Pattern Linguists | Meter, rhyme schemes, syllable patterns | patternPacks | 50 patterns | 200 patterns | Synthesis + validation |
| Semantic Cartographers | Thematic coherence, narrative arcs | beliefs, lexicon | 50 themes | 200 themes | Integration lock-in |
| Phonetic Embeddors | Phoneme families, assonance, rhyme | lexicon, patternPacks | 50 clusters | 150 clusters | Production ready |
| Style Archeologists | Genre/era fingerprints | personas, patternPacks | 10 styles | 20 styles | Style library complete |
| Decision Cartographers | Narrative branching, contradictions | crossroads, roadmap | 30 decisions | 100 decisions | Full graph ready |
| Latent Geometers | Latent space geometry, semantic clusters | latent_space | 10 dimensions | 15 dimensions | Space mapped |
| Values Stewards | Brand voice, thematic values | beliefs, roadmap | 10 values | 15 values | Policy enforcement live |
| Librarian | Vector DB curation, query orchestration | vector_db | Ingest 500 findings | 3000 findings/week | 5000+ findings indexed |

---

## Weekly Cadence (Hardcoded)

### Monday (Week Start)
- Each team updates `docs/teams/[team_name].md` with weekly goal
- Librarian reads all goals → creates cross-team dependency map
- Teams identify blocking issues early

### Wednesday (Mid-Week)
- Teams submit findings batch (first 50-100 findings)
- Librarian vectorizes + detects contradictions
- Editorial spot-checks (10% sampling)

### Friday (Week End)
- All teams submit complete findings batch
- Librarian runs nightly ingestion pipeline
- Audit report generated
- Contradictions logged → routed to Decision Cartographers
- HERMES integration occurs (auto-merge if no conflicts)

### Saturday (Archive)
- Old findings archived
- Weekly report committed to `docs/EXECUTION_LOG.md`
- Next week prep begins

---

## Autonomy Rules (Teams Work Without Prompts)

### Each Team's Loop
1. **Generate 50-100 findings** targeting their HERMES region
2. **Format as JSON:** `{team, finding_id, domain, text, confidence, sources}`
3. **Submit to:** `research/findings/{team_name}_findings.jsonl`
4. **Librarian ingests** → vectorizes → indexes
5. **Editorial reviews** → approves or rejects
6. **If approved:** Auto-merge into HERMES region
7. **If rejected:** Return to team with feedback → iterate

### Conflict Resolution Protocol
- If Team A finds "love = happy" (0.8 confidence)
- And Team B finds "love = complex" (0.75 confidence)
- **Librarian detects:** confidence_diff = 0.05, semantic_overlap = 0.9
- **Routes to:** Decision Cartographers (build both interpretations into crossroads)
- **HERMES stores:** Both findings + edge in contradiction graph
- **Model uses:** Both at inference time (theme router picks one based on context)

### Escalation Rules
- **No response after 48h:** Alert lead researcher
- **Rejection rate >20%:** Team retrained by Editorial
- **Contradiction rate >10%:** Cross-team sync meeting (Librarian facilitates)
- **Quality score <0.6:** Findings archived, not indexed

---

## Research Team Meetings (Librarian Runs These)

### Daily Standup (10 min, async)
- Each team posts progress in `#research-standup` Slack channel
- Format: `[Team Name] ✅ N findings submitted, M approved, K conflicts detected`

### Weekly Sync (1 hour, W2-8 every Friday)
- All 8 teams + Librarian + Editorial attend (via agents)
- Agenda:
  1. Velocity review (findings/week per team)
  2. Quality scores (acceptance rate per team)
  3. Contradiction resolution (major conflicts this week)
  4. Cross-team dependencies (who's blocking who?)
  5. HERMES integration status (regions updated, any gaps?)

### Monthly Deep Dives (2 hours, end of each 4-week block)
- Focus: Do we have enough signal in this HERMES region?
- Questions: Are findings generalizing? Are contradictions converging?
- Decision: Scale research depth or pivot to new domain?

---

## Conflict Resolution Strategies (Librarian Decides)

**When findings contradict, Librarian applies this priority:**

1. **Confidence Weighted:** Higher confidence finding gets priority
2. **Source Authority:** Team with better historical track record wins
3. **Recency:** Newer finding overrides old (research evolves)
4. **Conceptual Fit:** Does finding align with HERMES brain structure?
5. **Decision Cartographers Vote:** If still tied, let them build both paths into crossroads

**Example:**
```
Pattern Linguists: "AABB rhyme scheme works for pop" (confidence: 0.9)
Style Archaeologists: "AABB doesn't fit 90s hip-hop" (confidence: 0.8)

Librarian decision:
- Both are true (domain-dependent)
- Route to Style Archaeologists as primary expert
- Add edge in crossroads: "AABB → pop (0.9) | hip-hop (0.2)"
- Model learns: context determines which applies
```

---

## Success Criteria (Green Status = Phase Complete)

✅ **Velocity:** 5000+ unique findings indexed  
✅ **Quality:** 85%+ acceptance rate across all teams  
✅ **Confidence:** Average confidence >0.75  
✅ **Conflicts:** <5% contradiction rate  
✅ **Resolution:** 100% of contradictions resolved  
✅ **Integration:** 100% of approved findings in HERMES  
✅ **Regions:** All 8 HERMES regions getting updates  
✅ **Teams:** 8/8 teams at or above velocity target  

---

## Failure Modes & Auto-Recovery

| Failure | Detection | Auto-Recovery |
|---------|-----------|---|
| Team stalls (no findings >48h) | Librarian checks timestamp | Alert → retrain or reassign |
| High rejection rate (>20%) | Editorial metrics | Pair with high-quality team for mentoring |
| Contradiction spiral (>10%) | Librarian conflict counter | Priority sync + Decision Cartographers intervention |
| Low confidence findings (<0.6) | Ingestion filter | Archive, don't index, return to team |
| HERMES region empty after 2 weeks | Audit script | Alert team lead + reassign resources |

---

**Status:** READY. Research teams initialized. Awaiting first findings batch (Week 2).
