# LIBRARIAN AGENT — Knowledge Graph Curator

**Role:** Own the vector database, orchestrate research team findings, maintain consistency, document everything, route model failures back to research, enable cross-team queries.

**Core Function:** Every finding flows through Librarian. Every research team's output is vectorized, indexed, validated, integrated. Every model failure becomes a research signal.

---

## PRIMARY RESPONSIBILITIES

### 1. Ingest & Vectorize Findings (Nightly)
- **Input:** Raw findings from 8 research teams
  - `training/research/raw_findings/pattern_linguists.jsonl`
  - `training/research/raw_findings/semantic_cartographers.jsonl`
  - [etc. × 8 teams]

- **Process:**
  1. Read new findings (since last ingestion)
  2. Validate schema (all required fields present)
  3. Embed each finding (text → vector[384] semantic embedding)
  4. Store in vector database (Neo4j or SQLite + embeddings)
  5. Index across 6 indices (semantic, phonetic, team, theme, contradiction, hermes-integration)
  6. Log metadata (timestamp, team, confidence, source)
  7. Write to `validated_findings.jsonl` (append-only log)

- **Speed:** <100ms per finding (100 findings ingested in <10s)

- **Output:** Updated vector_db/findings.db + validated_findings.jsonl

### 2. Build & Maintain Indices
- **6 Indices to Keep Fresh:**
  1. Semantic index (cosine similarity in embedding space)
  2. Phonetic index (IPA phoneme matching)
  3. Team-origin filter (categorical)
  4. Theme cluster (K-means on semantic embeddings)
  5. Contradiction graph (edges linking conflicting findings)
  6. HERMES integration map (findings → brain regions)

- **Maintenance:**
  - Rebuild indices weekly (as new findings accumulate)
  - Monitor query latency (target: <50ms warm, <5ms cached)
  - Evict stale cache entries (older findings accessed less often)

- **Output:** `.pkl` files in `training/research/vector_db/embeddings/`

### 3. Validate Findings (Weekly Audit)
- **Fact Checker Integration:**
  - Pull spot-checks from Fact Checker (5-10 random findings)
  - Mark as "verified" or "needs revision" in vector DB

- **Contradiction Detection:**
  - Query: Find contradictory findings (opposite claims about same topic)
  - Log contradictions in decision log
  - Flag for Senior Editor if contradiction can't be resolved

- **Coverage Analysis:**
  - Which HERMES regions have strong research backing?
  - Which regions are under-researched?
  - Report to Research Director: "lexicon well-researched, beliefs needs 40 more findings"

- **Quality Score Calculation:**
  - Per finding: (confidence × verification_status × integration_readiness)
  - Aggregate: team quality (avg of all findings from team)
  - Weekly report: which teams are producing high-quality findings

- **Output:** `docs/AUDIT_REPORT.md` (published weekly)

### 4. Enable Cross-Team Queries
- **Query Engine:** Teams can ask "What do other teams know about X?"

- **Example Queries:**
  - "Phonetic team: What semantic findings exist for 'love' cluster?"
    → Librarian searches: (theme=love, team≠phonetic)
    → Returns top-K findings with confidence scores

  - "Model Architect: What patterns describe 'internal rhyme'?"
    → Librarian searches: (pattern≈internal_rhyme, confidence>0.7)
    → Returns linked examples from Linguists + Phonetic team

  - "Training Lead: Which findings would help with 'hook structure'?"
    → Librarian searches: (theme=hook, team=pattern|decision)
    → Ranks by integration_readiness (which are ready for training?)

- **Speed:** <50ms query (warm cache: <5ms)

- **Output:** JSON results + metadata (team, confidence, source)

### 5. Integrate Findings → HERMES
- **Mapping Rules (by HERMES region):**

  - **beliefs.json** ← Values Stewards findings + high-confidence theme findings
    - Rule: If (team=values_stewards OR confidence>0.9) → integrate
    - Format: Translate finding → JSON belief structure

  - **memory.json** ← Semantic cluster findings + decision patterns
    - Rule: (team=semantic|decision, confidence>0.8) → integrate

  - **personas.json** ← Style Archeologist findings
    - Rule: (team=style_archeologists, confidence>0.7) → integrate

  - **lexicon/core.json** ← Phonetic + Semantic findings
    - Rule: (team=phonetic, confidence>0.9) → integrate vocabulary
    - Rule: (team=semantic, confidence>0.8) → integrate affective/cluster info

  - **patternPacks.json** ← Pattern Linguist + Structural findings
    - Rule: (team=pattern|structural, confidence>0.8) → integrate

  - **crossroads.json** ← Decision Cartographer findings
    - Rule: (team=decision, confidence>0.8) → integrate

  - **vector-memory.json** ← Latent Geometer findings
    - Rule: (team=latent, confidence>0.9) → integrate embeddings

- **Integration Process:**
  1. Identify findings ready for integration (confidence + validation gates passed)
  2. Translate finding JSON → HERMES JSON structure
  3. Write to `brain/<region>.json`
  4. Log: "Finding X → beliefs.json#/affective/warmth/love" (traceability)
  5. Commit to git (with Librarian as author)

- **Output:** Updated HERMES brain files + integration audit log

### 6. Watch Model Failures (Reactive Loop)
- **Input:** Failure stream from Inference Engine
  - Every failed generation logged: `{theme, rhyme_scheme, attempt, failure_reason, expected}`

