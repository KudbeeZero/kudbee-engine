# Style Archeologists

## Team Mission

The **Style Archeologists** research team identifies, catalogs, and encodes the distinctive vocal, lyrical, and thematic signatures of music genres and eras. We map the unique "fingerprints" that make hip-hop sound like hip-hop, rock like rock, and a 1990s track instantly recognizable from a 2020s one.

Our output: **genre archetypes**, **era markers**, and **style vectors** that feed the Kudbee lyric diffusion model's persona system and theme routing, enabling the model to generate lyrics that sound authentically rooted in a specific genre-era combination.

**Team Owner:** Style Archeologists (Claude Code sub-agent group)  
**Deliverable Cadence:** Weekly findings → Librarian vectorization → personas.json + styles index  
**Success Horizon:** Week 1 (charter) → Weeks 2–8 (discovery) → Week 9+ (closed-loop refinement)

---

## Domain Vocabulary

| Term | Definition | Example |
|------|-----------|---------|
| **Genre Archetype** | A prototypical lyrical voice + thematic cluster unique to a genre | "West Coast hustler" (hip-hop), "heartland patriot" (country), "garage rebel" (rock) |
| **Era Fingerprint** | Temporal markers that identify a song's decade: vocabulary, production language, cultural reference density | "1990s: 'yo,' 'hella,' pager references"; "2020s: 'lit,' 'vibe,' TikTok framing" |
| **Vocal Signature** | The rhythmic, tonal, and phonetic patterns characteristic to a genre's delivery | Hip-hop: syncopated flow, internal rhymes; country: twang + storytelling pacing; pop: syllable-punchy hooks |
| **Thematic Anchors** | Recurring emotional/narrative cores within a genre | Hip-hop: hustle, identity, struggle; Pop: love, self-discovery, celebration; Rock: rebellion, authenticity, existential search |
| **Lexicon Fingerprint** | Genre-specific vocabulary that signals authenticity | Hip-hop: "bling," "flow," "bars"; Country: "truck," "honky-tonk," "heartache"; Pop: "kiss," "tonight," "feel" |
| **Rhyme Pattern Signature** | The preferred rhyme schemes, internal-rhyme density, and word-pairing conventions | Hip-hop: dense multisyllabic rhymes, AA patterns; Pop: simple end rhymes, AABB; Rock: varied, often imperfect rhymes |
| **Cadence & Meter Archetype** | The rhythmic "feel" — beat-syncing, line length, breath patterns | Hip-hop: tight grid-locked, 16-bar blocks; Country: 4-4 storytelling, extended phrases; Pop: 2-4 bar drops, hook repetition |
| **Emotional Valence Mapping** | The emotional tone a genre typically expresses in certain contexts | Hip-hop sadness: introspective, grounded (not theatrical); Country sadness: nostalgic, relational; Pop sadness: cathartic, anthemic |
| **Cultural Reference Layer** | The density and type of external references (celebrities, politics, social issues) | Hip-hop: high density, political urgency; Country: moderate, historical/rural; Pop: low-to-moderate, universal-aspirational |
| **Authenticity Signal** | Linguistic/stylistic cues that listeners use to judge if a lyric "sounds real" for that genre | Hip-hop: street syntax, metaphor specificity; Country: colloquial grammar, place names; Rock: tonal urgency, first-person confession |
| **Subgenre Variants** | Distinct substyles within a broader genre that have their own archetype | Hip-hop: East Coast (boom-bap, wordplay), West Coast (G-funk, slang), Trap (hi-hat density, minimal bar count) |
| **Cross-Genre Hybrids** | Intentional fusions that create a new archetype (country-rap, pop-punk, emo-trap) | Example: Sam Hunt (pop production + country lyrics + rap flow) |
| **Constraint Compliance** | Genre-specific rules for what's "allowed" (banned words, taboo themes, structural requirements) | Country: direct reference to place/family; Pop: hook must be repeatable; Hip-hop: internal rhyme density >40% for credibility |
| **Persona Coherence** | The degree to which a lyric's voice, theme, vocabulary, and delivery stay consistent with the chosen archetype | High: all four layers align; Low: vocabulary says hip-hop but cadence says pop |
| **Era Drift** | The measurable semantic/lexical shift within a genre across decades | Hip-hop 1990s→2020s: "bling" → "flex," "hype" → "vibe," technology: pagers → smartphones |
| **Authenticity Threshold** | The minimum confidence level for a lyric to "pass" as belonging to a genre without sounding pastiche or generic | Set per genre + era; hip-hop typically: >0.75; pop: >0.65; country: >0.70 |

