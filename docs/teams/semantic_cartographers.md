# Semantic Cartographers

**Team Mission:** Extract, map, and vectorize thematic coherence, emotional arcs, and narrative structure across lyrical works. Transform qualitative meaning into high-dimensional semantic embeddings that guide the diffusion model toward emotionally coherent, thematically consistent lyrics.

**Timeline:** Weeks 1-8 (Research Ramp Phase)  
**Vector Output:** `theme[384]`, theme clusters, emotional valence profiles  
**Feeds Into:** `beliefs.json`, `memory.json`, cross-domain synthesis  
**Team Lead:** (Agent: semantic-cartographers)

---

## Domain Vocabulary

| Term | Definition | Example |
|------|-----------|---------|
| **Theme** | Central emotional/narrative concept recurring across a song or collection | "loss," "rebellion," "urban isolation," "self-discovery" |
| **Emotional Arc** | The trajectory of feeling intensity, valence, and tone from line to line or verse to verse | Starting hopeful (verses), climaxing despair (chorus), resolving acceptance (bridge) |
| **Narrative Structure** | The implied story, sequencing of events, or character journey embedded in lyrics | Hero's journey arc, confessional monologue, epistolary address |
| **Semantic Coherence** | Consistency of meaning and thematic development across lyrical lines; absence of abrupt tonal shifts | Verse 1 establishes poverty; Verse 2 deepens consequences; Chorus crystallizes core emotion |
| **Emotional Valence** | Quantified measure of sentiment polarity (-1.0 = darkest, 0.0 = neutral, +1.0 = brightest) | "Drowning in tears" = -0.85; "Dancing with you" = +0.7 |
| **Persona Voice** | The implied speaker's perspective, age, experience, and emotional stance toward subject matter | Worn-out parent; young rebel; disillusioned elder; naïve lover |
| **Thematic Cluster** | A group of semantically related themes forming a multidimensional concept space | Cluster: {love, vulnerability, trust-loss, intimacy-fear} at center, related themes orbiting |
| **Semantic Drift** | Unintended shift in topic, tone, or meaning; breaks coherence and reader expectation | Verse suddenly shifts from romantic devotion to tax policy without thematic bridge |
| **Emotional Resonance** | The degree to which a theme/narrative aligns with human experience; "feels true" | "Wanting what you can't have" resonates across age, culture, genre |
| **Metaphor-to-Meaning Map** | Systematic pairing of concrete imagery to abstract emotional concept | Ocean waves = emotional turbulence; climbing mountain = personal growth; mirror = self-reflection |
| **Subtext** | Implied meaning beneath surface lyrics; what's *not* said directly | "I'm fine" in sad melody = character is not fine; singer uses denial |
| **Narrative Gap** | Unexplained jump in lyrical story; missing causal link between scenes | "I loved you / Now I'm gone" without context of rupture or decision |
| **Tone** | Overall feeling/attitude expressed (sarcastic, sincere, aggressive, vulnerable, etc.) | Sarcastic tone: lyrics say one thing, melody/delivery undercuts it |
| **Symbolic Anchor** | Recurring object, action, or phrase that carries thematic weight | Red dress = forbidden passion; "You left without saying goodbye" = abandonment motif |
| **Emotional Contrast** | Deliberate juxtaposition of opposing feelings for emphasis or irony | Upbeat tempo + heartbreak lyrics; soft vocals + angry words |
| **Theme Evolution** | How a central theme deepens, transforms, or is challenged across a song cycle | Love theme: hopeful (album start) → tested (mid-album) → transformed (album close) |
| **Coherence Score** | Numerical metric (0-100) assessing how well lines reinforce a single emotional arc | Score 85+ = strong coherence; <60 = jarring tonal shifts |
| **Semantic Space** | High-dimensional vector geometry where proximity = thematic/emotional similarity | "Love" and "vulnerability" cluster near each other; "love" far from "betrayal" |
| **Emotional Authenticity** | Whether expressed feeling aligns with universal human truth or feels contrived | Authentic: "I miss you in the morning" (specific, relatable); Contrived: "My love is like a blue butterfly" (cliché) |

---

## Research Questions

1. **What are the canonical emotional arcs in contemporary lyrical storytelling?**
   - How many distinct arc patterns (rising tension, cathartic release, cyclical return, etc.) exist across 500+ reference songs?
   - Which arcs correlate with listener retention and emotional impact (per public data)?
   - How do arc patterns vary by genre (hip-hop vs. country vs. pop vs. indie)?

