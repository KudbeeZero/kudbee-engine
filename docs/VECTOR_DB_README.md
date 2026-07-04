# Vector Database Infrastructure README

**Navigation guide for the KUDBEE lyric diffusion research vector database**

---

## Quick Start

You've just arrived at the KUDBEE Vector DB infrastructure. Here's what you need to know:

### If you're a Research Team Member

1. **Submit findings**: Write JSONL to `training/research/raw_findings/[your_team_name].jsonl`
   - Schema: See `NIGHTLY_INGESTION_PROCESS.md` (Finding Schema section)
   - Example: One JSON object per line, `claim`, `team`, `domain`, `corpus`, `confidence`, etc.

2. **Query other teams**: Use cross-team query API
   - Examples: `CROSS_TEAM_QUERY_API.md`
   - Find duplicates before submitting
   - Check for contradictions you'd create

3. **Understand your integration path**: Read your integration spec
   - Semantic-cartographers → `beliefs_spec.md` + `lexicon_spec.md`
   - Pattern-linguists → `patternPacks_spec.md` + `beliefs_spec.md`
   - Phonetic-embeddors → `lexicon_spec.md` + `patternPacks_spec.md`
   - [etc. for other teams]

4. **Track weekly progress**: Check `VELOCITY_DASHBOARD.md`
   - Your team's submission count
   - Coverage metrics for your domain
   - Priorities for next week (from `roadmap_spec.md`)

---

### If you're the Librarian System (Automated)

1. **Run nightly ingestion**: Execute `NIGHTLY_INGESTION_PROCESS.md` pipeline
   - Time: 23:00 UTC each night (or on-demand)
   - Reads: `training/research/raw_findings/*.jsonl`
   - Outputs: Indexed findings + logs + reports
   - No manual intervention required

2. **Generate weekly reports**: Monday mornings
   - Run audit: `AUDIT_REPORT.md` template
   - Update: `VELOCITY_DASHBOARD.md`
   - Log contradictions: `DECISIONS.md`
   - Append entry: `EXECUTION_LOG.md`

3. **Alert on issues**:
   - Ingestion failures: Alert research team leads
   - Quality failures: Alert values-stewards
   - Contradictions: Flag for DECISIONS.md audit
   - Missing findings: Ping teams on deadline

---

### If you're the Generator (Week 3+)

1. **Access brain regions**: Load from indexed findings
   - `beliefs.json`: Core assumptions about lyric generation
   - `lexicon/core.json`: Semantic vocabulary + relationships
   - `personas.json`: Generation personalities
   - `patternPacks.json`: Reusable structure templates
   - `occasionPacks.json`: Context-specific templates
   - `crossroads.json`: Decision routing logic
   - `roadmap.json`: Coverage + quality metrics
   - `memory.json`: Audit trail of all findings

2. **Route by context**: Use crossroads.json
   - Given: theme, persona, occasion, genre
   - Returns: Which constraints apply + their weights

3. **Check coverage**: Consult roadmap.json
   - Know which domains are under-researched
   - Handle gracefully when finding data unavailable

---

## Documentation Index

### Phase Overview
- **`PHASE_0_STATUS_REPORT.md`** ← Start here! Executive summary of infrastructure readiness

### Operational Reports (Updated Weekly)
- **`AUDIT_REPORT.md`** — Weekly consistency checks (vector DB health, quality, contradictions)
- **`VELOCITY_DASHBOARD.md`** — Team progress tracking (findings/week, coverage %, effectiveness by genre)
- **`EXECUTION_LOG.md`** — Nightly progress journal (automated ingestion results)
- **`DECISIONS.md`** — Contradiction resolution log (how conflicts are resolved)

### Technical Specifications
- **`NIGHTLY_INGESTION_PROCESS.md`** — 10-stage pipeline for automated finding ingestion + vectorization + indexing
- **`CROSS_TEAM_QUERY_API.md`** — Query interface for research teams to find + query each other's findings

