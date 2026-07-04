# Phonetic Embeddors

*Research Team Charter — Kudbee Lyric Diffusion Model*

**Team Role:** Phonetic similarity spaces, assonance, consonance patterns → 96-dimensional phonetic embeddings + rhyme family graphs

**Vector Output:** `phonetic[96]`, `vocab[384]`, `rhyme-family: graph`

**Feeds Into:** Lexicon core, inference Tier 1 (phonetic-first attention), constrained diffusion

---

## DOMAIN VOCABULARY

| Term | Definition | Example/Context |
|---|---|---|
| **Phonetic Embedding** | Dense vector [96 dims] representing sound/pronunciation of a word or phoneme | "cat" → [0.12, -0.45, ..., 0.67] |
| **Phoneme** | Smallest unit of sound distinguishable in language; typically 24-44 per language | English: /k/, /æ/, /t/ in "cat" |
| **Rhyme Family** | Cluster of words sharing final phonetic sequence (rime: vowel + codas) | "cat/bat/mat/sat" → rhyme-family: "-at" |
| **Rime (Prosody)** | Final phonetic unit of a syllable; vowel nucleus + consonants after | "cat" = /æt/, "ability" = /ɪti/ |
| **Onset (Prosody)** | Initial consonant cluster(s) of a syllable | "cat" = /k/, "string" = /str/ |
| **Assonance** | Repetition of vowel sounds within or across words (NOT full rhyme) | "lake/make/fade" (all contain long 'a') |
| **Consonance** | Repetition of final consonant sounds in stressed syllables | "desk/risk/task" (all end in /sk/ or /k/) |
| **Alliteration** | Repetition of initial consonant sounds in nearby words | "Peter Piper picked..." |
| **Cosine Similarity** | Measure of angular distance between vectors (0=orthogonal, 1=identical) | Query: similarity(embed("cat"), embed("bat")) ≈ 0.92 |
| **Phonetic Distance** | Editdistance or similarity metric between phoneme sequences | distance(/kæt/, /bæt/) = 1 substitution |
| **Internal Rhyme** | Rhyming within a single line, not just at line ends | "The cat sat at the mat" (cat/sat/at within line) |
| **Slant Rhyme (Near Rhyme)** | Words with similar but not identical sounds; acceptable in modern lyrics | "home/come" or "love/move" |
| **Multisyllabic Rhyme** | Rhyme spanning 2+ syllables | "butter/gutter" or "comedy/remedy" |
| **Sonority** | Relative loudness/resonance of phonemes; influences rhythm and flow | Vowels > fricatives > stops (loudness hierarchy) |
| **Stress Pattern** | Position of emphatic syllable(s) in multi-syllable words | "CATastrophe" vs "caTAStrophe" (primary stress differs) |
| **Phonetic Inventory** | Set of all phonemes in a language or corpus | English ≈ 24 consonants + 20 vowels |
| **Formant** | Concentration of acoustic energy at specific frequency; defines vowel quality | F1/F2/F3 values distinguish "i" from "a" from "u" |
| **Phonotactics** | Rules governing permissible phoneme sequences in a language | English allows "str-" onset but not "*tsr-" |
| **Prosody** | Rhythm, stress, and intonation patterns of speech | Iamb (da-DUM), trochee (DUM-da) |
| **Diminishing Rhyme** | Rhyme where one word is morphologically derived from another | "love/glove" or "call/fall" (both common in lyrics) |

---

## RESEARCH QUESTIONS

1. **How can we build a high-dimensional phonetic space (96 dims) that captures rhyme families, assonance, and consonance simultaneously without collapsing distinct phonetic patterns?**
   - Sub-questions:
     - What dimensionality per phoneme? (phoneme count in English ≈ 44; should 96 dims = ~2 dims/phoneme + interaction space?)
     - Should onset/rime be separate encoding axes? (separate = interpretability; joined = maybe captures phonotactics better)
     - How to weight vowel vs. consonant similarity? (Rhyming typically needs same rime; onset is flexible—should this asymmetry be baked into the embedding?)

2. **What is the optimal vocabulary size and composition for lyric generation, and how should phonetic embeddings guide vocabulary masking to prevent hallucination?**
   - Sub-questions:
     - Should vocabulary be top-K most-common words + song-specific domain? (e.g., "love/hate/night/day" vs. rare words)
     - How many rhyme families cover 95% of English lyrics? (estimate: ~200-500 families; can we enumerate + validate?)
     - Can we use phonetic embeddings to *predict* whether a word will rhyme with a constraint, before it's generated? (Pre-filter hallucinations?)

3. **How do internal rhymes, assonance, and consonance patterns differ across musical genres, eras, and lyricist styles, and can we encode these as latent phonetic dimensions?**
   - Sub-questions:
     - Do hip-hop/rap lyrics use more multisyllabic rhymes than country? (Hypothesis: yes; need to quantify.)
     - Do 1990s pop lyrics cluster differently from 2020s? (Phonetic drift / slang evolution?)
     - Can we identify a "phonetic signature" for artists (e.g., Drake vs. Taylor Swift vs. Bob Dylan)?

