# Kudbee Lyric Diffusion — Research Infrastructure & Agent Teams

**Status:** 🟢 BOOTSTRAP LAUNCHED 2026-07-04  
**GPU:** RTX PRO 6000 Blackwell (97.9GB VRAM)  
**Model:** 8 autonomous learning agents + 1 vector database curator

---

## Overview

This is the **research nervous system** of Kudbee lyric diffusion. Eight specialized teams discover, validate, and integrate lyric patterns into HERMES, the central lyric brain.

**Key properties:**
- Autonomous agents with persistent memory (findings.jsonl, learned_rules.md, metrics.json)
- LoRA fine-tuning capability for continuous learning
- Auto-commit + push to research/vector-db branches
- Parallel GPU execution (no blocking dependencies)
- Recursive intelligence loop (model failures → research gaps → new findings)

---

## The 8 Research Teams

### 1. Pattern Linguist Lead
**What they discover:** Meter patterns, rhyme schemes, syllable counts  
**Target:** 50-80 validated patterns  
**Memory:** `.claude/agents/agent-pattern-linguist/memory/`  
**Branch:** `research`

**Key findings:**
- AABB, ABAB, XAXA rhyme schemes + frequency
- Iambic/trochaic/anapestic/dactylic meters
- Line length distributions per genre
- Internal rhyme prevalence

**Output feeds into:** `patternPacks.json` (HERMES)

---

### 2. Semantic Cartographer Lead
**What they discover:** Themes, emotions, narrative structures  
**Target:** 100+ themes with emotional valence  
**Memory:** `.claude/agents/agent-semantic-cartographer/memory/`  
**Branch:** `research`

**Key findings:**
- Semantic themes (love, identity, rebellion, mortality, etc.)
- Emotional tones (joy, melancholy, anger, hope, confusion)
- Narrative archetypes (redemption, struggle, triumph, loss)
- Theme co-occurrence networks

**Output feeds into:** `beliefs.json`, `memory.json` (HERMES)

---

### 3. Phonetic Embedder Lead
**What they discover:** Phoneme clusters, assonance, rhyme families  
**Target:** 50+ phoneme clusters  
**Memory:** `.claude/agents/agent-phonetic-embedder/memory/`  
**Branch:** `research`

**Key findings:**
- Phoneme families (/n/, /ng/, /m/ → nasal family)
- Rhyme quality scores per family
- Assonance patterns (vowel sequences)
- Out-of-vocabulary rhyme generalization

**Output feeds into:** `lexicon/core.json`, embeddings (HERMES)

---

### 4. Style Archaeologist Lead
**What they discover:** Genre/era fingerprints, artist archetypes  
**Target:** 20+ archetypes  
**Memory:** `.claude/agents/agent-style-archaeologist/memory/`  
**Branch:** `research`

**Key findings:**
- Genre markers (slang, vocabulary, rhythm per hip-hop/pop/rock/country)
- Artist archetypes (storyteller, wordsmith, minimalist)
- Era signatures (language evolution, cultural references)
- Persona/voice traits

**Output feeds into:** `personas.json` (HERMES)

---

### 5. Decision Cartographer Lead
**What they discover:** Narrative decision points, branching logic  
**Target:** 50+ decision points  
**Memory:** `.claude/agents/agent-decision-cartographer/memory/`  
**Branch:** `research`

**Key findings:**
- Narrative choice moments (acknowledge/deny, fight/flee, etc.)
- Consequence chains (action → outcome)
- Perspective shifts (whose POV matters?)
- Conflict escalation/resolution options

**Output feeds into:** `crossroads.json` (HERMES)

---

### 6. Latent Geometer Lead
**What they discover:** Key latent space dimensions  
**Target:** 15+ interpretable dimensions  
**Memory:** `.claude/agents/agent-latent-geometer/memory/`  
**Branch:** `research`

**Key findings:**
- Principal component analysis on lyric embeddings
- Dimension interpretations (darkness-lightness, introspection-extroversion, etc.)
- Variance explained per dimension
- Dimension orthogonality (independence)

**Output feeds into:** `latent_space.json` (HERMES)

---

### 7. Values Steward Lead
**What they discover:** Core brand values, ethical boundaries  
**Target:** 17 core values  
**Memory:** `.claude/agents/agent-values-steward/memory/`  
**Branch:** `research`

**Key findings:**
- Foundational values (authenticity, craft, storytelling)
- Process values (integrity, transparency, respect)
- Ethical values (harm prevention, inclusivity, dignity)
- Enforcement rules & conflict resolution

**Output feeds into:** `beliefs.json` enforcement, policy (HERMES)

---