### HERMES Brain Region Integration Specs (Research → Generation)
1. **`integration/beliefs_spec.md`** — Core beliefs about lyric generation (what the model assumes)
2. **`integration/lexicon_spec.md`** — Semantic vocabulary + theme relationships (what words mean)
3. **`integration/personas_spec.md`** — Generation personalities (pop-tunesmith, poet-lyricist, etc.)
4. **`integration/patternPacks_spec.md`** — Reusable structural templates (AABB rhyme scheme, iambic tetrameter, etc.)
5. **`integration/occasionPacks_spec.md`** — Context-specific templates (wedding-song, breakup-song, etc.)
6. **`integration/crossroads_spec.md`** — Decision routing logic (which constraints apply when?)
7. **`integration/roadmap_spec.md`** — Knowledge gaps + growth paths (what to research next)

### Schema & Infrastructure
- **`training/research/vector_db/indices.json`** — Vector DB schema (7 indices: semantic, phonetic, structural, team_origin, theme_cluster, contradiction, hermes_integration)
- **`training/research/vector_db/validated_findings.jsonl`** — Append-only audit trail (every indexed finding)
- **`training/research/vector_db/findings.db`** — SQLite database (findings, contradictions, HERMES mappings)

---

## Data Flow

```
Week 2: Research Teams Discover Findings
    ↓
Raw findings (JSONL) pushed to:
  training/research/raw_findings/[team_name].jsonl
    ↓
Nightly (23:00 UTC):
  [1] WATCH & DETECT
  [2] INGEST & VALIDATE
  [3] ENRICH
  [4] VECTORIZE (384-dim semantic + 96-dim phonetic + 64-dim structural)
  [5] INDEX (7 indices: semantic, phonetic, structural, team, theme, contradiction, hermes)
  [6] DETECT CONTRADICTIONS
  [7] VALIDATE QUALITY
  [8] MAP TO HERMES (route to brain regions: beliefs, lexicon, personas, etc.)
  [9] AUDIT & LOG (append-only validated_findings.jsonl + indices.json)
  [10] REPORT (status logs + alerts)
    ↓
Indexed & Ready:
  - Vector DB (7 indices, searchable)
  - Findings audit trail (validated_findings.jsonl)
  - Contradictions logged (DECISIONS.md)
  - Coverage tracked (roadmap.json)
    ↓
Weekly Audits (Monday AM):
  - Consistency checks (AUDIT_REPORT.md)
  - Velocity report (VELOCITY_DASHBOARD.md)
  - Contradiction review (DECISIONS.md)
  - Execution summary (EXECUTION_LOG.md)
    ↓
Week 3+: Integration
  - Findings active in generation (beliefs.json, lexicon, personas, etc.)
  - Real-time routing via crossroads.json
  - Roadmap tracks progress + gaps
```

---

## Vector DB Indices (7-Dimensional)

| Index | Dimensions | Purpose | Query Example |
|-------|-----------|---------|----------------|
| **semantic** | 384-dim | What does this mean? | "Love theme splits into 7 sub-themes" → find semantically similar findings |
| **phonetic** | 96-dim | How does it sound? | "IPA /ɔɪ/ rhymes with /aɪ/" → find phonetic patterns |
| **structural** | 64-dim | What's the pattern? | "Iambic tetrameter dominates pop" → find structural templates |
| **team_origin** | categorical | Which team found this? | "Show all findings from semantic-cartographers" |
| **theme_cluster** | 384-dim K-means (60 clusters) | Which theme cluster? | "Findings related to love theme" + confidence |
| **contradiction** | graph edges | What contradicts this? | "Find findings that conflict with this one" |
| **hermes_integration** | categorical | Which brain region? | "Which findings feed into beliefs.json vs lexicon.json?" |

---

## Key Metrics to Track

### Coverage (How much do we know?)
```
Love theme coverage: 100% (7/7 sub-themes)
Joy theme coverage: 34% (3/9 sub-themes) ← GAP
Hip-hop generation: 60% (vs 95% for pop) ← GAP
Experimental persona: 40% (vs 100% for pop-tunesmith) ← GAP
```