4. **What phonetic constraints are non-negotiable for lyric quality (e.g., no broken rhyme schemes, preferred assonance patterns), and how should these constraints be represented in the embedding space to enforce them during diffusion?**
   - Sub-questions:
     - When does a rhyme feel "cheap" or forced? (Low phonetic distance but high semantic disconnect? Rare phonemes?)
     - Are there phonetic patterns that feel euphonious vs. jarring? (E.g., avoid consonant clusters that are hard to sing?)
     - How to represent "prefer slant rhymes for melancholic mood, pure rhymes for upbeat"?

5. **How can we detect and resolve contradictions between phonetic findings (e.g., assonance rules from one lyricist vs. another) and integrate them into a single coherent embedding space?**
   - Sub-questions:
     - If Lyricist A prefers tight rhyme families and Lyricist B loves slant rhymes, how do we embed both preferences?
     - Can phonetic embeddings naturally represent a spectrum (e.g., "rhyme tightness: 0.0–1.0")?
     - How to weight findings: by frequency? confidence? team agreement?

---

## SUCCESS METRICS

| Metric | Target | Measurement |
|---|---|---|
| **Rhyme Family Coverage** | 95% of lyrics in corpus cluster into ≤500 distinct rhyme families | Run k-means clustering on phonetic embeddings of 10k+ lyric endings; compute coverage |
| **Phonetic Embedding Quality (Cosine Similarity)** | Words in same rhyme family: avg similarity ≥ 0.85; different families: avg ≤ 0.50 | Compute pairwise cosine similarity within/across families; measure separation |
| **Internal Rhyme Detection F1 Score** | ≥ 0.80 on hold-out validation set (100 lyrics) | Tag internal rhymes manually; run phonetic algorithm; compute precision/recall |
| **Genre-Specific Phonetic Fingerprint Distinctness** | Genres cluster in embedding space with silhouette score ≥ 0.60 | Embed all lyrics by genre; run t-SNE/UMAP; measure within-genre cohesion vs. between-genre separation |
| **Constraint Enforcement Rate** | Model never violates chosen rhyme scheme + assonance rules | Run full inference on 100 test prompts; manual audit: rhyme scheme correct? assonance coherent? Rate: #passing / #total |
| **Model Inference Speedup (Tier 1 Phonetic Attention)** | Phonetic index query + rhyme-family lookup ≤ 50ms on warm cache | Benchmark phonetic-first attention on inference server; measure latency from prompt to end-word rhyme decision |
| **Vocabulary Hallucination Rate Reduction** | Baseline hallucination (unknown/rare words) drops from 15% → ≤ 3% with phonetic masking | Generate 500 lyrics with/without phonetic vocabulary gating; count OOV/hallucination rate |
| **Cross-Team Contradictions Resolved** | Librarian reports 0 unresolved contradictions between Phonetic team and other teams (Semantic, Style) | Weekly audit: Do phonetic findings contradict semantic themes or style archetypes? If yes, flag + resolve |

---

## DEPENDENCIES

### Hard Dependencies (MUST sync before Week 3)

| Team | Reason | Interface |
|---|---|---|
| **[Librarian](librarian.md)** | Vector DB schema, embedding model selection, standardization | Daily: raw findings → JSONL ➜ Librarian vectorizes + stores |
| **[Semantic Cartographers](semantic_cartographers.md)** | Theme/emotion embeddings overlap with phonetic space; need to avoid collision | Weekly sync: ensure 96D phonetic ⊥ 384D semantic (orthogonal) |
| **[Pattern Linguists](pattern_linguists.md)** | Rhyme scheme analysis + meter constraints (stress patterns) interact with phonetics | Bi-weekly: share findings on rhyme schemes; integrate into constraint representation |

### Soft Dependencies (Nice to sync; non-blocking)

| Team | Reason | Interface |
|---|---|---|
| **[Style Archeologists](style_archeologists.md)** | Lyricist phonetic signatures (e.g., "Drake favors multisyllabic rhymes") → archetype encoding | Async: phonetic fingerprints inform archetype clusters |
| **[Values Stewards](values_stewards.md)** | Phonetic slurs/offensive word detection; constraint enforcement | Async: banned-word masking via phonetic embedding distance |

### Engineering Handoff (Weeks 8-12)

| Role | Reason | Interface |
|---|---|---|
| **[Data Engineer](../agents/data-engineer.md)** | Convert phonetic findings → phonetic stream in PPH-Q quantization (INT8) | Week 10: phonetic embeddings ➜ training tensor format |
| **[Inference Engineer](../agents/inference-engineer.md)** | Implement Tier 1 (phonetic-first attention) inference + rhyme-family gating | Week 10: phonetic index integration into `/predict` endpoint |

---

## WORK PACKAGES (Weeks 1-8 Plan)

