# LIBRARIAN TEAM — Vector DB + Research Orchestration

**Leader:** Librarian (master archivist, knowledge integrator)  
**Team Size:** 7 supporting roles (all work autonomously on librarian branch)  
**Mission:** Ingest research findings → vectorize → index → cross-team queries → HERMES integration

---

## Team Structure

| Role | Duty | Autonomous Action |
|------|------|-------------------|
| **Librarian** | Master curator, coordination hub, nightly ingestion orchestrator | Run `librarian.py` every night at 00:00 UTC |
| **Vectorizer** | Multi-modal embedding (semantic, phonetic, structural) | Embed findings immediately on receipt |
| **Indexer** | Build + maintain 6 indices, conflict detection | Update indices every 100 findings or nightly |
| **Query Master** | Cross-team query orchestration, API responses | Serve GET endpoints with <50ms latency warm cache |
| **Contradiction Auditor** | Find conflicting findings across teams | Run daily audit, flag for editorial review |
| **Integration Mapper** | Route validated findings → HERMES regions | Generate JSON patches for each finding batch |
| **Data Janitor** | Cleanup duplicates, stale findings, format normalization | Run weekly, maintain data quality |

---

## Operational Details (Hardcoded)

### Nightly Ingestion Pipeline (00:00-02:00 UTC)

**Input:** `validated_findings.jsonl` (findings from all 8 research teams, validated by editorial)

**10-Stage Process:**

1. **Load + Validate**
   - Read `validated_findings.jsonl` (streaming, line by line)
   - Check: JSON syntax, required fields (team, finding_id, domain, confidence, sources)
   - Reject malformed → log to `rejected.jsonl`, alert Librarian

2. **Deduplicate**
   - Compute hash of finding (ignore timestamps, confidence scores)
   - Query vector DB: semantic similarity search (threshold 0.95)
   - If duplicate found → merge metadata, increment reference count
   - New findings → assign unique IDs

3. **Vectorize (Multi-Modal)**
   - Semantic: Embed finding text → 384-dim dense vector (float32)
   - Phonetic: Parse phonemes → 96-dim space (custom char-level encoding)
   - Structural: Parse syntax tree → 64-dim graph-based embedding
   - All embeddings → quantized for storage (semantic: int8 4:1, structural: int4 8:1)

4. **Classify + Route**
   - Use finding domain → determine HERMES region(s) (beliefs, lexicon, personas, etc.)
   - Multi-region findings → replicate across indices
   - Confidence score < 0.6 → flag for re-research, don't index yet

5. **Index into 6 Indices**
   - **Semantic Index**: 384-dim nearest-neighbor search, clustering
   - **Phonetic Index**: phoneme-family lookups, rhyme pattern searches
   - **Structural Index**: parse-tree similarity, constraint pattern matching
   - **Team-Origin Index**: filter by source team (for audit trails)
   - **Theme-Cluster Index**: k-means on semantic embeddings (60 clusters)
   - **Contradiction Index**: graph edges (finding_A conflicts_with finding_B, confidence_of_conflict)

6. **Conflict Detection**
   - Query contradiction index: "does this finding conflict with anything indexed?"
   - Compare: semantic similarity (>0.85), phonetic overlap (>0.7), structural incompatibility
   - Conflicts found → log to `contradictions.md` (editorial reviews, decides which to keep)
   - Both findings stay indexed until editorial verdict

7. **HERMES Integration**
   - For each finding, determine JSON patch (merge into beliefs.json, lexicon.json, etc.)
   - Generate atomic git commit with patch + audit trail
   - Apply patches only if no conflicts OR editorial pre-approved the contradiction

8. **Cache Warm-Up**
   - Pre-compute top 100 cross-team queries (most-asked lookups)
   - Cache results for <5ms latency on GET endpoints
   - Cache TTL: 1 hour (queries recomputed after new findings added)

9. **Metrics Update**
   - Log: total findings indexed, vectors stored, disk usage, query latencies
   - Update `docs/metrics/vector_db_status.md`
   - Alert if any latency SLA violated (semantic <50ms, phonetic <30ms, query API <100ms)

10. **Cleanup + Archive**
    - Compress old logs (>7 days) → `.gz`, move to `archive/`
    - Backup vector indices to `/backup/vectors_$(date +%Y%m%d).tar.gz`
    - Verify all writes → no silent failures, all findings accounted for