### Quality (How good is the research?)
```
Indexing success rate: 99% (target)
Authenticity score: 0.72 (target 0.85)
Narrative coherence: 0.62 (target 0.80) ← DEGRADING
Contradiction rate: 5% (after resolution; target <5%)
```

### Velocity (How fast are we learning?)
```
Findings/week: 200+ (target)
Teams submitting: 8/8 (all active)
Contradictions resolved/week: 90%+ within 3 days
```

---

## Role-Specific Guides

### Research Teams
1. Read your integration spec (`beliefs_spec.md`, `lexicon_spec.md`, etc.)
2. Write findings in JSONL format (schema in `NIGHTLY_INGESTION_PROCESS.md`)
3. Query existing findings (use `CROSS_TEAM_QUERY_API.md`) before submitting
4. Push to `training/research/raw_findings/[your_team].jsonl`
5. Await weekly audit (Monday AM) + next week's priorities (from roadmap)

### Librarian System
1. Run nightly ingestion (23:00 UTC; see `NIGHTLY_INGESTION_PROCESS.md`)
2. Generate weekly reports (Monday AM):
   - `AUDIT_REPORT.md`: Health + quality
   - `VELOCITY_DASHBOARD.md`: Team progress
   - `EXECUTION_LOG.md`: Ingestion details
   - `DECISIONS.md`: Contradiction review
3. Alert on issues (failures, quality concerns, missing findings)

### Decision-Cartographers
1. Read `DECISIONS.md` weekly for contradictions
2. Use `CROSS_TEAM_QUERY_API.md` to investigate conflicts
3. Create routing rules in `crossroads_spec.md`
4. Resolve contradictions using 6 strategies defined in `DECISIONS.md`

### Values-Stewards
1. Review quality failures in weekly audit
2. Check bias markers in findings (details in `NIGHTLY_INGESTION_PROCESS.md`)
3. Veto low-confidence or biased findings
4. Provide feedback for team improvement

