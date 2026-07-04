# Librarian Research Team

**Team Role:** Vector database architect, knowledge graph curator, cross-team query orchestration, finding validation, HERMES integration routing

**Mission Statement:** Enable the Kudbee lyric diffusion model to learn from all 8 research teams simultaneously by maintaining a federated, queryable vector database that routes findings to HERMES brain regions and feeds model failures back to research gaps.

---

## Domain Vocabulary

| Term | Definition | Example |
|------|-----------|---------|
| **Finding** | Discrete knowledge unit produced by research team (structured JSON with confidence score, provenance, and text embedding) | `{"text": "Internal rhymes create tension in chorus", "team": "pattern_linguists", "confidence": 0.87, "vector": [0.12, -0.45, ...]}` |
| **Vector Embedding** | Semantic/phonetic numerical representation (float array) of finding text, enabling similarity search and clustering | 384-dim semantic embedding or 96-dim phonetic embedding from embedding model |
| **Semantic Index** | Multi-dimensional search index using cosine similarity to find thematically related findings across all teams | Query: "love cluster findings" → returns findings semantically near love-vector |
| **Phonetic Index** | IPA-based search index for rhyme families, phoneme sequences, and pronunciation-dependent patterns | Query: "words rhyming with 'love'" → returns phonetic matches (dove, glove, above) |
| **Theme Cluster** | K-means grouping of semantically similar findings (e.g., all "identity" theme findings grouped together) | 60 theme clusters covering emotions, narrative archetypes, stylistic modes |
| **Contradiction Graph** | Directional graph where edges link findings that make opposite claims about the same lyrical phenomenon | Finding A: "Internal rhyme weakens flow" ← contradicts → Finding B: "Internal rhyme heightens complexity" |
| **Confidence Score** | Float 0.0-1.0 reflecting research team's certainty in finding (subjective estimate + validation evidence) | 0.95 = highly confident; 0.60 = exploratory; 0.30 = flagged for revision |
| **Validation Status** | Lifecycle state of finding: `pending_validation` → `verified` → `integrated` → `deployed` | Fact Checker sets to "verified"; QA sets to "integrated" after HERMES sync |
| **Integration Readiness** | Boolean/score indicating whether finding is formatted correctly, non-contradictory, and ready to write to HERMES brain regions | Must pass: schema check, contradiction audit, confidence gate, format validation |
| **HERMES Region** | Component of lyric model's "brain" (beliefs.json, lexicon/core.json, personas.json, etc.) where findings are written as model inputs | Finding about "love" theme → integrated into beliefs.json#/affective/warmth/love |
| **Query Routing** | Multi-path search mechanism determining which index (semantic/phonetic/team/theme) to use based on query intent | Q: "phonetic team, show me semantic findings about 'love' " → (team=phonetic, theme=love, index=semantic) |
| **Ingestion Pipeline** | Nightly batch process: read raw findings → validate schema → embed → store in DB → build indices → log metadata | Runs 22:00 UTC daily; 100 findings processed in <10 seconds |
| **Latent Geometry** | Principal component analysis across all finding vectors to discover underlying dimensions of lyrical space | 8 principal components explain 87% of variance in thematic/structural findings |
| **Anomaly Signal** | Findings that deviate significantly from established patterns; routed to research teams as high-priority discovery leads | Detection: outliers in theme-cluster space + low-frequency phonetic patterns |
| **Decision Log** | Append-only record of all contradictions resolved, integration choices made, and confidence calibrations performed | Used for model training: decisions become training signals for Model V4 |
| **Traceability Chain** | Complete provenance trail from raw research finding → embedded vector → indexed → validated → integrated into HERMES → model prediction | Enables blame assignment when model fails or finding proves incorrect |
| **Cross-Domain Synthesis** | Process of resolving conflicts between multiple teams' findings and identifying complementary insights | Example: Pattern Linguists say "rhyme scheme X is common"; Phonetic team says "rhyme scheme X is phonetically difficult" → synthesis: "X is common but requires skilled execution" |

---

## Research Questions

### Phase 1 (Weeks 2-4): Foundational Understanding
1. **What is the optimal dimensionality for semantic embeddings?** Should we use 384-dim (high fidelity, slower search) or reduce to 256-dim (faster, lossy)? How much fidelity loss is acceptable before model performance degrades?

2. **How should we weight findings from different research teams in our vector indices?** Equal weighting, or confidence-normalized? Does equal weighting for a 0.6-confidence Linguist finding vs. 0.95-confidence Phonetic finding distort downstream model learning?