---

## Research Questions

Our investigation roadmap spans **Weeks 2–8**, with the goal of producing actionable vectors by Week 9:

1. **What are the 5–8 primary hip-hop archetypes (East Coast, West Coast, trap, boom-bap, conscious, melodic), and what are their distinct vocal/lexical/rhyme signatures?**
   - Sub-question: How do these archetypes evolve across decades (1990s, 2000s, 2010s, 2020s)?
   - Success: Define each archetype with 10+ concrete lexical/phonetic markers + 5+ canonical songs per variant.

2. **What are the 4–6 primary pop archetypes (pop-princess, synth-pop, pop-punk, pop-rap, R&B-pop, dance-pop), and what makes each emotionally/sonically distinct?**
   - Sub-question: How do pop eras differ (1980s Synth, 1990s Teen Pop, 2000s Britney/USHER era, 2010s EDM-influenced, 2020s TikTok-native)?
   - Success: Identify signature hooks, production language, and emotional cadence for each era.

3. **What defines authentic rock subgenres (classic rock, alternative, grunge, emo, pop-rock, hard rock) through their lyrical lens, and how do they differ in vulnerability-expression vs. aggression-expression?**
   - Sub-question: How did rock's archetype shift after 2000 (emo introspection vs. classic rock stoicism)?
   - Success: Extract 8–12 authentic rock lyrics per subgenre, vector their emotional valence and vocal confidence levels.

4. **What are the 3–5 distinct country archetypes (honky-tonk storyteller, bro-country, country-pop crossover, Americana-folk, outlaw), and how do they use place/family/heartbreak differently?**
   - Sub-question: What's the vocabulary frontier between "country-authentic" and "pop-country-pastiche"?
   - Success: Identify unambiguous lexical markers (e.g., "truck" + "heartache" + colloquial grammar = honky-tonk authentic).

5. **How do era fingerprints (1990s, 2000s, 2010s, 2020s) manifest across genres, and what are the cross-genre temporal markers?**
   - Sub-question: Which words/phrases aged out and new ones entered? (e.g., "hella" peaked 2000s; "vibe" emerged 2015+)
   - Success: Create a temporal lexicon matrix (word → [1990, 2000, 2010, 2020] frequency bins).

6. **What is the "authenticity threshold" for each genre-era combo, and can we detect when a lyric has strayed into pastiche/generic territory?**
   - Sub-question: Is there a measurable coherence score that correlates with listener perception of "this sounds real"?
   - Success: Design a coherence metric; validate against hold-out human judgments.

7. **How do hybrid/emerging genres (country-rap, pop-punk, emo-trap, hyperpop) blend archetype signals, and what are the blending rules?**
   - Sub-question: When does a hybrid feel authentic vs. forced?
   - Success: Extract 3–5 success cases + 3–5 failure cases; identify the blending patterns.

8. **What role does cultural reference density play in genre authenticity, and how has it shifted over time?**
   - Sub-question: Does high hip-hop authenticity require current-event references? (vs. country, which leans historical/rural)
   - Success: Quantify reference density per genre-era; identify the sweet spot for model generation.

---

## Success Metrics