**Output:** Updated vector DB, HERMES brain files modified, metrics logged

---

## Cross-Team Query API (Hardcoded Endpoints)

All GET endpoints served via FastAPI running on port 8001 (separate from model server on 8000).

### 1. **GET /query/semantic**
Query by semantic meaning (e.g., "find all findings about love/heartbreak").
```
GET /query/semantic?q=<text>&threshold=0.7&limit=20
```
- Embed query text → 384-dim
- KNN search in semantic index (top 20 results, similarity > 0.7)
- Response: [{finding_id, team, text, confidence, similarity_score}]
- Latency SLA: <50ms warm, <500ms cold
- Cache: yes (top 100 queries pre-cached)

### 2. **GET /query/phonetic**
Query by phonetic pattern (e.g., "find all words that rhyme with 'sky'").
```
GET /query/phonetic?phonemes=<phoneme_string>&rhyme_scheme=AA&limit=20
```
- Decode phoneme string → search phonetic index
- Return words + examples that match rhyme scheme
- Response: [{word, phonemes, rhyme_class, example_lyrics[]}]
- Latency SLA: <30ms warm, <300ms cold
- Cache: yes

### 3. **GET /query/structural**
Query by syntax/constraint (e.g., "find all lyrics with 4-line verses + chorus").
```
GET /query/structural?pattern=<parse_tree>&limit=20
```
- Search structural index for matching constraints
- Return findings + template patterns
- Response: [{finding_id, pattern_name, constraints[], examples[]}]
- Latency SLA: <100ms warm, <500ms cold
- Cache: yes

### 4. **GET /query/by-team**
Query by research team (e.g., "show me everything Semantic Cartographers found").
```
GET /query/by-team?team=Semantic%20Cartographers&limit=100
```
- Filter team-origin index
- Return all findings from that team (with timestamps, confidence, refinements)
- Response: [{finding_id, created_at, refined_at, versions[], current_confidence}]
- Latency SLA: <20ms warm
- Cache: yes (one per team)

### 5. **GET /query/contradictions**
Query contradiction graph (e.g., "what findings contradict each other?").
```
GET /query/contradictions?threshold=0.6&limit=50
```
- Traverse contradiction index (graph edges with confidence scores)
- Return conflicting pairs + conflict strength
- Response: [{finding_a_id, finding_b_id, conflict_reason, conflict_confidence}]
- Latency SLA: <200ms warm
- Cache: yes (graph structure cached)

### 6. **GET /query/hermes-readiness**
Check which findings are ready for HERMES integration (confidence ≥ 0.75, no unresolved conflicts).
```
GET /query/hermes-readiness?strict=true&limit=100
```
- Filter findings: confidence ≥ 0.75, conflicts resolved OR editorial approved
- Return ordered by confidence + dependency readiness
- Response: [{finding_id, team, hermes_region, confidence, ready_for_merge}]
- Latency SLA: <150ms warm
- Cache: no (always fresh, re-run nightly)

---

## Autonomy Rules (Hardcoded Decision Logic)

**Librarian acts AUTONOMOUSLY on these rules — no waiting for prompts:**

1. **Ingestion Failures → Auto-Retry**
   - Finding validation fails? Log + retry 3x before alerting
   - Vector embedding fails? Fall back to default zeros, log incident
   - Index update fails? Roll back, log incident, alert if >3 consecutive failures

2. **Conflicts Detected → Auto-Route to Editorial**
   - If contradiction_confidence > 0.8: mark finding BLOCKED until editorial approves
   - If 0.6 ≤ contradiction_confidence ≤ 0.8: index both findings but flag in queries
   - If contradiction_confidence < 0.6: ignore, index both normally

3. **Latency SLA Breach → Auto-Scale**
   - If query latency > SLA: add more vector index shards (if space available)
   - If still breaching: alert Disruptor (security team) — possible DoS attack?

4. **Data Quality Issues → Auto-Cleanup**
   - Duplicate findings (>0.95 semantic similarity): merge, keep highest-confidence version
   - Stale findings (>30 days old, zero references): archive, don't delete
   - Malformed metadata: attempt parse repair, log if repair fails

5. **Cross-Team Inconsistencies → Auto-Log**
   - If Team A says "theme X = happy" and Team B says "theme X = sad": log contradiction
   - Librarian decides: if confidence difference >0.3, route to Decision Cartographers for resolution
   - If tied: mark ambiguous, query results show both interpretations