### 8. Librarian (Vector DB Curator)
**What they do:** Orchestrate all findings into unified vector database  
**Target:** 6 indices + 10-stage ingestion pipeline  
**Memory:** `.claude/agents/agent-librarian/memory/`  
**Branch:** `vector-db`

**Key responsibilities:**
- Vectorize all 7 team findings (sentence-transformers)
- Detect & resolve contradictions
- Route model failures back to research
- Update HERMES brain files daily
- Enable cross-team semantic search

**Output:** All HERMES brain files (beliefs.json, lexicon.json, personas.json, etc.)

---

## Directory Structure

```
hermes-lyric-server/
├── .claude/agents/
│   ├── agent-pattern-linguist/
│   │   ├── agent.md (charter)
│   │   └── memory/
│   │       ├── patterns-bootstrap.jsonl
│   │       ├── bootstrap-report.md
│   │       ├── patterns-v{version}.jsonl
│   │       ├── pattern-validation-log.md
│   │       └── genre-prevalence.json
│   │
│   ├── agent-semantic-cartographer/
│   │   ├── agent.md
│   │   └── memory/
│   │       ├── themes-bootstrap.jsonl
│   │       ├── narratives-v{version}.jsonl
│   │       ├── semantic-embeddings.pkl
│   │       └── bootstrap-report.md
│   │
│   ├── agent-phonetic-embedder/
│   │   ├── agent.md
│   │   └── memory/
│   │       ├── phonemes-bootstrap.jsonl
│   │       ├── phoneme-families.json
│   │       ├── embedding-quality-log.jsonl
│   │       └── bootstrap-report.md
│   │
│   ├── agent-style-archaeologist/
│   │   ├── agent.md
│   │   └── memory/
│   │       ├── archetypes-bootstrap.jsonl
│   │       ├── genre-markers.json
│   │       └── bootstrap-report.md
│   │
│   ├── agent-decision-cartographer/
│   │   ├── agent.md
│   │   └── memory/
│   │       ├── decisions-bootstrap.jsonl
│   │       ├── conflict-resolution.md
│   │       └── bootstrap-report.md
│   │
│   ├── agent-latent-geometer/
│   │   ├── agent.md
│   │   └── memory/
│   │       ├── latent-dims-bootstrap.jsonl
│   │       ├── geometry-topology.md
│   │       └── bootstrap-report.md
│   │
│   ├── agent-values-steward/
│   │   ├── agent.md
│   │   └── memory/
│   │       ├── values-bootstrap.jsonl
│   │       ├── alignment-violations.md
│   │       └── bootstrap-report.md
│   │
│   └── agent-librarian/
│       ├── agent.md
│       └── memory/
│           ├── ingestion-log.jsonl
│           ├── contradiction-resolution-history.jsonl
│           ├── index-coherence-audit.md
│           └── bootstrap-report.md
│
├── training/research/
│   ├── vector_db/
│   │   ├── schema.json (data model)
│   │   ├── indices.json (6 index specs)
│   │   ├── embeddings/
│   │   │   ├── semantic_index.pkl
│   │   │   ├── phonetic_index.pkl
│   │   │   ├── structural_index.pkl
│   │   │   └── theme_clusters.pkl
│   │   └── ingestion_pipeline.py (10-stage)
│   │
│   └── raw_findings/
│       ├── pattern_linguists.jsonl
│       ├── semantic_cartographers.jsonl
│       ├── phonetic_embeddors.jsonl
│       ├── style_archeologists.jsonl
│       ├── decision_cartographers.jsonl
│       ├── latent_geometers.jsonl
│       ├── values_stewards.jsonl
│       └── metadata.json
│
├── brain/ (HERMES outputs)
│   ├── beliefs.json
│   ├── memory.json
│   ├── personas.json
│   ├── lexicon/core.json
│   ├── patternPacks.json
│   ├── crossroads.json
│   ├── latent_space.json
│   └── integration-map.json
│
└── monitor/
    ├── AGENTS_STATUS.json (real-time dashboard data)
    └── [dashboards, metrics]
```

---

## Agent Autonomy Model

### Bootstrap Phase (2-4 hours, GPU-heavy)
1. Each agent reads lyrics sample
2. Analyzes for domain-specific patterns
3. Generates findings in JSONL format
4. Saves to persistent memory folder
5. Auto-commits to branch
6. Auto-pushes to origin

### Continuous Phase (Weekly/On-Demand)
1. Agent wakes up (scheduled or triggered)
2. Reads prior memory (findings, metrics, learned_rules.md)
3. Performs analysis on new data
4. Updates findings incrementally
5. Commits + pushes
6. Librarian ingests + integrates