2. **How do themes cluster in high-dimensional semantic space, and what structure do these clusters reveal?**
   - What natural groupings emerge when we embed 1000+ theme instances from 500 songs?
   - Are there "super-clusters" (e.g., love/desire/connection, pain/loss/grief, identity/rebellion/power)?
   - How many dimensions are necessary to capture 95% of thematic variation?

3. **What is the relationship between narrative structure (story arc) and emotional arc in hit lyrics?**
   - Do certain narrative patterns (hero's journey, confessional, dialogue, flashback) correlate with specific emotional arcs?
   - Can we predict a song's success (streaming, chart placement) from narrative + emotional arc signatures?
   - What's the difference between lyrics that "feel complete" vs. those that feel unresolved?

4. **How do metaphor and symbol systems encode emotional meaning, and can we extract them systematically?**
   - What metaphor families recur across themes? (e.g., "ocean" for emotional depth, "fire" for passion, "walls" for barriers)
   - Can we map concrete images → abstract emotions with enough precision to guide generation?
   - Are there metaphor systems specific to sub-genres, eras, or communities?

5. **What constitutes a "semantically coherent" lyric, and how do successful artists maintain coherence under constraint?**
   - What are the most common coherence violations in failed or low-scoring lyrics?
   - How do professional lyricists resolve tension between rhyme scheme, meter, and thematic consistency?
   - Can we identify a "coherence budget"—how much deviation is acceptable before listeners feel jarred?

---

## Success Metrics

| Metric | Target | Measurement |
|--------|--------|-------------|
| **Vectorized Theme Count** | 200+ unique themes extracted and embedded | Weekly audit of `semantic_cartographers.jsonl` line count; semantic space quality check (outlier detection) |
| **Theme Cluster Stability** | ≥85% inter-cluster distance consistency across resampling | Silhouette coefficient on theme clusters; repeat embedding on subset, measure Procrustes distance between cluster geometries |
| **Emotional Arc Patterns Identified** | ≥12 distinct, replicable arc patterns with >80% inter-rater agreement | Team categorizes 100 random songs into arc types; compare labels across team members; measure Cohen's kappa |
| **Semantic Coherence Scoring Accuracy** | Model predicts human-rated coherence with r² >0.75 | Train coherence regressor on 200 hand-annotated lyrics (1-100 scale); validate on 50 held-out lyrics; compare model score vs. human average |
| **Metaphor-to-Meaning Mappings** | ≥150 cross-genre metaphor systems documented with ≥2 examples each | Database of metaphor families stored in `metaphor_index.jsonl`; spot-check 20 random mappings for accuracy |
| **Thematic Coverage (Genre Diversity)** | Findings span ≥5 genres equally (hip-hop, pop, country, indie, alternative) with no genre <15% representation | Audit `semantic_cartographers.jsonl` by genre tag; report distribution weekly |
| **Vector Quality (Intrinsic)** | Semantic embeddings exhibit expected geometry: similar themes cluster, opposites separate, variance aligns with intuition | Compute cosine similarities on known theme pairs (e.g., "love" vs. "betrayal", "love" vs. "devotion"); confirm high/low similarity matches human expectation |
| **Fact Checker Approval Rate** | ≥95% of findings pass Fact Checker + Senior Editor rigor gates | Weekly gate audit; findings rejected <5% of the time; no repeat violations |
| **Narrative-Emotional Correlation** | Identify ≥10 validated narrative↔emotional arc pairs with >0.7 correlation | Build correlation matrix of narrative types vs. emotional arcs; measure co-occurrence; validate on holdout corpus |
| **Findings-to-Model Impact** | ≥80% of semantic_cartographers findings measurably improve model lyric coherence (per QA telemetry) | After each retraining, QA logs which research findings drove improvements; track per-team ROI |

---

## Research Workflow (Weeks 1-8)

### Week 1 (Setup)
- [ ] Download reference corpus: 500 diverse songs with genre, chart position, listener metrics
- [ ] Establish baseline semantic embedding model (SentenceTransformer `all-mpnet-base-v2` or OpenAI Ada)
- [ ] Create theme extraction template (Song → [themes], confidence, narrative arc, emotional trajectory)
- [ ] Establish inter-rater agreement protocol (team of 2-3 on first 50 songs)

### Week 2 (Thematic Extraction)
- [ ] Extract themes from 150 songs (manual annotation, team calibration)
- [ ] Embed themes into 384-dim semantic space (via SentenceTransformer)
- [ ] Perform initial clustering (K-means, k=8-15); visualize via UMAP
- [ ] Document thematic patterns observed; feed to Librarian

### Week 3 (Emotional Arcs)
- [ ] Annotate emotional trajectory (line-by-line valence) on 100 songs
- [ ] Identify distinct arc patterns (e.g., "rise-plateau-fall," "cyclical," "steady-rise," "inverted-U")
- [ ] Count pattern frequencies; correlate with genre, streaming metrics
- [ ] Validate arc patterns with Senior Editor

### Week 4 (Narrative Structure)
- [ ] Classify 150 songs by narrative type (hero's journey, confessional, dialogue, flashback, abstract-reflection)
- [ ] Build correlation matrix: narrative type ↔ emotional arc patterns
- [ ] Document successful narrative↔emotion pairings; flag mismatches
- [ ] Librarian vectorizes findings

### Week 5 (Metaphor Systems)
- [ ] Extract metaphors/symbols from 200 songs
- [ ] Group by conceptual domain (nature, architecture, war, journey, etc.)
- [ ] Map: concrete image → emotional function (e.g., ocean = emotional depth/turbulence)
- [ ] Validate mappings across genres; note exceptions

### Week 6 (Coherence Analysis)
- [ ] Hand-annotate 200 lyrics on coherence scale (1-100)
- [ ] Extract features: thematic consistency, emotional trajectory smoothness, narrative completeness, tonal alignment
- [ ] Build coherence-prediction model (logistic/linear regression on features)
- [ ] Identify common coherence violations; document "what breaks coherence"

### Week 7 (Cross-Domain Integration)
- [ ] Collaborate with Librarian to integrate findings with other teams (phonetic, pattern, style)
- [ ] Test cross-team queries (e.g., "love + storyteller + AABB → which narratives work?")
- [ ] Identify contradictions between teams' findings; escalate to Senior Editor
- [ ] Refine vector indices for semantic search

### Week 8 (Synthesis & Handoff)
- [ ] Prepare final findings export: 200+ themes, 12+ arc patterns, 150+ metaphor mappings, coherence model
- [ ] Audit all gates (Fact Checker ≥95% approval)
- [ ] Document for HERMES QA (beliefs.json, memory.json integration)
- [ ] Hand off to Training Lead + Model Architect; prepare for recursive loop feedback

---

## Output Artifacts

### Primary Outputs (Vectorized & Queryable)
- **`semantic_cartographers.jsonl`** — One JSON object per finding:
  ```json
  {
    "finding_id": "sc-001-theme-love-vulnerability",
    "type": "theme",
    "text": "Love lyrics frequently pair romantic devotion with fear of abandonment",
    "vector": [0.23, -0.15, ..., 0.41],  // 384-dim embedding
    "team": "semantic-cartographers",
    "confidence": 0.88,
    "evidence": ["Song A, verse 2", "Song B, chorus", "Song C, bridge"],
    "feeds_into": ["beliefs.json:love-cluster", "HERMES:belief-3"],
    "contradicted_by": []
  }
  ```

- **`theme_clusters.pkl`** — Serialized K-means clusters + metadata
- **`emotional_arcs.jsonl`** — Arc pattern database:
  ```json
  {
    "arc_id": "arc-012-rise-plateau-fall",
    "pattern": "rise-plateau-fall",
    "description": "Valence increases (verse 1-2), plateaus (chorus), then falls (bridge/outro)",
    "frequency": 127,
    "genres": {"pop": 0.45, "indie": 0.30, "hip-hop": 0.15, "country": 0.10},
    "avg_streaming": 2500000
  }
  ```

- **`metaphor_index.jsonl`** — Metaphor→Emotion mappings:
  ```json
  {
    "metaphor_id": "meta-042-ocean-depth",
    "concrete_image": "ocean, drowning, waves",
    "emotional_function": "emotional depth, overwhelm, loss of control",
    "frequency": 84,
    "examples": ["Song A: 'drowning in your eyes'", "Song B: 'waves of sorrow'"],
    "cultural_notes": "Universal metaphor across genres; stronger in indie/alternative"
  }
  ```

- **`coherence_model.pkl`** — Trained regression model + feature importances
- **`narrative_emotional_correlations.json`** — Correlation matrix + statistics

### Secondary Outputs (Documentation)
- **`SEMANTIC_CARTOGRAPHERS_CHARTER.md`** — Detailed methodology
- **`VECTOR_QUALITY_REPORT.md`** — Embedding diagnostics, outliers, refinements needed
- **`FINDINGS_AUDIT_LOG.md`** — Weekly fact-checking results, Senior Editor sign-offs

---

## Team Dependencies

| Dependency | Team | Handoff Point | Rationale |
|---|---|---|---|
| **Librarian** | Meta (owns vector database) | Weekly: raw findings → vectorization + indexing | Cartographers produce ~40-50 findings/week; Librarian embeds, deduplicates, surfaces contradictions |
| **Pattern Linguists** | Research (structure analysis) | Week 4: narrative patterns; Week 6: cross-validate rhythm↔emotion coherence | Narrative structure + pattern structure must align; phoneme rhythm affects emotional pacing |
| **Phonetic Embeddors** | Research (sound/rhyme) | Week 5: metaphor extraction; Week 7: metaphor↔phonetic pairing | Some metaphors are sound-based (alliteration "smooth sailing" carries meaning); align semantics + phonetics |
| **Style Archeologists** | Research (persona/archetype) | Week 3: emotional arcs by persona; Week 7: tone↔persona alignment | Persona influences emotional register; e.g., "jaded elder" persona demands different arc than "naive young love" |
| **Fact Checker** | Editorial | Weeks 2-8: Gate all findings (≥95% pass rate) | Semantic claims must be verifiable; metaphor mappings cross-checked against literature |
| **Senior Editor** | Editorial | Weeks 4, 6, 8: Rigor validation; mid-phase reviews | Ensures inter-rater reliability, prevents editorial bias, validates coherence model |
| **Model Architect** | Engineering | Week 8: Semantics → diffusion loss design | Cartographer embeddings must map to loss terms that guide the model toward coherence |
| **Training Lead** | Engineering | Week 10 (retraining): semantic findings → training data | Emotional arcs become training signals; coherence violations → negative examples |
| **QA Lead** | Engineering | Weeks 10+: Recursive loop feedback | Model failures (incoherent lyrics) route back to Cartographers for hypothesis refinement |

---

## Integration with HERMES Brain

### Beliefs.json Mapping
```
semantic_cartographers → beliefs.json:
  {
    "love-cluster": {
      "definition": "Romantic love + vulnerability + fear of loss",
      "vector": [theme embedding],
      "sub-beliefs": ["devotion", "fear-of-abandonment", "intimacy"],
      "contradictions": [],
      "confidence": 0.88
    }
  }
```

### Memory.json Mapping
```
semantic_cartographers → memory.json:
  {
    "emotional-arcs": {
      "rise-plateau-fall": {
        "pattern": 0.25,  // 25% of successful lyrics
        "description": "Tension rises, resolves at chorus, deepens in bridge",
        "genre_skew": {"pop": 1.2, "indie": 0.8}
      },
      ...
    },
    "coherence-model": { ... }
  }
```

### Lexicon Core.json Mapping
```
semantic_cartographers → lexicon/core.json:
  {
    "word_class": "metaphor_anchor",
    "word": "ocean",
    "emotional_valence": -0.6,  // Slightly negative (overwhelm, depth)
    "thematic_associations": ["loss", "depth", "journey", "emotion"],
    "metaphor_family": "water-as-emotion"
  }
```

---

## Quality Gates

**Before merging to vector_db:**

1. **Librarian Check** — Findings properly formatted, embeddings computed, no duplicates
2. **Fact Checker Spot-Check** — Random 10% sample verified against source lyrics; >95% accuracy
3. **Senior Editor Review** — Methodology sound, claims defensible, no researcher bias
4. **Vector Quality Audit** — Outlier detection; semantic space geometry sensible
5. **QA Correlation** — Findings correlate with downstream model performance (tracked weekly)

---

## Weekly Standup Checklist

- [ ] Findings extracted this week (count, themes covered)
- [ ] Inter-rater agreement score (≥80% target)
- [ ] Librarian vectorization complete (latency, outliers)
- [ ] Fact Checker pass rate (target ≥95%)
- [ ] Contradictions with other teams (count, resolution status)
- [ ] Blockers or escalations to Senior Editor
- [ ] Updated metrics (theme count, cluster stability, arc patterns)

---

**Owner:** Semantic Cartographers agent (`.claude/agents/semantic-cartographers.md`)  
**Librarian Sync:** Weekly (findings pipeline)  
**Editorial Sync:** Bi-weekly (rigor gates)  
**Model Integration:** Week 10+ (training signal, recursive loop)
