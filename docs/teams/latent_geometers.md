# Latent Geometers

**Team Mission:** Map, analyze, and validate the latent space geometry of lyric generation. We discover the principal dimensions that explain lyric variation, identify semantic clusters, and chart the crossroads where design choices create branching outcomes.

**Duration:** 20 weeks (Weeks 2–8 core research, Weeks 9–20 continuous refinement)  
**Owner:** Lead Researcher  
**Status:** Week 1 Charter

---

## Domain Vocabulary

| Term | Definition | Example/Context |
|---|---|---|
| **Latent Space** | Compressed vector representation where semantic/phonetic/structural attributes cluster by similarity | All 500+ song embeddings live in shared 384-dim semantic space |
| **Principal Component Analysis (PCA)** | Statistical technique that identifies orthogonal dimensions explaining max variance in data | First 8 PCA dims capture 87% of variance across theme+rhyme+meter variations |
| **Semantic Cluster** | Group of similar findings/concepts that co-activate in latent space (e.g., "love" cluster contains romantic, tender, vulnerable themes) | Love cluster: romantic[0.92], tender[0.88], vulnerable[0.84], intimate[0.81] |
| **Phonetic Embedding** | 96-dim vector encoding sound/rhythm properties: syllable count, stress patterns, rhyme family | "Moon" [96-dim] groups with "June", "soon", "croon" in rhyme-family subspace |
| **Structural Embedding** | 64-dim vector for meter, line length, rhyme scheme, stanza patterns | AABB pattern [64-dim] distinct from ABAB; clusters by regularity |
| **Semantic Embedding** | 384-dim vector for themes, emotions, imagery, narrative | "Urban grit" [384-dim] loads high on concrete nouns, street lexicon, conflict themes |
| **Crossroads** | Decision points where small latent-space changes produce qualitatively different outputs (e.g., switching persona flips semantic attention) | Theme="loss" + Persona="optimist" vs. Persona="cynic" creates 2 divergent lyric families |
| **Dimensionality Reduction** | Technique to project high-dim data into lower dims while preserving structure; we use PCA, UMAP, t-SNE for visualization | From 384-dim semantic space → 2-dim for interactive dashboard |
| **Variance Explained** | % of total data variability captured by retained dimensions; higher = better compression without info loss | First 8 PCA dims → 87% variance; next 8 dims → 11% (diminishing return) |
| **Cluster Validity** | Metrics quantifying cluster quality: silhouette score, Davies-Bouldin index, intra-cluster cohesion | Silhouette[theme_clusters]=0.74 (good); silhouette[rhyme_clusters]=0.91 (excellent) |
| **Contradiction Graph** | Directed graph where nodes=findings, edges=contradictions/conflicts; we identify minimal-cut contradictions | Finding A ("Love = sacrifice") contradicts Finding B ("Love = joy") on emotional-valence axis |
| **Vector Routing** | Algorithm mapping input constraints (theme, persona, rhyme) to relevant latent subspaces for efficient retrieval | Input(theme="rebellion") → top-3 PCA dims for defiance + anger + independence |
| **Anomaly Detection** | Identifying outlier findings/generations that deviate from cluster norms; signals novel patterns for research | Lyric that succeeds despite violating 3 known patterns → new structural archetype |
| **Latent Geometry Quality** | How well latent space geometry enables inference: separation of themes, smooth interpolation, low hallucination, fast retrieval | Quality↑ if theme-neighbors are semantically coherent AND distant from contradicting themes |
| **Principal Dimensions** | The 8 orthogonal axes explaining max variance; interpretable as "latent factors" (e.g., formality, emotion intensity, narrative complexity) | Dim1=formality (casual↔formal), Dim2=imagery-density (abstract↔vivid), Dim3=narrative-scope (micro↔macro) |
| **Interpolation** | Smooth transition between two points in latent space; used to validate manifold structure | Moving from Romantic(Love) → Cynical(Love) via linear path should yield progressively skeptical outputs |
| **Subspace Alignment** | Matching same semantic concept across different embeddings (phonetic, semantic, structural) | "Rhyme family" in phonetic space should align with "theme coherence" in semantic space |
| **Embedding Alignment** | Process ensuring all four token streams (phonetic/semantic/structural/lexicon) agree on similarity; measures via cosine or Euclidean distance | Phonetic sim(moon, June)=0.95 should align with semantic sim if both rhyme words used in love themes |