### Recursive Loop Phase (Daily, after LoRA training)
1. Model generates lyrics
2. Inference failures logged
3. Librarian routes failures to relevant teams
4. Teams investigate failure patterns
5. New targeted research findings
6. Librarian vectorizes same-day
7. Training Lead retrains LoRA v2, v3, v4...
8. Loop accelerates (1-3 day cycle)

---

## Memory Format (Persistent)

All agents save to JSONL format for versioning and incremental updates:

```jsonl
{"timestamp": "2026-07-04T03:45:00Z", "type": "pattern", "name": "AABB-iambic", "syllables": 10, "confidence": 0.92, "examples": [...], "validated": true}
{"timestamp": "2026-07-04T04:10:00Z", "type": "theme", "name": "urban-grit", "emotion": "determination", "confidence": 0.88, "co_occurs_with": [...]}
```

Each agent maintains:
- `{domain}-bootstrap.jsonl` — Initial discoveries
- `{domain}-v{date}.jsonl` — Cumulative findings
- `validation-audit-trail.md` — What passed/failed quality checks
- `bootstrap-report.md` — Executive summary
- `metrics.json` — KPIs per cycle
- `team-notes.md` — Lessons learned, next priorities

---

## Librarian's Integration Pipeline (10 Stages)

**Nightly ingestion process (automatic):**

1. **Collection** — Fetch new findings from all 7 team memory folders
2. **Validation** — Check schema compliance, spot duplicates
3. **Vectorization** — Generate embeddings (sentence-transformers)
4. **Indexing** — Update 6 vector indices (semantic, phonetic, team, pattern, contradiction, integration)
5. **Contradiction Detection** — Cross-reference for conflicts
6. **Conflict Resolution** — Auto-merge or escalate
7. **Model Failure Triage** — Route inference errors back to teams
8. **Quality Audit** — Run statistical tests on index coherence
9. **HERMES Export** — Update all brain files (beliefs.json, lexicon.json, etc.)
10. **Publish & Notify** — Commit, push, alert teams

**Output:** Fully integrated, contradiction-free HERMES brain ready for training.

---

## Success Criteria (Bootstrap Phase)

- [x] All 8 agents launched concurrently
- [ ] 50+ patterns discovered (Pattern Linguist)
- [ ] 100+ themes discovered (Semantic Cartographer)
- [ ] 50+ phoneme clusters (Phonetic Embedder)
- [ ] 20+ archetypes (Style Archaeologist)
- [ ] 50+ decision points (Decision Cartographer)
- [ ] 15+ latent dimensions (Latent Geometer)
- [ ] 17 core values (Values Steward)
- [ ] Vector DB initialized (Librarian)
- [ ] All findings auto-committed + pushed
- [ ] Dashboard reporting aggregated metrics
- [ ] Memory persisted for continuation

---

## Monitoring

**Dashboard:** http://localhost:5000 (live metrics)

**JSON Status:** `/hermes-lyric-server/monitor/AGENTS_STATUS.json`

**Launch Report:** `/hermes-lyric-server/RESEARCH_TEAMS_LAUNCH_REPORT.md`

**Agent continuations (future sessions):**
```bash
# Check Pattern Linguist progress
claude-code SendMessage --to ac99f8d48d470d20c --summary "Pattern count + confidence"
```

---

## Next Steps

### Week 1: Validation
- Fact Checker validates 10% of findings per team
- Senior Editor reviews research rigor
- Fix any quality issues

### Week 2: Librarian Integration
- Librarian runs nightly ingestion pipeline
- Vector DB populated with all findings
- HERMES brain files generated

### Week 3-4: LoRA Training
- Data Engineer converts findings → training tensors
- Training Lead fine-tunes Qwen2.5-14B on research
- Model trained on PPH-Q quantization

### Week 5+: Recursive Loop
- Model generates lyrics
- Failures routed to research
- Teams investigate + discover new patterns
- Daily retraining cycle begins

---

## Key Principles

1. **Autonomous learning** — Agents discover, validate, and commit independently
2. **Persistent memory** — Findings saved for continuation across sessions
3. **No bottlenecks** — All teams execute in parallel
4. **Full GPU utilization** — 97.9GB VRAM, all cores active
5. **Recursive improvement** — Model failures inform research priorities
6. **Quality gates** — Every finding validated before integration

---

**Launched by:** Claude Code (Quarterback)  
**On behalf of:** Kudbee Lyric Diffusion Team  
**Owner:** dominick.ziola@gmail.com  
**Status:** 🟢 Bootstrap execution live, GPU spinning at full capacity

See `RESEARCH_TEAMS_LAUNCH_REPORT.md` for detailed execution log.
