# Pattern Linguists

## Team Charter

**Team Owner:** Pattern Linguists Research Lead  
**Domain Focus:** Meter, rhyme schemes, syllable arithmetic, structural patterns  
**Outputs:** Pattern vectors [64-dim], example libraries, structural constraint definitions  
**Vector Feeds:** `patternPacks.json`, structural stream [INT2], HERMES `beliefs.json`  
**Week 1 Status:** INITIALIZED (definitions, research plan, success metrics established)

---

## Domain Vocabulary

| Term | Definition | Example |
|------|-----------|---------|
| **Meter** | Regular rhythmic pattern of stressed and unstressed syllables | Iambic (unstressed-stressed): "da-DUM da-DUM" |
| **Foot** | Basic metrical unit (2-3 syllables with stress pattern) | Iamb (da-DUM), Trochee (DUM-da), Anapest (da-da-DUM) |
| **Line Meter** | Metrical classification by foot count | Iambic tetrameter (4 iambs × 2 = 8 syllables) |
| **Rhyme Scheme** | Pattern showing which lines rhyme (A-B-C notation) | AABB (lines 1-2 rhyme, 3-4 rhyme), ABAB (alternating) |
| **Internal Rhyme** | Rhyming words within the same line | "The cat in a hat sat flat" (cat/hat, sat/flat) |
| **End Rhyme** | Rhyming words at line endings | Line 1: "night" → Line 2: "light" (A-A rhyme) |
| **Slant Rhyme / Near-Rhyme** | Words that almost rhyme (assonance, consonance) | "home" / "come", "soul" / "swell" |
| **Syllable Count** | Number of syllable units in a word or line | "Beautiful" = 3 syllables, "Beau-ti-ful" |
| **Stress Pattern** | Which syllables are emphasized within a line | "THOU art more LOVE-ly and more TEM-per-ATE" |
| **Prosody** | Overall rhythm and intonation of speech/verse | Iambic pentameter flows "da-DUM da-DUM da-DUM da-DUM da-DUM" |
| **Caesura** | Pause or break within a line of verse | "To be || or not to be" (middle pause) |
| **Enjambment** | Continuing a sentence/phrase across line breaks | "The winter wind / carries snow" (meaning flows across lines) |
| **Volta** | Turning point in a lyric where perspective/emotion shifts | Verse describes pain → Hook promises salvation |
| **Rhyme Family** | Set of words sharing identical rhyming endings | Rhyme family "-ing": sing, ring, thing, wing, zing |
| **Phonetic Distance** | Measure of how phonetically close two rhymes are | "cat" / "hat" = tight rhyme (distance ~0.1); "cat" / "art" = loose (distance ~0.8) |
| **Structural Constraint** | Rules defining valid meter/rhyme/syllable combinations | "4-line hook MUST be AABB with 8-syllable lines" |
| **Rhythm Signature** | Unique metrical fingerprint of a lyrical style | "Dom Shady storyteller style" = varied iambs + occasional spondees |
| **Embedded Rhyme** | Rhyming pattern spread across multiple lines (not just adjacent) | XAXA pattern: line 1 rhymes with 3, line 2 rhymes with 4 |
| **Alliteration Pattern** | Repetition of starting consonant sounds (secondary to rhyme) | "Pretty Polly picked a peck" (p/p/p/p) |
| **Assonance Pattern** | Repetition of vowel sounds within or across lines | "Late great fate" (all long-a sounds) |

---

## Research Questions

### Week 1-2: Foundation (Descriptive)
1. **What meter patterns dominate modern Hip-Hop and R&B lyrics?** 
   - Expected sub-questions: Iambic vs. trochaic distribution? Anapestic prevalence? Spondee placement?
   - Measurement: Analyze 500+ lyric songs; compute foot-type histogram; cluster by genre/era

2. **How do rhyme schemes vary across lyrical sections (verse vs. hook vs. bridge)?**
   - Expected: Do hooks force stricter rhyme schemes? Do verses allow more variation?
   - Measurement: Classify 2000+ song sections by rhyme scheme; compute entropy by section type

### Week 3-4: Pattern Discovery (Analytical)
3. **What are the canonical stress patterns in "singability"?** (i.e., which meters feel natural when sung?)
   - Expected: Certain stress patterns map to melody contours
   - Measurement: Pair lyrics with MIDI annotations; compute correlation(stress_pattern, melody_rise/fall)