| Metric | Target | Measurement Method |
|--------|--------|-------------------|
| **Archetype Coverage** | 5–8 archetypes per major genre (hip-hop, pop, rock, country), each with 8–12 canonical examples | Count completed archetype definitions; 100% have examples.json links. Source: Genius, music databases, curator review. |
| **Lexical Accuracy (Precision)** | ≥80% of proposed genre-era lexicon markers validate against corpus of 100+ songs per genre-era | Run proposed lexicon terms against corpus; measure % of true-positives (term genuinely appears in genre-era subset). |
| **Era Fingerprint Temporal Coherence** | ≥0.75 average cosine similarity between "same era" tracks; ≤0.45 average similarity between "different era" tracks of same genre | Embed 20+ songs per genre-era as vectors; measure intra-era vs. inter-era distances. |
| **Authenticity Threshold Validation** | Model-generated lyrics score ≥0.70 coherence when tuned to a genre-era, vs. ≤0.45 for out-of-distribution generations | Generate 50 lyrics per genre-era; have 3+ human raters judge "sounds authentic" (binary); compute correlation with model coherence score. |
| **Subgenre Distinctiveness** | ≥0.60 average silhouette coefficient when clustering 30+ songs per subgenre in style vector space | Embed subgenre-canonical songs; run K-means with K=5-8 per major genre; measure cluster cohesion. |
| **Hybrid Blend Pattern Identification** | 3+ documented blending rules for each major hybrid (country-rap, pop-punk, emo-trap) with ≥2 success + ≥2 failure examples | Document rules as: "When [archetype A marker] + [archetype B marker] + [condition X] → authentic hybrid." Validate against hold-out examples. |
| **Librarian Integration Readiness** | 100% of findings vectorized + routed into personas.json + styles index; zero unrouted findings by end of Week 8 | Librarian confirms: all findings JSON-serializable, all vectors [384] dims semantic + [256] dims style. |
| **Cross-Team Coherence** | ≥0.80 agreement between Style Archeologists' "era fingerprints" and Semantic Cartographers' "theme clusters" for overlapping genre-theme pairs | Spot-check 10 genre-theme pairs; compute cosine similarity of style-vector vs. semantic-theme-vector representations. |
| **Recursive Loop Readiness** | Model failures attributed to "style mismatch" can be resolved by retraining on Style Archeologists' findings within 1 week | Track failure→research→finding→retraining→success cycle time for ≥3 style-related failure modes. |

---

## Dependencies

### Teams We Sync With

**1. Librarian** (Meta-layer, vector DB steward)
- **Why:** All findings must be vectorized, contradictions flagged, personas.json maintained by Librarian
- **Handoff:** Weekly JSON exports of archetypes, era fingerprints, lexicon markers → Librarian ingests, indices
- **Conflict Point:** If Librarian finds contradictions between our era markers and Semantic Cartographers' theme clusters, we mediate
- **Sync Cadence:** Daily async updates; weekly video sync if contradictions found

**2. Semantic Cartographers** (Theme + emotion extraction)
- **Why:** Our "thematic anchors" must align with their "theme clusters"; we're both mapping emotional/narrative space
- **Handoff:** Our archetype → their theme (does "West Coast hustler" align with their "pride + self-reliance" theme?)
- **Conflict Point:** Can surface as contradiction: "Does country authenticity require rural nostalgia themes, or is urban honky-tonk valid?"
- **Sync Cadence:** Bi-weekly; joint "theme-archetype" alignment session Week 5

**3. Phonetic Embeddors** (Rhyme + word embedding)
- **Why:** Our "rhyme pattern signatures" feed their INT8 phonetic stream; our "lexicon fingerprints" constrain their vocabulary vectors
- **Handoff:** Our genre-rhyme-patterns.json → their input for rhyme-family clustering
- **Conflict Point:** If a genre has nonstandard rhyming (emo-rap internal rhymes), we define it; they implement
- **Sync Cadence:** Weekly; monthly deep-dive on subgenre edge cases

**4. Pattern Linguists** (Structural patterns)
- **Why:** Their "pattern packs" (AABB, ABAB, etc.) must be genre-aware; rock prefers varied rhymes, pop prefers AABB
- **Handoff:** Our rhyme-pattern-signature.json → their genre-weighted pattern selector
- **Conflict Point:** How aggressive should genre constraints be? (Pop == strict AABB, or allow ABAB for flow?)
- **Sync Cadence:** Bi-weekly on pattern-genre mapping

**5. Model Architect + Training Lead** (Model design + LoRA)
- **Why:** Our archetypes are the semantic "anchors" the model fine-tunes toward; training data is selected by genre-era labels
- **Handoff:** By Week 9, produce personas.json that the Model Architect bakes into the diffusion model's attention heads
- **Conflict Point:** If model generates "hybrid authenticity failures," we debug: archetype definition too weak, or model not attending to it?
- **Sync Cadence:** Weekly check-ins during training (Weeks 10–16); daily during recursive loop (Weeks 16+)