---

## Research Questions

1. **What are the 8 principal dimensions that explain ≥85% of variance across all lyric-generation decisions?**
   - Sub-questions: How are these dimensions distributed (power-law or uniform)? Which dimensions matter most for inference speed? How do they align with human interpretability (formality, emotion, etc.)?
   - Success: Identify 8 orthogonal dims; document each with ≥3 interpretable examples; show 85%+ variance capture.

2. **How do semantic clusters (themes) organize in latent space, and are there hidden sub-clusters within major themes?**
   - Sub-questions: What is the silhouette score for theme clustering? Do sub-clusters (e.g., "romantic love" vs. "familial love") emerge naturally? Can we predict cluster membership from a novel finding's vector?
   - Success: Map ≥15 major themes + ≥30 sub-themes; achieve silhouette ≥0.70; validate via cross-team agreement.

3. **What are the crossroads (latent-space decision points) where model output branches into qualitatively different lyric families?**
   - Sub-questions: Which pairs of constraints create mutual exclusion (e.g., "formal" + "slang-heavy" cannot co-exist)? Can we predict output diversity from crossroads proximity? Do crossroads correlate with model failure modes?
   - Success: Identify ≥20 crossroads; classify as "hard" (mutually exclusive) or "soft" (unlikely combination); predict output branching with >80% accuracy.

4. **How well does the latent space support efficient retrieval and inference (vector routing)?**
   - Sub-questions: What is the average query latency (semantic search) vs. brute-force? How many vector indices do we need? Can we prune 80% of irrelevant findings and still maintain >95% accuracy?
   - Success: <50ms query latency (warm cache); <200ms cold cache; maintain >95% relevance; index compression >10×.

5. **Where do contradictions exist in latent space, and can we resolve them algorithmically?**
   - Sub-questions: How many contradictions exist across the 500+ findings? Are they resolvable via axis-aligned reframing or do they represent true conflicts? Can we auto-detect contradictions in new findings?
   - Success: Contradiction graph with <5% unresolved conflicts; automated detection achieves >85% precision; resolution strategy documented for each contradiction.

6. **How does interpolation behave in latent space, and does linear path between theme-A and theme-B produce coherent intermediate lyrics?**
   - Sub-questions: Do intermediate points on linear paths lie on the data manifold? Which interpolation methods (linear, geodesic, Bézier) preserve lyrical quality? Can we use interpolation to explore the space of valid themes?
   - Success: Linear interpolation produces ≥80% coherent intermediate lyrics; geodesic path stays on manifold; 10-step interpolation from theme-A to theme-B is perceptually smooth.

7. **How do the four token streams (phonetic, semantic, structural, lexicon) align geometrically in their respective latent spaces?**
   - Sub-questions: Do similar-rhyming words cluster in phonetic space AND appear in semantically coherent themes? Is structural variety orthogonal to semantic themes? How do lexicon masks affect geometry?
   - Success: Cross-stream alignment >0.80 (cosine sim); orthogonality verified via PCA; no leakage between streams; all 4 streams contribute to routing.

8. **What is the robustness of latent geometry to new data? How do new findings shift clusters, and can we update incrementally?**
   - Sub-questions: If we add 50 new findings per week, how much do cluster boundaries drift? Can we incrementally update PCA/UMAP without full recompute? What's the minimum finding count before a new sub-cluster becomes statistically significant?
   - Success: Cluster drift <5% with 50 new findings/week; incremental PCA update <100ms; statistical significance threshold defined; online update algorithm validated.

---

## Success Metrics