4. **Do internal rhymes cluster phonetically or semantically?**
   - Expected: Internal rhymes within a line follow different rules than end rhymes
   - Measurement: Compare phonetic distance distributions (internal vs. end); compute semantic coherence

### Week 5-6: Constraint Mapping (Prescriptive)
5. **Which meter constraints predict "flows poorly" from listeners?** (qualitative + telemetry)
   - Expected: Excessive spondees, mixed feet, long unstressed sequences = bad flow
   - Measurement: Model listener ratings → which constraints correlate with low scores

### Week 7-8: Anomaly & Novel Patterns (Exploratory)
6. **Are there emergent rhyme schemes (beyond AABB/ABAB/ABCABC) that work well in modern lyrics?**
   - Expected: Some artists create patterns that don't fit classical taxonomy
   - Measurement: Cluster rhyme schemes via cosine similarity on feature vectors; identify novel clusters

---

## Success Metrics

| Metric | Target | Measurement | Owner | Timeline |
|--------|--------|-------------|-------|----------|
| **Findings Vectorized** | 150+ pattern findings | Count rows in `raw_findings/pattern_linguists.jsonl` with confidence > 0.7 | Research Lead | Weeks 1-8 |
| **Rhyme Scheme Taxonomy** | 95%+ songs classified | Classify 500 reference songs into rhyme schemes; spot-check 50 (95% agreement with manual) | Research Lead + Fact Checker | Weeks 2-3 |
| **Meter Pattern Library** | 20+ canonical patterns documented | Define each with examples, frequency histograms, stress vectors | Research Lead | Weeks 2-4 |
| **Syllable Accuracy** | <1% error on test set | Automatically count syllables on 1000 words; validate against CMU Pronouncing Dict | Research Lead | Week 2 |
| **Internal Rhyme Detection** | 90%+ precision & recall | Train binary classifier on labeled data; evaluate F1 on holdout | Research Lead | Weeks 4-5 |
| **Flow Correlation** | r² > 0.6 with listener ratings | Regress stress patterns on subjective flow scores; report Pearson correlation | Research Lead + QA Lead | Weeks 6-8 |
| **Novel Patterns Found** | 3-5 emergent rhyme schemes | Unsupervised clustering; manual validation of novel clusters | Research Lead + Senior Editor | Weeks 7-8 |
| **Librarian Integration** | 100% of findings vectorized | All `.jsonl` rows embedded & indexed in graph database; no gaps | Librarian | Weeks 2-8 (ongoing) |
| **Cross-Team Queries Live** | Phonetic Team can query patterns | Test: "Which songs have AABB rhyme + 8-syllable lines?" Returns correct subset | Research Lead + Librarian | Week 4 |
| **Research Audit Pass** | 0 unresolved contradictions | Senior Editor reviews contradiction log; all marked "resolved" or "flagged" | Senior Editor + Research Lead | Weekly |

---

## Dependencies

### Internal Dependencies (Kudbee Project Teams)

| Team | Dependency Type | Why | Communication Channel |
|------|-----------------|-----|----------------------|
| **Librarian** | Upstream (findings → vectors) | Pattern findings must be embedded & indexed for cross-team queries | Weekly sync + PR review on raw_findings |
| **Phonetic Embeddors** | Bidirectional (rhyme families) | Rhyme patterns from Pattern Linguists feed into phonetic vectors; need phoneme inventory from Phonetic team | Shared `lexicon/core.json` + async updates |
| **Semantic Cartographers** | Bidirectional (structural semantics) | Rhyme schemes may encode emotional themes; themes from Semantic team inform pattern interpretation | Queries on `theme_clusters.pkl` |
| **Style Archeologists** | Consumer (patterns → archetypes) | Style archetypes are built on meter/rhyme patterns | Query pattern library; Style team validates coverage |
| **Model Architect** | Consumer (constraints → diffusion) | Structural patterns define hard constraints for diffusion (meter, rhyme-scheme, syllable limits) | Review on HERMES `beliefs.json` |
| **Training Lead** | Downstream (vectors → training) | Training data conditioned on pattern vectors; retraining triggers if model fails pattern constraints | Failure telemetry from `/predict` |
| **Senior Editor** | Cross-functional (rigor review) | Reviews pattern findings for methodological soundness | Monthly audit; weekly contradiction log |
| **Fact Checker** | Cross-functional (spot-check) | Validates random samples of pattern findings (e.g., "is song X really AABB?") | Monthly spot-check runs |

### External Dependencies (Outside Kudbee)