3. **Can we auto-detect contradictions using embedding similarity alone?** When two findings have opposite semantic meaning (learned via labels), are they detectably opposite in embedding space? What similarity threshold flags a contradiction?

### Phase 2 (Weeks 5-8): Integration & Validation
4. **What is the highest-confidence finding threshold for safe HERMES integration?** Current gate is 0.8; should it be 0.75 (faster flow, more risk) or 0.85 (safer, slower integration)? How many integrated findings cause model degradation vs. improvement?

5. **How do theme clusters correlate with actual lyric generation success?** When model generates lyrics in a high-confidence theme cluster vs. edge-case cluster, does success rate differ? By how much?

6. **Which research teams produce findings most predictive of model improvement?** After training, which team's integrated findings reduce failure rate most? Phonetic vs. Semantic vs. Style?

### Phase 3 (Weeks 9-12): Recursive Loop
7. **How quickly can we retrain after new findings arrive?** Current assumption: 20 min retraining on new vectors. Actual time? Can we achieve sub-10-min retraining to close the feedback loop tighter (1-day instead of 3-day cycle)?

8. **What failure patterns indicate research gaps vs. engineering problems?** When model fails to generate in-rhyme lyrics, is the gap "need more rhyme-pair findings" or "inference constraint not enforced"? How do we distinguish?

9. **Can anomaly detection in vector space discover novel lyrical patterns before research teams consciously investigate?** Train autoencoder on finding-vectors; outliers = research leads. Do these leads yield high-quality findings?

### Phase 4 (Weeks 13-16): Optimization
10. **What is the optimal ingestion frequency for the recursive loop?** Nightly batch (current) vs. real-time streaming? Trade-off: latency (real-time better) vs. search index churn (batch better)?

---

## Success Metrics

| Metric | Target | Measurement | Owner | Frequency |
|--------|--------|-------------|-------|-----------|
| **Ingestion Latency** | <100ms per finding; 100 findings <10s total | Time from raw JSONL read to DB commit, measured per batch | Librarian | Nightly (automated) |
| **Ingestion Accuracy** | 100% schema pass rate; 0 malformed embeddings | Count of validation errors, embedding dimension checks | Librarian | Nightly (automated) |
| **Query Latency (warm cache)** | <50ms semantic query, <5ms cached result | Stopwatch on API response time for cross-team queries | QA Lead | Weekly (load test) |
| **Contradiction Detection Recall** | 95%+ of human-verified contradictions found by auto-detection | Manual audit of 50 random finding pairs with opposite labels; count auto-detections | Fact Checker | Weekly |
| **Validation Coverage** | All HERMES regions have ≥10 integrated findings by Week 12 | Count of findings per brain region (beliefs.json, lexicon, personas, etc.) | Librarian | Weekly |
| **Integration Latency** | Validated finding → live in HERMES < 24 hours | Timestamp from validation mark to HERMES commit | Librarian | Per finding |
| **Integration Accuracy** | 100% of integrated findings correctly formatted (pass schema, no truncation) | JSON schema validation + spot checks by HERMES QA | QA Lead | Weekly |
| **Model Failure Routing Time** | Failure → routed to research team < 1 hour | Timestamp from inference error log to research agent alert | Librarian | Real-time (per failure) |
| **Research Response Time** | Team responds to urgent routing signal < 24 hours | Timestamp from alert to team starting research task | Research Director | Weekly |
| **Cross-Team Query Success** | 90%+ of queries return relevant results (manual relevance scoring) | Ask each team to query vector DB weekly; score results 1-5 | QA Lead | Weekly |
| **Indices Freshness** | Rebuild weekly takes <1 minute for 1000+ findings | Stopwatch on full index rebuild (semantic, phonetic, theme, etc.) | Librarian | Weekly (automated) |
| **Documentation Currency** | All audit reports published on schedule; 0 stale metrics | Check if AUDIT_REPORT.md, DECISIONS.md updated weekly/daily | Librarian | Weekly |
| **Team Quality Scores** | Track per-team average confidence; target 0.80+ | Mean confidence of all findings from team; flag teams < 0.75 | Senior Editor | Weekly |
| **Anomaly Detection Signal** | ≥1 novel research lead per week from outlier detection | Count of high-quality findings from "auto-discovered anomalies" | Research Director | Weekly |
| **Recursive Loop Cycle Time** | Trend from 3-day → 1-day by Week 16 | Time from model failure → research finding → retrain → improved model | Training Lead | Bi-weekly |

---

## Dependencies

### Upstream Dependencies (Inputs)