| Metric | Target | Measurement Method | Owner | Frequency |
|---|---|---|---|---|
| **Principal Dimensions Identified** | 8 dims explaining ≥85% variance | PCA on aggregated findings; variance ratio sum | Lead Researcher | Week 3 |
| **Semantic Cluster Silhouette Score** | ≥0.70 overall; ≥0.75 for major themes | Scikit-learn silhouette_score() on theme clusters | Cluster Analyst | Week 5 |
| **Sub-Cluster Discovery** | ≥30 sub-clusters from ≥15 major themes | Hierarchical clustering + manual validation | Cluster Analyst | Week 6 |
| **Crossroads Identified** | ≥20 crossroads; ≥80% hard vs. soft accuracy | Identify via PCA divergence + model validation testing | Decision Analyst | Week 7 |
| **Vector Query Latency (Warm Cache)** | <50ms (avg); <100ms (p95) | Benchmark semantic search across 500 findings | Performance Analyst | Week 8 |
| **Vector Query Latency (Cold Cache)** | <200ms (avg); <500ms (p95) | Benchmark cold FAISS/HNSW load + search | Performance Analyst | Week 8 |
| **Retrieval Accuracy @ 80% Pruning** | ≥95% (top-K correct despite filtering) | Evaluate top-1/5/10 recall after pruning | Performance Analyst | Week 8 |
| **Index Compression Ratio** | ≥10× (e.g., 500 findings → ≤50MB indices) | Measure serialized index size; compare to raw embeddings | Performance Analyst | Week 8 |
| **Contradiction Detection Precision** | ≥85% (auto-detected contradictions vs. manual) | F1-score on held-out contradiction set | Validation Analyst | Week 7 |
| **Contradiction Resolution Rate** | <5% unresolved after taxonomy pass | Count post-categorization true conflicts | Resolution Engineer | Week 8 |
| **Linear Interpolation Coherence** | ≥80% of intermediate lyrics rated "coherent" | Human raters (3+ per lyric) on Likert scale | QA Lead | Week 9 |
| **Geodesic Path Manifold Stay** | ≥90% of geodesic steps on manifold | Measure distance to training data manifold | Geometry Analyst | Week 9 |
| **Stream Alignment (Cross-Stream Cosine)** | ≥0.80 overall; ≥0.85 for semantic↔structural | Compute alignment matrix between all 4 streams | Alignment Analyst | Week 8 |
| **Lexicon Stream Orthogonality** | Cosine sim(lexicon, semantic) <0.30 | Verify lexicon space independent of semantics | Alignment Analyst | Week 8 |
| **Cluster Drift (50 new findings/week)** | <5% boundary movement | Recompute clusters weekly; measure Jaccard/Rand index | Stability Analyst | Week 10+ |
| **Incremental PCA Update Time** | <100ms (50 new findings) | Benchmark sklearn.decomposition.incremental_pca | Performance Analyst | Week 10 |
| **New Sub-Cluster Statistical Significance** | Defined threshold (e.g., n>10, silhouette >0.60) | Hypothesis test on cluster stability | Stability Analyst | Week 10 |
| **Documentation Completeness** | 100% of findings vectorized + cited | All 500+ findings have traceability record | Documentation Lead | Ongoing |
| **Cross-Team Agreement on Clusters** | ≥80% pairwise agreement (theme labels) | Multi-rater κ (Cohen's kappa) across teams | Validation Analyst | Week 7 |
| **Anomaly Detection Precision** | ≥75% true anomalies vs. noise | Precision/recall on held-out anomaly set | Anomaly Analyst | Week 9 |

---

## Dependencies

### Upstream Teams (Findings → Our Vectorization)

1. **[Pattern Linguists](./pattern_linguists.md)**
   - Deliverable: 500+ structural findings (meter, rhyme scheme, stanza patterns)
   - We need: Findings in standardized JSON format by Week 2
   - Sync point: Weekly; we query for new findings every Friday

2. **[Semantic Cartographers](./semantic_cartographers.md)**
   - Deliverable: 400+ theme/emotion findings with confidence scores
   - We need: Theme vectors (384-dim) or raw theme descriptions to embed by Week 3
   - Sync point: Bi-weekly; theme clusters may shift; we track changes

3. **[Phonetic Embeddors](./phonetic_embeddors.md)**
   - Deliverable: 1000+ word embeddings (96-dim phonetic) + rhyme families
   - We need: Phonetic vectors + rhyme-family metadata by Week 3
   - Sync point: Weekly; new words feed into phonetic subspace

4. **[Style Archeologists](./style_archeologists.md)**
   - Deliverable: 50+ archetype findings (narrative voice, emotional tone, imagery style)
   - We need: Archetype vectors (384-dim) for persona sub-clustering by Week 4
   - Sync point: Bi-weekly; archetypes may split/merge

5. **[Decision Cartographers](./decision_cartographers.md)**
   - Deliverable: 100+ choice-point findings (constraint interactions, trade-offs)
   - We need: Crossroads vectors + mutual-exclusion annotations by Week 5
   - Sync point: Weekly; crossroads are high-signal for inference

6. **[Values Stewards](./values_stewards.md)**
   - Deliverable: 50+ ethical constraint findings (banned words, value-coherence)
   - We need: Constraint vectors + conflict graph by Week 6
   - Sync point: Bi-weekly; constraints rarely change but deeply impact geometry

7. **[Phonetic Embeddors](./phonetic_embeddors.md) + [Pattern Linguists](./pattern_linguists.md)** (for contradiction detection)
   - Deliverable: Cross-team conflict registers (if Pattern says AABB is common but Semantic says it's rare for love themes)
   - We need: Explicit contradiction flags by Week 5
   - Sync point: After both teams finalize Week 2–3 findings

### Downstream Teams (Our Geometry → Their Models)

8. **[Librarian](./librarian.md)**
   - We produce: PCA dimensions + cluster definitions + vector indices + contradiction graph
   - Librarian uses: To route findings and serve as meta-layer for synthesis
   - Sync point: Daily (we push findings to Librarian, she vectorizes + indexes)

9. **[Data Engineer](../../.claude/agents/data-engineer.md)**
   - We produce: Validated latent space geometry + routing indices
   - Data Engineer uses: To design ETL pipeline (which subspaces feed which token streams)
   - Sync point: Week 8 (we hand off validated geometry; they start ETL design)

10. **[Model Architect](../../.claude/agents/model-architect.md)**
    - We produce: Latent space documentation + principal dimensions + crossroads map
    - Model Architect uses: To design diffusion model layers (which latent subspaces to attend to at each step)
    - Sync point: Week 8–10 (architecture design overlaps with our analysis)

11. **[Training Lead](../../.claude/agents/training-lead.md)**
    - We produce: Loss-weighting guidance (which findings are high-confidence? which are conflicting?)
    - Training Lead uses: To weight training data + design LoRA targets
    - Sync point: Week 10 (training begins; we provide data provenance)

12. **[Inference Engineer](../../.claude/agents/inference-engineer.md)**
    - We produce: Vector routing indices + retrieval algorithms + crossroads detection
    - Inference Engineer uses: To implement `/predict` endpoint with real-time constraint satisfaction
    - Sync point: Week 12 (inference design phase)

13. **[QA Lead](../../.claude/agents/qa-lead.md)**
    - We produce: Validation metrics + cluster coherence reports + anomaly flags
    - QA Lead uses: To design end-to-end tests (does model respect cluster boundaries? does it detect crossroads?)
    - Sync point: Week 9 (QA begins validation design)

---

## Week-by-Week Execution Plan

### Week 2: Foundation
- [ ] Ingest all findings from 7 research teams (target: 300+ findings)
- [ ] Standardize embedding format (384-dim semantic, 96-dim phonetic, 64-dim structural)
- [ ] Perform initial PCA on semantic embeddings; plot variance curve
- [ ] Identify candidate principal dimensions (target: 8 explaining >70% variance)
- [ ] Sync with Librarian on finding delivery schedule

### Week 3: Clustering
- [ ] Run k-means on semantic embeddings (k=15, target: major themes)
- [ ] Compute silhouette scores; refine k if needed
- [ ] Identify theme cluster representatives + top-5 findings per cluster
- [ ] Cross-validate with Semantic Cartographers (manual theme review)
- [ ] Begin contradiction graph construction

### Week 4: Sub-Clustering & Archetypes
- [ ] Hierarchical clustering within major themes (target: 30 sub-clusters)
- [ ] Ingest archetype findings from Style Archeologists
- [ ] Overlay archetypes on semantic clusters; identify overlaps/conflicts
- [ ] Update contradiction graph (archetype conflicts)
- [ ] First draft of principal dimension interpretations

### Week 5: Crossroads Detection
- [ ] Ingest decision-point findings from Decision Cartographers
- [ ] Identify cross-dimensional combinations that create divergence
- [ ] Classify as "hard" (mutually exclusive) or "soft" (unlikely)
- [ ] Test crossroads predictions on historical model outputs (do they predict branching?)
- [ ] Update documentation with crossroads map

### Week 6: Contradiction Resolution
- [ ] Full contradiction graph analysis (500+ findings)
- [ ] Auto-detect contradiction types (axis misalignment? true conflict? scope mismatch?)
- [ ] Develop resolution taxonomy
- [ ] Work with Values Stewards to identify ethical contradiction sub-clusters
- [ ] Target: <5% unresolved contradictions

### Week 7: Interpolation & Manifold Analysis
- [ ] Implement linear + geodesic interpolation algorithms
- [ ] Test 10-step interpolation between theme pairs (love→loss, happiness→anger, etc.)
- [ ] Measure manifold "stay" (do geodesics remain on training data manifold?)
- [ ] Visualize 2-D projections (UMAP/t-SNE) for presentations
- [ ] Target: ≥80% coherent intermediate lyrics

### Week 8: Multi-Stream Alignment & Retrieval
- [ ] Align phonetic subspace with semantic (do rhyming words cluster semantically?)
- [ ] Align structural subspace with semantic (do AABB patterns co-locate thematically?)
- [ ] Implement vector retrieval indices (FAISS, HNSW)
- [ ] Benchmark query latency + accuracy (target: <50ms warm, >95% accuracy)
- [ ] Document final PCA dimensions + cluster definitions
- [ ] **Hand off to Librarian + Data Engineer**

### Weeks 9–20: Continuous Refinement
- [ ] Monitor cluster stability as new findings arrive (weekly)
- [ ] Update geometry incrementally (PCA via online algorithm)
- [ ] Track anomalies; feed to research teams for investigation
- [ ] Support Model Architect / Training Lead as they consume geometry
- [ ] Validate inference outputs against predicted clusters/crossroads
- [ ] Publish weekly geometry reports

---

## Deliverables

### Artifacts (Stored in `/training/research/vector_db/`)

1. **PCA Model** (`pca_model.pkl`)
   - Fitted PCA object (384-dim → 384-dim; keep all but document top-8)
   - Variance ratios, explained variance cumsum, component loadings

2. **Cluster Definitions** (`clusters.json`)
   - Per-theme: cluster center [384], silhouette score, top-10 findings, sub-clusters

3. **Principal Dimensions** (`principal_dimensions.json`)
   - 8 dimensions: loadings, interpretable label, top-3 finding examples per dimension

4. **Crossroads Map** (`crossroads.json`)
   - ≥20 crossroads: coordinates in PCA space, classification (hard/soft), predicted output branches

5. **Contradiction Graph** (`contradictions.json`)
   - Node list (findings), edge list (contradictions), resolution status, explanation

6. **Vector Indices** (`indices/`)
   - FAISS index (semantic search)
   - HNSW index (phonetic search)
   - Team-origin index (filter by team)
   - Metadata files for all indices

7. **Interpolation Validation** (`interpolations.jsonl`)
   - Per-tested-pair: path (10 waypoints), intermediate lyrics, coherence ratings

8. **Alignment Matrix** (`stream_alignment.json`)
   - 4×4 matrix (phonetic, semantic, structural, lexicon); per-stream similarity measures

9. **Geometry Report** (`geometry_report.md`)
   - Executive summary + all metrics + visualizations + recommendations

---

## Roles Within Latent Geometers

| Role | Responsibility | Tools |
|---|---|---|
| **Lead Researcher** | Overall strategy, PCA analysis, dimension interpretation, reporting | Python, scikit-learn, pandas |
| **Cluster Analyst** | K-means, hierarchical clustering, silhouette scoring, cluster validation | Python, scipy, scikit-learn |
| **Decision Analyst** | Crossroads detection, constraint interaction analysis, branching prediction | Python, causal analysis, decision trees |
| **Performance Analyst** | Vector index benchmarking, query latency, retrieval accuracy, pruning strategy | Python, FAISS, HNSW, benchmarking tools |
| **Validation Analyst** | Contradiction detection, precision/recall metrics, cross-team agreement scoring | Python, statistical tests |
| **Alignment Analyst** | Stream cross-alignment, orthogonality verification, subspace matching | Python, linear algebra |
| **Geometry Analyst** | Manifold analysis, geodesic computation, interpolation validation | Python, scipy, geodesy libraries |
| **Anomaly Analyst** | Outlier detection, novelty scoring, anomaly classification | Python, unsupervised learning |
| **Stability Analyst** | Incremental PCA, cluster drift detection, online algorithm design | Python, online learning libraries |
| **Documentation Lead** | Vector metadata, traceability records, geometry report | Markdown, JSON |

---

## Risk Register

| Risk | Impact | Likelihood | Mitigation |
|---|---|---|---|
| **Findings contradictory (>15% of graph unresolved)** | Corrupts inference routing; model struggles | Medium | Weekly Librarian sync; early contradiction detection |
| **Clusters too granular (>50 themes) or too coarse (<10)** | k-m choice wrong; silhouette fails | Medium | Elbow method + dendrogram review; human validation |
| **PCA variance curve plateaus at 70% (not 85%)** | Can't reduce to 8 dims; bloats index | Low | Fall back to UMAP/t-SNE for retrieval; use hybrid approach |
| **Crossroads detection has <60% precision** | Model doesn't respect branching; hallucination risk | Medium | Validate crossroads on historical model outputs; iterate |
| **Vector query latency >100ms warm (not <50ms)** | Inference too slow; impacts `/predict` latency budget | Low | Prune indices; use approximate search (HNSW); quantize vectors |
| **Contradiction detection <70% precision** | Misses conflicts; trains model on contradictory data | Medium | Conservative threshold; manual review of auto-detected contradictions |
| **Stream alignment <0.70 (not 0.80)** | Streams don't cooperate; routing fails | Medium | Investigate misalignment root cause; re-embed one stream |
| **New findings break clusters weekly (drift >10%)** | Geometry unstable; can't rely on indices | Low | Incremental update algorithm; adaptive thresholds |

---

## Communication Plan

- **Daily:** Slack #latent-geometers-lab with findings ingested, metrics tracked
- **Weekly Friday:** Sync with Librarian + upstream teams (findings delivery check)
- **Bi-weekly:** Cross-team validation review (Semantic Cartographers, Pattern Linguists, etc. verify clusters)
- **Week 8 handoff:** Formal documentation review + sign-off from Data Engineer + Model Architect
- **Ongoing:** Anomaly reports to research teams; weekly geometry health dashboard

---

## Success Criteria Summary

✅ **8 principal dimensions** explaining ≥85% variance by Week 3  
✅ **15+ major themes + 30 sub-clusters** with silhouette ≥0.70 by Week 6  
✅ **20+ crossroads** identified + classified by Week 7  
✅ **<50ms vector query latency** (warm cache) by Week 8  
✅ **<5% unresolved contradictions** in graph by Week 8  
✅ **≥80% interpolation coherence** by Week 9  
✅ **Cross-stream alignment ≥0.80** by Week 8  
✅ **Handoff complete** to Librarian + Data Engineer by Week 8  

---

**Owner:** Lead Researcher  
**Status:** READY FOR EXECUTION  
**First meeting:** Week 2 kickoff with Librarian + upstream teams  
**Contact:** dominick.ziola@gmail.com