6. **HERMES Integration Readiness → Auto-Trigger**
   - If 50+ findings queue for HERMES integration + no unresolved conflicts: auto-trigger merge
   - Wait for editorial approval only if conflicts detected
   - Merge runs nightly at 02:30 UTC (after ingestion pipeline completes)

---

## Librarian's Decision Framework (Hardcoded)

**When two findings conflict, Librarian decides using this hierarchy:**

1. **Confidence-Weighted Vote**: Higher confidence finding wins (unless editorial overrides)
2. **Source Authority**: Team with better historical accuracy (tracked per-team) gets priority
3. **Recency**: Newer findings override old ones (research evolves)
4. **Editorial Veto**: If flagged "resolved contradiction," use editorial's pick
5. **Ambiguity Flag**: If tied, mark finding as "multiple valid interpretations exist"

---

## Librarian's Weekly Audit (Every Friday 18:00 UTC)

**Comprehensive consistency check:**

1. **Data Integrity**
   - Verify all findings accounted for in all 6 indices
   - Check vector embeddings are normalized
   - Validate quantized representations (no NaN, no Inf)

2. **Team Performance**
   - Which team has highest acceptance rate?
   - Which team has most contradictions (needs re-training)?
   - Which team's findings integrated fastest into HERMES?

3. **HERMES Brain Health**
   - Are all regions getting updates? (beliefs, lexicon, personas, patterns, occasions, crossroads, roadmap)
   - Any regions lagging behind (stale findings)?
   - Consistency check: do beliefs align with lexicon definitions?

4. **Query Performance**
   - Which queries are slowest? (optimize those indices)
   - Which queries are most requested? (pre-cache more)
   - User satisfaction: any failed queries?

5. **Contradiction Trends**
   - Are contradictions decreasing (research converging)?
   - Or increasing (new teams adding complexity)?
   - What's the contradiction resolution rate?

**Output:** `docs/AUDIT_REPORT.md` (Notion-exportable)

---

## Implementation Checklist (Weeks 1-2)

- [ ] **Week 1:** Librarian team structure defined + API specs written
- [ ] **Week 1:** `librarian.py` script written (10-stage pipeline)
- [ ] **Week 1:** FastAPI server running on port 8001 (6 endpoints)
- [ ] **Week 1:** First research findings ingested (test run with Librarian batch)
- [ ] **Week 2:** Nightly ingestion pipeline automated (cron job)
- [ ] **Week 2:** Conflict detection working (contradiction index live)
- [ ] **Week 2:** Cross-team queries tested (all 6 endpoints responding <SLA)
- [ ] **Week 2:** HERMES brain auto-integration working (atomic commits)
- [ ] **Week 2:** Weekly audit running (Friday reports ready)

---

## Failure Modes (What Librarian Watches For)

| Failure Mode | Detection | Auto-Recovery | Escalation |
|---|---|---|---|
| Duplicate findings | Semantic similarity >0.95 | Merge, keep high-confidence | If merge fails, alert |
| Conflicting findings | Contradiction index alerts | Log + route to editorial | If >5 conflicts/day, alert |
| Vector embedding crash | Catch exception | Fall back to zeros | Alert after 3 failures |
| Query latency breach | Timer on GET endpoints | Add index shard / cache | Alert if >5 consecutive breaches |
| Index corruption | Verify checksums | Roll back to backup | Alert immediately |
| HERMES integration fails | Catch git commit error | Log + queue for retry | Alert if >1 hour backlog |
| Data loss | Compare before/after counts | Restore from backup | Alert immediately + post-mortem |

---

## Success Metrics (Librarian Tracks These)

- **Ingestion Latency:** <100ms per finding (including vectorization + indexing)
- **Query Latency:** semantic <50ms warm, phonetic <30ms warm, API <100ms
- **Data Quality:** 95%+ of findings successfully indexed on first try
- **Conflict Resolution:** <24 hours from detection to editorial verdict
- **HERMES Integration:** 100% of approved findings → HERMES within 2 hours
- **Team Alignment:** Contradiction rate <5% (teams learning from each other)
- **Cache Hit Rate:** >80% on top 100 queries
- **Availability:** Vector DB uptime >99.9%, all 6 endpoints live

---

**Status:** READY. Librarian team structure hardcoded. Awaiting first findings from research teams to begin autonomous ingestion.