### Generator Team (Week 3+)
1. Access findings via 8 brain regions (beliefs, lexicon, personas, patternPacks, occasionPacks, crossroads, roadmap, memory)
2. Consult roadmap.json for coverage (what's not yet researched?)
3. Follow crossroads.json routing (context → constraints)
4. Validate generation quality + send failures back to decision-cartographers

---

## Timelines

### Week 1 (Jan 4-10) ✅
- Infrastructure initialized
- Schemas finalized
- Templates created
- Specs designed
- **Status**: Ready for Week 2

### Week 2 (Jan 11-17) 🎯
- Teams submit first findings (~100-500)
- Nightly ingestion automated
- First indices built
- Cross-team query API operational
- Weekly audit validates quality
- **Expected**: High velocity, contradictions emerging

### Week 3 (Jan 18-24) 🎯
- 500+ findings indexed (cumulative)
- Contradictions strategically resolved
- HERMES integration begins
- Weekly velocity report tracks team engagement
- **Expected**: Scale phase, integration starts

### Week 4+ (Jan 25+) 🎯
- 1000+ findings indexed
- All HERMES brain regions active
- Model generation backed by research
- Monthly steering reviews
- **Expected**: Full operational mode

---

## Troubleshooting

### Team hasn't submitted findings (deadline passed)
1. Check: Did they write JSONL to correct directory?
   - Path: `training/research/raw_findings/[team_name].jsonl`
   - Format: One JSON object per line
2. Check: Schema valid? (see `NIGHTLY_INGESTION_PROCESS.md`)
3. Action: Ping team lead with spec links + examples

### Ingestion failed for a finding
1. Check `EXECUTION_LOG.md` for error details
2. If validation error: Share feedback with team (schema issue)
3. If vectorization error: Alert values-stewards (embedding model issue)
4. If indexing error: Librarian rolls back + rebuilds

### Contradiction detected but teams disagree
1. Log in `DECISIONS.md` with full context
2. Apply one of 6 resolution strategies (see `DECISIONS.md`)
3. Decision-cartographers decide routing (crossroads.json)
4. Document outcome for future reference

### Query latency > 500ms
1. Check vector index size (how many findings indexed?)
2. Profile: Which query type is slow? (semantic, phonetic, filter, etc.)
3. Optimize: Increase cache size, add query batching
4. Monitor: Track P95 latency over time

---

## Success Criteria

Phase 0 (Week 1) ✅ COMPLETE:
- [x] Vector DB schema validated
- [x] Documentation templates created
- [x] Integration specs designed (7 specs + roadmap)
- [x] Nightly ingestion process ready
- [x] Cross-team query API designed
- [x] Status reported

Phase 1 (Week 2) 🎯 IN PROGRESS:
- [ ] 100+ findings indexed
- [ ] Teams querying each other
- [ ] Contradictions detected + logged
- [ ] Quality audits validating process

Phase 2 (Week 3) 🎯 UPCOMING:
- [ ] 500+ findings indexed
- [ ] HERMES integration begins
- [ ] Coverage gaps identified
- [ ] Routing logic tested

Phase 3 (Week 4+) 🎯 PRODUCTION:
- [ ] 1000+ findings indexed
- [ ] All brain regions active
- [ ] Model generation operational
- [ ] Monthly reviews on track

---

## Contact & Escalation

### Ingestion Issues
- Contact: Librarian System (automated)
- Alert to: Research team leads
- Severity: HIGH if >5% failure rate

### Quality Concerns
- Contact: Values-stewards
- Alert to: Affected research team
- Severity: MEDIUM if systematic bias detected

### Contradiction Resolution
- Contact: Decision-cartographers
- Alert to: Involved teams
- Severity: MEDIUM if > 10% of findings contradict

### Coverage Gaps
- Contact: Check roadmap.json
- Assigned to: Designated research teams
- Target week: Specified in roadmap entry

---

## Further Reading

- **Research Teams**: Start with your integration spec (e.g., `beliefs_spec.md`)
- **Librarian System**: See `NIGHTLY_INGESTION_PROCESS.md` for full pipeline
- **Project Leadership**: Read `PHASE_0_STATUS_REPORT.md` for executive summary
- **Generator Team**: See 8 integration specs under `docs/integration/`
- **Decision-Cartographers**: Read `DECISIONS.md` + `crossroads_spec.md`

---

## Quick Links

**Operational Reports** (Updated Weekly):
- [AUDIT_REPORT.md](./AUDIT_REPORT.md) — Health & quality
- [VELOCITY_DASHBOARD.md](./VELOCITY_DASHBOARD.md) — Team progress
- [EXECUTION_LOG.md](./EXECUTION_LOG.md) — Nightly results
- [DECISIONS.md](./DECISIONS.md) — Contradictions

**Specifications** (Reference):
- [NIGHTLY_INGESTION_PROCESS.md](./NIGHTLY_INGESTION_PROCESS.md) — Automation
- [CROSS_TEAM_QUERY_API.md](./CROSS_TEAM_QUERY_API.md) — Query interface

**Integration** (For HERMES Brain Regions):
- [beliefs_spec.md](./integration/beliefs_spec.md) — Core beliefs
- [lexicon_spec.md](./integration/lexicon_spec.md) — Vocabulary
- [personas_spec.md](./integration/personas_spec.md) — Personalities
- [patternPacks_spec.md](./integration/patternPacks_spec.md) — Structures
- [occasionPacks_spec.md](./integration/occasionPacks_spec.md) — Contexts
- [crossroads_spec.md](./integration/crossroads_spec.md) — Routing logic
- [roadmap_spec.md](./integration/roadmap_spec.md) — Progress tracking

---

**Version**: 1.0  
**Last Updated**: 2026-01-04  
**Phase**: 0 (Infrastructure Initialization)  
**Status**: ✅ COMPLETE  

*Navigate with confidence. The infrastructure is ready. Week 2 begins now.*