### Week 1 (NOW): Foundations
- [ ] Define 96-dimensional phonetic embedding space (theoretical design)
- [ ] Compile English phoneme inventory + IPA mappings
- [ ] Identify 3-5 lyric corpora (10k+ songs); extract 50k+ unique words
- [ ] Baseline phonetic similarity algorithm (e.g., editdistance or Levenshtein on phoneme sequences)
- [ ] Deliverable: `findings/week1_phonetic_space_design.md` + sample embeddings

### Week 2-3: Rhyme Family Enumeration
- [ ] Cluster 50k words into rhyme families (manual validation on 500 samples)
- [ ] Detect slant rhymes, multisyllabic rhymes, internal rhymes in corpus
- [ ] Benchmark rhyme-family prediction accuracy
- [ ] Deliverable: `findings/rhyme_families.jsonl` (sorted by frequency)

### Week 4-5: Assonance & Consonance Patterns
- [ ] Analyze assonance patterns across genres + eras
- [ ] Quantify consonance (final consonant cluster similarities)
- [ ] Find correlations: does assonance → emotional tone? (e.g., long vowels = sadness?)
- [ ] Deliverable: `findings/assonance_consonance_patterns.md`

### Week 6-7: Genre & Lyricist Fingerprints
- [ ] Compute phonetic signatures (PCA on genre-specific phonetic embeddings)
- [ ] Identify archetype phonetic patterns (hip-hop vs. country vs. pop)
- [ ] Compare lyricists (e.g., top-10 Drake rhymes vs. top-10 Taylor Swift rhymes)
- [ ] Deliverable: `findings/genre_lyricist_fingerprints.md`

### Week 8: Integration & Constraint Definition
- [ ] Propose constraint encodings for Inference Engineer (rhyme scheme, assonance rules)
- [ ] Validate phonetic space orthogonality (vs. Semantic Cartographers)
- [ ] Begin handoff documentation for Data Engineer + Inference Engineer
- [ ] Deliverable: `findings/constraint_enforcement_spec.md` + Agent handoff notes

---

## VECTOR OUTPUT SPEC

**Phonetic Embedding (phonetic[96])**
```
Dimensions 0-23: Phoneme inventory encoding
  [0-23] → One position per English phoneme (/p/, /b/, /t/, ..., /ŋ/)
  Value: association strength (how much does this word rely on this phoneme?)

Dimensions 24-47: Onset features
  [24-27]: Initial consonant cluster type (stop, fricative, nasal, liquid)
  [28-31]: Sonority profile
  [32-47]: Specific onset patterns (common clusters: str-, sh-, ch-, etc.)

Dimensions 48-79: Rime (Vowel+Coda) features
  [48-63]: Vowel identity (monophthong vs. diphthong; F1/F2 proxy)
  [64-79]: Final consonant cluster (coda) properties

Dimensions 80-95: Derived features
  [80-83]: Phonetic distance to prototypical rhyme family members
  [84-87]: Stress pattern encoding (iamb, trochee, dactyl, etc.)
  [88-91]: Assonance signature (vowel harmony across word)
  [92-95]: Consonance signature (consonant cluster affinity)
```

**Rhyme Family Graph**
```json
{
  "family_id": "-at",
  "member_words": ["cat", "bat", "mat", "sat", "fat", "chat", ...],
  "size": 142,
  "frequency_rank": 3,
  "avg_phonetic_embedding": [0.12, -0.34, ..., 0.67],
  "common_onsets": ["/k/", "/b/", "/m/", "/s/", "/f/"],
  "slant_rhyme_neighbors": ["-at", "-it", "-et"]  // Similar rimes
}
```

**Vocabulary Stream (vocab[384])**
```
[0-95]: Phonetic embedding (as above)
[96-191]: Semantic embedding (from Semantic Cartographers; orthogonal)
[192-287]: Style features (archetype fingerprint)
[288-383]: Contextual features (genre, era, frequency in corpus)
```

---

## NOTES FOR LIBRARIAN

- **Vectorization Schedule:** Raw findings ➜ JSONL daily; Librarian embeds + indexes nightly
- **Quality Gate:** Fact Checker spot-checks 5-10 rhyme families per week (validate manually: are clustered words *really* rhymes?)
- **Contradiction Protocol:** If phonetic findings conflict (e.g., "slant rhymes should be 0.70 similarity" vs. "should be 0.85"), flag to Senior Editor + Semantic Cartographers
- **Storage:** `training/research/raw_findings/phonetic_embeddors.jsonl` (one finding per line; include confidence + sources)

---

## SUCCESS CONDITION (Week 1 → Green)

✅ Phonetic embedding space designed (96 dims, interpretable axes)
✅ 50k+ word phonetic embeddings computed (or methodology for fast computation)
✅ First 100 rhyme families identified + validated
✅ Initial correlation between phonetic features + genre/lyricist patterns observed
✅ Constraints representation proposed (for inference Tier 1)

**Team Ready:** All research questions scoped. Dependencies identified. Delivery pipeline clear.

---

**Team Lead (Acting):** Phonetic Embeddors Research Collective  
**Librarian Liaison:** [TBD]  
**Status:** CHARTER COMPLETE → EXECUTION WEEK 1