| Team | Provides | Format | Frequency | SLA |
|------|----------|--------|-----------|-----|
| **8 Research Teams** | Raw findings (512 target by Week 8) | JSONL: `{text, team, confidence, theme, source}` | Nightly append | Append by 22:00 UTC |
| **Inference Engine** | Model failure logs | JSONL: `{timestamp, theme, failure_reason, expected, generated}` | Real-time stream | Logged <1s after failure |
| **Fact Checker** | Validation signals (spot-checked findings marked verified/needs-revision) | JSON: `{finding_id, status, notes}` | Weekly (5-10 findings) | By Friday 17:00 UTC |
| **Training Lead** | Retraining success/failure signals | JSON: `{num_findings_ingested, loss_delta, improved_categories}` | Post-training | <1h after training complete |

### Downstream Dependencies (Outputs)

| Team | Consumes | Format | Frequency | SLA |
|------|----------|--------|-----------|-----|
| **Model Architect** | Integrated findings mapped to HERMES regions (guidance on what brain structures to use) | Markdown specs: `docs/integration/{region}.md` | Bi-weekly | Updated after major findings sync |
| **Training Lead** | Validated findings ready for training tensor generation (which findings have high confidence + passed audit) | JSONL: `validated_findings.jsonl` (append-only) | Daily at 08:00 UTC | Must be ready for 09:00 UTC training start |
| **Inference Engine** | HERMES brain regions (beliefs, lexicon, personas, etc.) with integrated findings (used during generation to bias/constrain output) | JSON brain files in `brain/` folder | Per-integration | Deployed to inference within 1 hour of commit |
| **QA Lead** | Cross-team query results (for validating findings used in generation) | JSON: query API responses with provenance | On-demand | <50ms response |
| **8 Research Teams** | Urgent research routing (when model fails, which gaps discovered) + cross-team query results | Alert message + JSON query results | Real-time + weekly | Alert <1h from failure; queries <5min from request |
| **UXUI Agent** | Metrics + vector DB visualization data (dashboard of ingestion, validation, integration progress) | JSON: metrics snapshots, embedding visualizations | Daily + real-time | Dashboards auto-refresh hourly |
| **Senior Editor** | Quality audit report (which teams have high/low quality, contradictions, coverage gaps) | Markdown: `docs/AUDIT_REPORT.md` | Weekly (Monday 09:00 UTC) | Used to plan editorial workflow |

### Cross-Dependencies (Peer Coordination)

| Peer Team | Interaction | Frequency |
|-----------|-------------|-----------|
| **Semantic Cartographers** | Query: help validate theme clusters; provide theme vector definitions | Bi-weekly sync |
| **Phonetic Embeddors** | Query: phonetic index performance, rhyme family coverage; validate IPA encoding | Bi-weekly sync |
| **Pattern Linguists** | Query: structural patterns well-represented in vector space; identify under-researched patterns | Bi-weekly sync |
| **Decision Cartographers** | Collaborate: choice-point findings → contradiction graph edges | Weekly sync |
| **Latent Geometers** | Collaborate: PCA dimensions discovery, eigenvalue analysis of finding vectors | Bi-weekly sync |

### External Dependencies

| Resource | Purpose | Constraint | Owner |
|----------|---------|-----------|-------|
| **Embedding Model (SentenceTransformers)** | Generate 384-dim semantic vectors for all findings | Model must be stable (no version changes mid-cycle) | Data Engineer |
| **Vector DB (Neo4j or SQLite + FAISS)** | Store findings + indices, enable <50ms queries | Schema locked; migration plan required if changes | Infrastructure |
| **Git repo** | Version control for all HERMES brain files, audit logs, decision logs | Librarian owns all branches; PRs reviewed by Senior Editor | Librarian |

---

## Key Responsibilities Summary

### Week 1 (Setup & Initialization)
- [ ] Initialize vector DB schema (Neo4j or SQLite + embeddings folder)
- [ ] Load embedding model (verify 384-dim output, latency <20ms per finding)
- [ ] Create ingestion pipeline script (read JSONL, validate, embed, store)
- [ ] Set up 6 index structures (placeholder implementations)
- [ ] Initialize validated_findings.jsonl append-only log
- [ ] Create AUDIT_REPORT.md, DECISIONS.md templates
- [ ] Document query API + cross-team usage guide

### Weeks 2-8 (Research Ramp & Ingestion)
- [ ] Run nightly ingestion (8 teams × ~64 findings/week = ~512 total by Week 8)
- [ ] Rebuild indices weekly
- [ ] Spot-check 5-10 findings weekly with Fact Checker
- [ ] Detect contradictions; log in DECISIONS.md
- [ ] Enable cross-team queries (teams use to coordinate research)
- [ ] Publish weekly AUDIT_REPORT.md (coverage, quality, gaps)