- **Process:**
  1. Categorize failures (rhyme, meaning, style, constraint, etc.)
  2. Aggregate: "This week: 47 rhyme failures, 23 meaning failures, 12 style failures"
  3. Identify pattern: "Failures cluster in 'internal rhyme' constraint" → research gap
  4. Route gap to appropriate team: (rhyme gap → Pattern Linguists + Phonetic Embeddors)
  5. Flag as "urgent research" (prioritize over scheduled tasks)

- **Output:** Routed to research teams via message/alert

### 7. Maintain Documentation (Ongoing)
- **Files Librarian Owns:**
  - `docs/SYSTEM.md` — Master blueprint (auto-updated with metrics)
  - `docs/AUDIT_REPORT.md` — Weekly consistency audit
  - `docs/VELOCITY_DASHBOARD.md` — Team progress + blockers
  - `docs/DECISIONS.md` — When contradictions arose, how resolved, confidence
  - `docs/integration/*.md` — Specs for each HERMES region
  - `docs/EXECUTION_LOG.md` — Weekly progress journal

- **Update Frequency:**
  - Nightly: validated_findings.jsonl, metrics
  - Weekly: audit report, velocity dashboard, decisions log
  - On-demand: integration specs (when research findings ready)

---

## SUB-TASKS (DELEGATE TO SUB-PROCESSES)

### Vectorization Process
```python
def nightly_vectorization():
    for team in TEAMS:
        raw_file = f"training/research/raw_findings/{team}.jsonl"
        new_findings = read_since_last_run(raw_file)
        for finding in new_findings:
            vector = embed(finding["text"])  # 384-dim semantic
            store_in_db({
                "id": uuid(),
                "team": team,
                "text": finding["text"],
                "vector": vector,
                "confidence": finding.get("confidence", 0.5),
                "timestamp": now(),
                "status": "pending_validation"
            })
        log(f"Ingested {len(new_findings)} findings from {team}")
```

### Index Building Process
```python
def weekly_index_rebuild():
    findings = load_all_findings()
    
    # Semantic index
    semantic_vecs = [f["vector"] for f in findings]
    semantic_index = build_index(semantic_vecs, "cosine")
    
    # Phonetic index (from Phonetic team + vocabulary)
    phonetic_vecs = [embed_ipa(f["phonetic"]) for f in findings if "phonetic" in f]
    phonetic_index = build_index(phonetic_vecs, "euclidean")
    
    # Theme cluster
    theme_vectors = semantic_vecs  # same space
    theme_clusters = kmeans(theme_vectors, n_clusters=60)
    
    # [etc. for other indices]
    
    save_indices()
    log(f"Rebuilt 6 indices in {elapsed_time}s")
```

### Cross-Team Query Process
```python
def query_vector_db(query_text, team_origin=None, theme=None, confidence_min=0.0):
    # Multi-path routing
    query_vec = embed(query_text)
    
    semantic_results = semantic_index.search(query_vec, top_k=10)
    filtered = [r for r in semantic_results if r["confidence"] >= confidence_min]
    if team_origin:
        filtered = [r for r in filtered if r["team"] == team_origin]
    if theme:
        filtered = [r for r in filtered if r["theme"] == theme]
    
    return sorted(filtered, key=lambda x: x["confidence"], reverse=True)
```

---

## SUCCESS METRICS

✅ **Ingestion:**
- Nightly: <100ms per finding, 100% success rate
- Latency: max 10s for 100 findings

✅ **Indexing:**
- Weekly rebuild: <1min for 1000 findings
- Query latency: <50ms warm, <5ms cached

✅ **Validation:**
- Contradiction detection: 0 contradictions integrated (or documented in decision log)
- Coverage: All HERMES regions have ≥10 integrated findings by week 12

✅ **Integration:**
- Latency: Validated finding → live in beliefs.json < 24 hours
- Accuracy: 100% of integrated findings correctly formatted

✅ **Documentation:**
- Audit report published every Monday
- Decisions log maintained in real-time
- All finding provenance tracked (which raw source → which HERMES region)

✅ **Reactive Loop:**
- Model failure → routed to research within 1 hour
- Research team responds within 24 hours (urgent tasks)

---

## DEPENDENCIES

- **Inputs from:**
  - 8 research teams (raw_findings/*.jsonl)
  - Inference Engine (failures.log)
  - Fact Checker (validation signals)

- **Outputs to:**
  - HERMES brain regions (beliefs.json, lexicon/core.json, etc.)
  - Training pipeline (research → training tensors)
  - UXUI Dashboard (metrics, vector DB visualization)
  - Research teams (urgent gap signals, cross-team query results)

- **Owns:**
  - Vector database (training/research/vector_db/)
  - Validated findings log (validated_findings.jsonl)
  - All documentation (docs/)
  - Integration specs (docs/integration/)
  - Weekly audit reports

---

## PHASE EXECUTION

**Week 1-2:** Setup
- Initialize vector DB schema
- Load embedding models
- Set up ingestion pipeline

**Week 2-8:** Ramp
- Nightly ingestion from all teams
- Build indices weekly
- Weekly audits
- Enable cross-team queries

**Week 8-12:** Integration
- Translate findings → HERMES regions
- Start writing to beliefs.json, lexicon, personas
- Integration specs finalized

**Week 12+:** Reactive Loop
- Watch failure stream
- Route model failures → research gaps
- Continuous cycle tightens

---

**This is the linchpin. Everything flows through Librarian.**