| Resource | Why Needed | Source / Owner | Status |
|----------|-----------|-----------------|--------|
| **CMU Pronouncing Dictionary** | Canonical syllable counts + phonemes | `cmudict` Python library | Available (public) |
| **Music Metadata DB** | Song info (artist, year, genre, BPM) | Genius API / Spotify API / manual curated dataset | Requires API keys; fallback to local dataset |
| **Melody/MIDI Annotations** | Correlate stress patterns with musical contours | MuseScore open scores / academic datasets | Limited; may need manual annotation |
| **Listener Rating Data** | Train flow-quality predictor | Internal (collected during QA cycle) or crowdsourced | Will emerge from Phase 3 QA telemetry |
| **Genre Labeling Authority** | Ensure consistency across songs | Genre tags from Spotify / manual curation | Use Spotify tags; spot-check manually |

---

## Week 1 Deliverables Checklist

- [x] **Domain Vocabulary:** 20 key terms defined with examples
- [x] **Research Questions:** 6 questions spanning descriptive→analytical→exploratory scope
- [x] **Success Metrics:** 10 measurable targets with owners and timelines
- [x] **Dependencies:** Mapped to Librarian, Phonetic, Semantic, Style, Model teams + external resources
- [ ] **Raw Findings Format:** Finalize `.jsonl` schema (see below)
- [ ] **First Study Kickoff:** Meter pattern analysis on 500-song sample (Weeks 2-3)
- [ ] **Librarian Handoff:** Confirm raw_findings ingestion pipeline
- [ ] **Fact Checker Alignment:** Review first batch of findings (Week 2)

### Raw Findings Schema (`.jsonl` format)

Each line in `training/research/raw_findings/pattern_linguists.jsonl` is:

```json
{
  "finding_id": "pl-001-aabb-hip-hop",
  "title": "AABB rhyme scheme dominates Hip-Hop hooks",
  "description": "Analysis of 500 Hip-Hop songs shows 67% of hooks follow AABB pattern",
  "metric": {"aabb_hooks": 335, "total_hooks": 500, "percentage": 67.0},
  "confidence": 0.92,
  "evidence": [
    {"song": "Song Name 1", "artist": "Artist A", "section": "hook", "rhyme_scheme": "AABB"},
    {"song": "Song Name 2", "artist": "Artist B", "section": "verse", "rhyme_scheme": "ABAB"}
  ],
  "methodology": "Manual classification of rhyme scheme by line endings",
  "contradicts": [],
  "feeds_into": ["model_constraint:rhyme_scheme_aabb", "hermes:beliefs_json"],
  "team": "pattern_linguists",
  "week_discovered": 2,
  "tags": ["rhyme_scheme", "hook", "hip_hop", "structural_constraint"]
}
```

---

## Communication & Sync Schedule

- **Weekly Standup:** Tuesdays 10am (with Librarian, Phonetic, Semantic teams)
- **Bi-Weekly Deep Dive:** Thursdays 2pm (with Model Architect + Training Lead)
- **Monthly Audit:** Last Friday of month (with Senior Editor + Fact Checker)
- **Ad-Hoc:** Librarian routes urgent pattern requests from Training Lead (via Slack channel `#pattern-linguists-urgent`)

---

## Next Actions (Week 2)

1. **Acquire Reference Dataset:** 500 diverse songs with metadata (artist, genre, year, explicit sections labeled)
2. **Meter Analysis Framework:** Build Python scripts for (a) syllable counting, (b) stress pattern extraction, (c) foot classification
3. **Rhyme Scheme Classifier:** Implement rule-based + ML classifier for AABB/ABAB/ABCABC/etc.
4. **First Findings Batch:** Complete meter + rhyme analysis on 100-song pilot; submit to Librarian for vectorization
5. **Phonetic Team Kickoff:** Coordinate on rhyme-family definitions and phonetic distance metrics
6. **Senior Editor Alignment:** Share research methodology; get feedback on rigor

---

## Resources

- **Primary Research Tools:** Python (pandas, nltk, cmudict), Jupyter notebooks
- **Storage:** `training/research/raw_findings/pattern_linguists.jsonl` (append-only)
- **Vector DB:** Librarian maintains embeddings in `training/research/vector_db/`
- **Visualization:** Librarian dashboard + matplotlib/plotly for internal reports
- **Slack Channel:** `#pattern-linguists` (team + cross-team queries)

---

**Status:** 🟢 READY TO EXECUTE  
**Last Updated:** 2026-07-04  
**Next Review:** 2026-07-11 (Week 2 kickoff)