### Weeks 9-12 (Validation & Integration)
- [ ] Validate integration readiness (confidence gates, schema checks, no contradictions)
- [ ] Translate high-confidence findings → HERMES JSON structures
- [ ] Write findings to beliefs.json, lexicon/core.json, personas.json, etc.
- [ ] Create integration traceability log
- [ ] Monitor model performance post-integration
- [ ] Refine confidence thresholds based on model signal

### Weeks 13-20 (Recursive Loop & Optimization)
- [ ] Watch failure stream from inference engine
- [ ] Route gaps to research teams (urgent signals)
- [ ] Retrain on new findings daily (coordinate with Training Lead)
- [ ] Anomaly detection: discover novel patterns
- [ ] Tighten feedback loop (target: 1-day cycle time)
- [ ] Maintain all documentation (Librarian-owned)

---

## Architecture Artifacts Owned by Librarian

| Artifact | Location | Purpose | Update Frequency |
|----------|----------|---------|------------------|
| Vector Database | `training/research/vector_db/findings.db` | Stores findings + embeddings + metadata | Nightly (append) |
| Validated Findings Log | `training/research/validated_findings.jsonl` | Append-only record of all post-audit findings | Nightly |
| Embeddings Indices | `training/research/vector_db/embeddings/*.pkl` | Serialized semantic/phonetic/theme/etc. indices | Weekly (rebuild) |
| AUDIT_REPORT | `docs/AUDIT_REPORT.md` | Weekly quality snapshot (coverage, contradictions, team scores) | Weekly (Monday) |
| DECISIONS | `docs/DECISIONS.md` | Contradiction resolution decisions + confidence calibrations | Per-decision (real-time append) |
| Integration Specs | `docs/integration/{region}.md` | How to translate findings → each HERMES brain region | Bi-weekly (after major syncs) |
| System Documentation | `docs/SYSTEM.md` | Master blueprint (auto-updated with metrics) | Weekly |
| Velocity Dashboard | `docs/VELOCITY_DASHBOARD.md` | Team progress, blockers, timeline tracking | Weekly |
| Execution Log | `docs/EXECUTION_LOG.md` | Weekly progress journal (what happened, what's next) | Weekly (Friday) |
| Query API Spec | `docs/QUERY_API.md` | Documentation for cross-team query interface | One-time (Week 1) + updates as needed |

---

## Collaboration Model

**Daily Standup (15 min, async via Discord/Slack):**
- Current ingestion status (# findings processed, any errors)
- Today's integration targets (which findings → which HERMES regions)
- Blockers (embedding model issues, DB schema questions)

**Weekly Sync (30 min, all 8 research teams + Senior Editor):**
- AUDIT_REPORT walkthrough (quality scores, coverage gaps, anomalies)
- Urgent research routing (model failures that need response)
- Cross-team query results & coordination

**Bi-Weekly 1:1 with Training Lead:**
- Validated findings ready for tensor generation
- Model performance signal (which integrated findings help, which hurt)
- Retraining schedule coordination

**Weekly 1:1 with Senior Editor:**
- Contradiction resolution review
- Decision log review (confidence calibrations)
- Integration accuracy spot-checks

**Ad-hoc (as needed):**
- Emergency routing when model failure cluster detected
- Integration blocker resolution (schema, format issues)
- Anomaly detection leads for research teams

---

## Success Criteria (Week 1 Checklist)

By end of Week 1, Librarian team is ready if:

- [ ] Vector DB initialized & schema documented
- [ ] Embedding model loaded & latency validated (<20ms/finding)
- [ ] Ingestion pipeline working (test with mock data, <100ms per finding)
- [ ] 6 index structures designed (not yet populated, but structure clear)
- [ ] Query API spec drafted + example queries documented
- [ ] AUDIT_REPORT template created (shows team, findings count, avg confidence, gaps)
- [ ] DECISIONS.md template created (contradiction resolution format defined)
- [ ] All 8 research teams + Librarian coordinated (shared understanding of raw finding format)
- [ ] Training/research/ directory structure set up with all required folders
- [ ] GitHub PR raised: "Initialize Librarian research team framework"

**Green Signal:** By Monday Week 2, first nightly ingestion runs successfully.

---

**Document Owner:** Librarian Research Team  
**Last Updated:** 2026-01-04  
**Status:** ACTIVE — Execution in progress