**6. QA Lead** (Telemetry + failure feedback)
- **Why:** Model failures routed to us must be tagged "style mismatch" or "archetype confusion"; we intake failure signals and prioritize research
- **Handoff:** QA logs generation failures → we triage which are style-related → research queue
- **Conflict Point:** Is a failure "model attention error" (QA's problem) or "archetype definition gap" (ours)?
- **Sync Cadence:** Daily async; weekly triage call

### External Resources

- **Genius.com API** — Lyrics corpus + annotation crowdsourced genre tags
- **Spotify/MusicBrainz** — Era metadata, listening patterns, genre classification
- **Academic corpus** — Hip-Hop evolution studies (Chang, Forman); Country studies (Pecknold); Rock studies (Keightley)
- **Human Raters** — 3–5 musicians/producers for authenticity validation (held as jury)

---

## Charter Approval & Kick-Off

**Approved by:** [Librarian + Head of Research]  
**Ratified:** 2026-01-04  
**Kick-off:** Weeks 2–8 (investigation window)  
**First Check-in:** End of Week 2 (Q1 + Q2 progress)  
**Mid-cycle Review:** End of Week 5 (Q3–Q4 + hybrid patterns)  
**Deliverable Submission:** End of Week 8 (all findings vectorized)  
**Recursive Loop Entry:** Week 9 (model begins using archetypes for generation + failure feedback)

---

## Initial Research Roadmap (Weeks 2–8)

### Week 2: Scope & Corpus Collection
- [ ] Finalize hip-hop + pop + rock + country archetype taxonomy (5–8 per genre)
- [ ] Source 50+ songs per genre-era (1990s, 2000s, 2010s, 2020s)
- [ ] Set up Genius API pipeline for lyric ingestion
- [ ] Sync with Phonetic Embeddors + Pattern Linguists on data formats

### Week 3: Hip-Hop Deep Dive
- [ ] Extract 8–12 canonical songs per hip-hop archetype
- [ ] Document East Coast, West Coast, trap, boom-bap, conscious signatures
- [ ] Create hip-hop lexicon fingerprint (word → decade bins)
- [ ] Draft hip-hop era fingerprints (1990s, 2000s, 2010s, 2020s)

### Week 4: Pop + Rock Parallel Track
- [ ] Extract pop archetypes (pop-princess, synth-pop, pop-punk, pop-rap, R&B-pop, dance-pop)
- [ ] Extract rock archetypes (classic, alternative, grunge, emo, pop-rock)
- [ ] Emotional valence mapping for each (vulnerability vs. aggression axis)
- [ ] Sync with Semantic Cartographers on theme alignment

### Week 5: Country + Hybrid Patterns
- [ ] Extract country archetypes (honky-tonk, bro-country, country-pop, Americana, outlaw)
- [ ] Identify authenticity frontier (country vs. pop-country-pastiche)
- [ ] Document 3–5 hybrid patterns (country-rap, pop-punk, emo-trap)
- [ ] Validate hybrid blending rules against examples

### Week 6: Era Fingerprints & Cross-Genre Coherence
- [ ] Finalize temporal lexicon matrix (word → [1990, 2000, 2010, 2020] frequencies)
- [ ] Identify cross-genre temporal markers (universal aging out + emergence patterns)
- [ ] Check coherence: Style Archeologists' era fingerprints vs. Semantic Cartographers' theme clusters
- [ ] Flag contradictions for Librarian mediation

### Week 7: Authenticity Threshold & Coherence Scoring
- [ ] Design coherence metric (archetype alignment + lexical authenticity + era fit)
- [ ] Generate 50 lyrics per genre-era using model (with random styles)
- [ ] Have 3+ human raters judge authenticity (binary)
- [ ] Compute correlation: model coherence → human judgment

### Week 8: Vectorization, JSON Export, Librarian Handoff
- [ ] Vectorize all archetypes (semantic [384] + style [256])
- [ ] Vectorize era fingerprints (temporal [256])
- [ ] Vectorize lexicon fingerprints (term vectors + rhyme patterns)
- [ ] Export personas.json + styles_index.json
- [ ] Sync with Librarian: zero unrouted findings
- [ ] Prepare for recursive loop (Week 9+)

---

## Research Output Format

### personas.json
```json
{
  "archetypes": [
    {
      "id": "hiphop_west_coast_g_funk",
      "name": "West Coast G-Funk Hustler",
      "genre": "hip-hop",
      "era": ["2000s", "2010s"],
      "vocal_signature": "drawled flow, syncopated phrasing, 16-bar blocks",
      "thematic_anchors": ["success", "street-life", "pride"],
      "lexicon": ["bling", "hella", "hyphy", "nephew"],
      "rhyme_pattern": "AABB multisyllabic, high internal-rhyme density",
      "authenticity_threshold": 0.75,
      "canonical_examples": [
        "Snoop Dogg - Gin and Juice",
        "E-40 - Captain Save a Hoe",
        "The Game - Hate It or Love It"
      ],
      "vector_semantic": [/* 384-dim */],
      "vector_style": [/* 256-dim */],
      "confidence": 0.92
    }
  ],
  "era_fingerprints": [
    {
      "era": "1990s",
      "genres": ["hip-hop", "rock", "country"],
      "lexicon_markers": {
        "hip-hop": ["yo", "hella", "bling"],
        "rock": ["alternative", "grunge", "authentic"],
        "country": ["honky-tonk", "heartache", "truck"]
      },
      "cultural_references": "moderate-to-high; political urgency",
      "production_language": "analog, boom-bap, guitar-heavy",
      "vector": [/* 256-dim temporal */]
    }
  ],
  "lexicon_fingerprints": [
    {
      "term": "vibe",
      "decade_distribution": { "1990": 0.02, "2000": 0.05, "2010": 0.25, "2020": 0.68 },
      "genres": ["pop", "hip-hop", "r&b"],
      "authenticity_weight": 0.85,
      "vector": [/* 96-dim phonetic + 384-dim semantic */]
    }
  ]
}
```

### styles_index.json
```json
{
  "archetype_clusters": {
    "hip-hop": [
      "east_coast_boom_bap",
      "west_coast_g_funk",
      "trap_minimalist",
      "conscious_wordplay",
      "melodic_rnb_rap"
    ]
  },
  "cross_genre_hybrids": [
    {
      "name": "country-rap",
      "blend_rule": "country_archetype + hip-hop_vocal + southern_vocabulary",
      "success_examples": ["Sam Hunt - Hardline", "Blanco Brown - The Git Up"],
      "failure_examples": ["forced_pop_vocal + country_words_without_flow"]
    }
  ],
  "authenticity_scoring_rules": {
    "hip-hop": {
      "rhyme_density_min": 0.40,
      "lexicon_alignment": 0.70,
      "era_coherence": 0.65,
      "overall_threshold": 0.75
    }
  }
}
```

---

## Appendix: Initial Archetype Taxonomy (Hypothesis)

### Hip-Hop (5 primary archetypes)
1. **East Coast Boom-Bap Lyricist** — Dense wordplay, storytelling, AABB rhymes, Nas/Biggie legacy
2. **West Coast G-Funk Hustler** — Drawled flow, "hella," synth influence, Snoop/E-40 legacy
3. **Trap Minimalist** — Hi-hat density, minimal bar count, repetition, Future/Gunna legacy
4. **Conscious Revolutionary** — Political urgency, cultural reference density, Common/Talib legacy
5. **Melodic Emo-Rapper** — Hook-forward, emotional vulnerability, Juice WRLD/Trippie Redd legacy

### Pop (6 primary archetypes)
1. **Pop-Princess Anthemic** — Empowerment, hook-focused, AABB simple rhymes, Britney/Ariana legacy
2. **Synth-Pop Adventurer** — 1980s production language, electronic feel, Pet Shop Boys/Duran Duran legacy
3. **Pop-Punk Confessional** — Teenage angst, fast pacing, vulnerability, Avril/Blink-182 legacy
4. **R&B-Pop Sensual** — Smooth flow, relationship focus, USHER/Beyoncé legacy
5. **Dance-Pop Euphoric** — EDM collaboration, repetition, celebration, Dua Lipa/Calvin Harris legacy
6. **Pop-Rap Hybrid** — Vocal hook + rap verse, Cardi B/Post Malone legacy

### Rock (4 primary archetypes)
1. **Classic Rock Anthemic** — Existential themes, guitar heroism, Led Zeppelin/The Who legacy
2. **Alternative/Grunge Introspective** — Angst, authenticity-seeking, Nirvana/Pearl Jam legacy
3. **Emo Vulnerability** — Confessional, emotional intensity, My Chemical Romance legacy
4. **Pop-Rock Accessible** — Crossover appeal, simpler rhymes, The Killers/Maroon 5 legacy

### Country (4 primary archetypes)
1. **Honky-Tonk Storyteller** — Rural place focus, heartache, family, Waylon Jennings legacy
2. **Bro-Country Party** — Trucks, beer, celebration, Jason Aldean/Luke Bryan legacy
3. **Country-Pop Crossover** — Mainstream appeal, simpler themes, Taylor Swift legacy
4. **Americana-Folk Artisan** — Crafted storytelling, acoustic, social awareness, Sturgill Simpson legacy

---

**Next Steps:** 
- [ ] Librarian reviews this charter
- [ ] Head of Research approves scope
- [ ] Week 2 begins: corpus collection + Semantic Cartographers sync
