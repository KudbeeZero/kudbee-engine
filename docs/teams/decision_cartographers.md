# Decision Cartographers — Week 1 Research Charter

**Team Function:** Map creative choice points in lyric generation. Resolve contradictions between competing aesthetic directions. Model how lyricists navigate branching narrative logic.

**Mission:** Define the decision-space geometry that enables our diffusion model to explore lyrical possibilities coherently, with measurable research on how humans and LLMs navigate creative branches.

**Team Owner:** Claude Code (sub-agent)  
**Integration Point:** Feeds `decision[192]` vectors → Librarian → Training tensors → LoRA model v1+  
**Reporting:** Weekly to Librarian; contradictions escalated to Senior Editor  

---

## DOMAIN VOCABULARY

| Term | Definition | Example |
|---|---|---|
| **Choice Point** | A generative moment where lyricist selects between 2+ mutually exclusive directions | "Verse 1: confessional vs. observational perspective; both fit rhyme/meter" |
| **Branching Narrative** | Non-linear story trajectory enabled by stacked choice points | Love song: (declaration vs. doubt) × (personal vs. universal) × (past vs. present tense) = 8 unique arcs |
| **Aesthetic Tension** | Pull between competing artistic values at a single choice point | Authenticity (raw emotion) vs. Craftsmanship (complex rhyme scheme); both matter, incompletely compatible |
| **Semantic Coherence** | Logical consistency across a lyric; previous choices constrain future choices | If verse 1 establishes "urban setting," verse 2 street slang becomes more probable than nature metaphors |
| **Constraint Propagation** | How resolving one choice point eliminates other options downstream | Choose "first-person narrator" → eliminates objective/omniscient viewpoint later |
| **Voice Consistency** | Persona/archetype alignment across all choice points | "Storyteller voice" privileges narrative detail; "Minimalist voice" privileges brevity; each makes different lines stronger |
| **Contradiction** | Two findings/rules that both claim truth but cannot coexist in same lyric | "Heartbreak songs must have sad rhyme words" vs. "Heartbreak songs succeed with juxtaposed happy rhymes" |
| **Resolution Strategy** | Method for deciding between contradictions: context-dependent, value-ranked, probabilistic | "Use sad rhymes in verses, happy rhymes in chorus" (context); "Authenticity > Cleverness" (ranked); "60% sad, 40% happy" (prob) |
| **Decision Graph** | Map of all choice points for a given lyric type/theme, with edges showing constraint propagation | Nodes: (POV, tense, setting, emotional_arc); Edges: "future_tense → eliminates_past_memories" |
| **Generative Path** | One complete traversal of decision graph from start to finish lyric | Path 1: [first-person, present, urban, vulnerability]; Path 2: [third-person, past, universal, triumph] |
| **Persona Archetype** | Recurring voice pattern (Storyteller, Minimalist, Provocateur, Sage, Lover); constrains decision probabilities | "Sage" persona shifts choices toward universal wisdom, introspection; "Provocateur" shifts toward shock, rule-breaking |
| **Lyric Type** | High-level category that constrains decision space (Verse, Chorus, Hook, Bridge, Outro) | Chorus must have higher repetition/catchiness; Bridge must have twist or perspective shift |
| **Theme** | Semantic category (love, loss, rebellion, identity, triumph, etc.); enables clustering of compatible decisions | "Loss" theme makes melancholic word choices more probable; enables faster lookup of past successful lyrics |
| **Rhyme Scheme Constraint** | Structural rule that eliminates certain word choices (AABB requires end-line word pairs) | AABB chorus → must find 2 rhyming pairs; eliminates ~70% of naive vocabulary |
| **Stylistic Variation** | Range of acceptable outputs for same input; decision graph has probabilistic weights, not deterministic paths | Same theme can produce folk ballad, hip-hop, rock anthem; weights differ but topology similar |
| **Anomaly** | Lyric that violates expected decision patterns; triggers research signal to Librarian | Successful heartbreak + joy juxtaposition when model predicts would fail (80% confidence) |
| **Contradiction Tree** | Hierarchical map showing how contradictions nest (meta-contradictions about how to resolve contradictions) | "Should we prioritize authenticity or catchiness?" vs. "How do we weight those two values?" vs. "Who decides?" |

---

## RESEARCH QUESTIONS

### Q1: What is the topology of creative choice spaces in lyric generation?

**Hypothesis:** Each lyric type (verse, chorus, hook, bridge) has a characteristic decision graph topology. Some choice points are early-binding (affect everything downstream), others are late-binding (local, isolated). The shape of this topology determines model complexity and retraining cost.

**Investigation:**
- Collect 200+ successful lyrics (songs across genres, eras, themes)
- Manual annotation: mark every choice point (POV, tense, setting, emotion, metaphor type, rhyme strategy)
- Build decision graphs for each; compare topologies
- Measure: % early-binding choices, graph depth, branching factor
- Identify which topologies appear across genres vs. genre-specific

**Deliverable:** `docs/findings/decision_cartographers_topology.jsonl` (graphs + metadata)

**Success Metric:** 5+ distinct topology patterns identified; 90%+ inter-rater agreement on choice points

**Timeline:** Weeks 1-3 (parallel with other teams)

---

### Q2: How do lyricists resolve aesthetic contradictions in real-time?

**Hypothesis:** When two competing values/constraints conflict (e.g., "authentic emotion" vs. "radio catchiness"), successful lyricists use predictable strategies. Some prioritize, some blend, some context-switch. Our model must learn these resolution patterns.

**Investigation:**
- Interview 10-15 professional lyricists + songwriters (Zoom, async survey)
- Prompt: "Walk us through 3 recent songs. At which choice points did you face contradictions? How did you decide?"
- Analyze: Which contradictions come up repeatedly? Which strategies succeed/fail?
- Cross-reference with lyric data: do high-performing songs use consistent strategies?
- Build decision trees: (contradiction type) → (resolution strategy) → (success rate)

**Deliverable:** `docs/findings/decision_cartographers_contradiction_resolution.jsonl` (strategies + success rates + context)

**Success Metric:** 8+ contradiction types mapped; 3+ resolution strategies per type; 70%+ model accuracy predicting which strategy lyricist chose

**Timeline:** Weeks 2-4 (async interviews, parallel analysis)

---

### Q3: How do persona archetypes change the decision-space probability landscape?

**Hypothesis:** Each persona (Storyteller, Minimalist, Provocateur, Sage, Lover) shifts which choices are probable. A "Minimalist" rarely chooses verbose metaphors; a "Storyteller" favors narrative detail. These shifts are learnable and predictable.

**Investigation:**
- Collect 100+ lyrics labeled with persona archetype (manual review + tag with >80% confidence)
- For each persona, extract decision-point distributions (% of songs choosing each option at each choice point)
- Compare distributions across personas; measure divergence (KL, Wasserstein)
- Build persona-conditional decision trees: P(choice | persona, theme, lyric_type)
- Validate: Feed random persona to trained model; does it generate consistent voice?

**Deliverable:** `docs/findings/decision_cartographers_persona_probabilities.jsonl` (distributions + KL divergence scores)

**Success Metric:** 70%+ variance explained by persona; <0.1 KL divergence within persona-pairs; model passes Turing test (humans can't distinguish real vs. model lyrics from same persona)

**Timeline:** Weeks 2-5 (annotation + statistical analysis)

---

### Q4: What contradictions exist in lyric databases, and how do humans typically resolve them?

**Hypothesis:** Public lyric databases (Genius, AZLyrics, etc.) contain songs where contradictory rules are both observed. E.g., "happy lyrics require major chords" contradicts successful songs pairing happy lyrics with minor chords. Mapping these contradictions is critical; many are resolvable via context.

**Investigation:**
- Query 3 public databases; extract 5000+ lyrics with metadata (artist, genre, theme, chart position, release date)
- Use Semantic Cartographers' theme/emotion tags + phonetic analysis to identify contradictions
- Tag each: type (hard contradiction vs. resolvable via context), resolution_evidence (how does the song work?), quality_score (did it succeed commercially?)
- Measure: contradiction density (% of pairs that contradict), context-resolving rate (how many become non-contradictory when you add context?)
- Build "contradiction resolution playbook": here's how successful songs navigated each type

**Deliverable:** `docs/findings/decision_cartographers_contradiction_database.jsonl` (contradictions + resolution methods + success evidence)

**Success Metric:** 100+ contradictions mapped; 80%+ are context-resolvable; playbook enables 85%+ of new lyrics to avoid contradictions

**Timeline:** Weeks 3-6 (parallel: data pull → analysis → playbook)

---

### Q5: How does branching narrative structure affect lyric quality and memorability?

**Hypothesis:** Lyrics with certain branching depths (number of meaningful choice points) and topologies are more memorable, commercially successful. Too linear = boring; too chaotic = incomprehensible. There's an optimal "sweet spot" that varies by genre.

**Investigation:**
- Measure branching depth for 300+ successful lyrics (from Q1 topology work)
- Cross-reference with: chart position, streaming numbers, critical reviews, cover/remix frequency
- Correlate: is there a statistically significant link between branching structure and success?
- Cluster by genre; are sweet spots genre-specific?
- Survey: show 100 listeners lyric excerpts with different branching depths; rate memorability, satisfaction
- Build: branching structure → predicted success model

**Deliverable:** `docs/findings/decision_cartographers_branching_structure_impact.jsonl` (correlations + genre analysis + survey results)

**Success Metric:** Significant correlation found (r > 0.6) between branching metric and commercial success; genre-specific sweet spots identified; survey model >75% accurate predicting listener preference

**Timeline:** Weeks 4-8 (parallel: Q1 data reuse, correlations, survey)

---

## SUCCESS METRICS

| Metric | Target | Measurement Method |
|---|---|---|
| **Domain Vocabulary Adoption** | 15+ terms used consistently across team findings | Weekly audit: count unique terms in new reports; check definition consistency |
| **Research Questions Coverage** | All 5 Q1-Q5 questions have draft findings by week 4 | Librarian tracks: findingIDs tagged with question_id; coverage % = (questions with findings) / 5 |
| **Contradiction Resolution Playbook** | 50+ contradiction types mapped with 3+ resolution strategies each | Librarian query: COUNT(findings WHERE team=decision AND type=contradiction); manual spot-check for playbook quality |
| **Persona Probability Accuracy** | Model trained on Decision findings generates persona-consistent voice 75%+ of time (Turing test) | Expert raters blind-evaluate 50 generated lyrics (persona hidden); rate consistency score |
| **Branching Structure Model** | Predicts commercial success (chart position, streams) with R² > 0.5 | Train model on Q5 data; test on held-out 50 lyrics; measure R² on streaming metrics |
| **Integration Readiness** | 80% of Decision findings are immediately useful for training data (confidence > 0.7) | Librarian: integration_readiness_score = (verified findings) / (total findings); target 80%+ |
| **Velocity** | Deliver 200+ findings by end of week 8 (25+ per week average) | Librarian counts new decision_cartographers findings weekly |
| **Cross-Team Collaboration** | Decision findings integrated into 3+ other teams' vectors (referenced in beliefs, patterns, personas) | Librarian tracks: citation_count for decision findings; target 3+ avg references per finding |
| **Contradiction Density Reduction** | After applying playbook, new model-generated lyrics have <5% contradiction violations (vs. 20% baseline) | QA pipeline: flag lyrics with contradictions; measure violation rate week 2 vs. week 8 |
| **Team Quality Score** | Maintain >0.85 aggregate quality score (confidence × verification × integration_readiness) | Librarian calculates weekly; published in AUDIT_REPORT.md |

---

## DEPENDENCIES

### Internal: Other Research Teams

1. **Librarian** (`.claude/agents/librarian.md`)
   - **Dependency:** Vectorization of findings, cross-team queries, integration into vector DB
   - **Interface:** Submit findings to `training/research/raw_findings/decision_cartographers.jsonl`; query semantic indices for related findings from other teams
   - **Sync Cadence:** Daily (findings ingestion); weekly (audit report + query performance)

2. **Semantic Cartographers** (team: theme/emotion extraction)
   - **Dependency:** Theme/emotion tags for lyric samples; helps us understand which choice points are theme-specific
   - **Interface:** Consume tagged lyrics; cross-reference decision points with semantic clusters
   - **Sync Cadence:** Weekly (exchange findings; resolve contradictions about theme definitions)

3. **Phonetic Embeddors** (team: rhyme/phonetic analysis)
   - **Dependency:** Rhyme-constraint data; which choice points are phonetically gated?
   - **Interface:** They provide rhyme-family vectors; we annotate which choice points are locked by rhyme
   - **Sync Cadence:** Bi-weekly (share decision graphs; they validate phonetic constraints)

4. **Pattern Linguists** (team: structure/meter)
   - **Dependency:** Structural constraints (meter, line length, rhyme scheme); these are choice-point gates
   - **Interface:** Their pattern vectors feed our constraint-propagation logic
   - **Sync Cadence:** Bi-weekly (cross-validate topology discoveries)

5. **Style Archeologists** (team: persona/archetype)
   - **Dependency:** Persona definitions + examples; critical for Q3 (persona probability landscape)
   - **Interface:** Deep collaboration; they define personas, we research how personas shift decision probabilities
   - **Sync Cadence:** Weekly (tight feedback loop; their personas may need refinement based on our findings)

6. **Values Stewards** (team: ethical constraints)
   - **Dependency:** Which contradictions are ethical vs. aesthetic? Some contradictions resolve via values
   - **Interface:** Collaborate on contradiction resolution playbook (Q4); they provide ethical frameworks
   - **Sync Cadence:** Bi-weekly (contradiction triage)

7. **Latent Geometers** (team: principal dimensions)
   - **Dependency:** After we map decision graphs, they compute PCA on our vectors; we need geometry insights
   - **Interface:** We provide decision vectors; they return principal dimensions; we validate against our topology
   - **Sync Cadence:** Bi-weekly (exploratory; they may reveal hidden structure in decision space)

### Internal: Editorial & Engineering

8. **Senior Research Editor** (editorial quality gate)
   - **Dependency:** Rigor validation of Q2-Q5 research (interview analysis, statistical methods, playbook quality)
   - **Interface:** Submit draft findings; receive feedback on methodology, missing edge cases
   - **Sync Cadence:** Weekly (findings review); escalate contradictions
   - **Gate:** Must pass editorial review before integration

9. **Model Architect** (consumes vectors for model design)
   - **Dependency:** Our decision vectors inform attention head design; need feedback on which representations are trainable
   - **Interface:** They test-train on our vectors; report convergence speed, loss landscape
   - **Sync Cadence:** Bi-weekly (feedback loop; we may refine representations based on trainability)

10. **Librarian + UXUI Agent** (vector visualization)
    - **Dependency:** Dashboard to explore decision graph topology + contradiction types
    - **Interface:** Our findings → visual graph; they help us spot patterns we missed
    - **Sync Cadence:** Weekly (new finding visualizations)

---

## RESEARCH STRATEGY

### Phase 1: Topology Discovery (Weeks 1-3)
- Manually annotate 200+ lyrics with choice points
- Build decision graphs; identify recurring topologies
- Validate with music theorists / lyric experts
- Output: `topology.jsonl`

### Phase 2: Contradiction Mapping (Weeks 2-4, parallel)
- Pull lyric databases; identify contradictions
- Interview lyricists on resolution strategies
- Build playbook framework
- Output: `contradiction_database.jsonl`, interview notes

### Phase 3: Persona Analysis (Weeks 2-5)
- Tag lyrics with personas (Storyteller, Minimalist, etc.)
- Extract decision-point distributions per persona
- Measure divergence; build conditional probability models
- Output: `persona_probabilities.jsonl`

### Phase 4: Validation & Iteration (Weeks 5-8)
- Q5: branching structure correlation analysis
- Cross-validate all findings with other teams
- Update playbook based on feedback
- Test model generations for consistency
- Output: final playbook, impact analysis

### Phase 5: Integration (Weeks 6-8, parallel)
- Vectorize all findings (Librarian)
- Build decision[192] embeddings
- QA: test if vectors improve model training
- Refine representations based on feedback

---

## COMMUNICATION PLAN

### Internal
- **Daily:** Librarian ingestion (submit findings JSONL)
- **Weekly:** 
  - Librarian audit report (our quality score)
  - Semantic Cartographers cross-check (theme consistency)
  - Style Archeologists persona refinement (Q3 feedback)
  - Senior Editor rigor review
- **Bi-weekly:** Full research sync with all teams (dependencies check)

### External (to model training)
- **Bi-weekly:** Model Architect feedback (trainability of vectors)
- **Weekly:** QA pipeline results (do our findings improve model?)

### Documentation
- **Weekly:** Update `docs/teams/decision_cartographers.md` with progress
- **As needed:** Escalate contradictions to Senior Editor (if unresolvable)
- **Week 8:** Hand off final findings to Librarian for permanent vector DB integration

---

## TEAM COMPOSITION

This agent will execute all 5 research questions. Sub-tasks:

1. **Topology Discovery Lead** — Q1 (manual annotation, graph construction, validation)
2. **Contradiction Researcher** — Q2, Q4 (interviews, database queries, playbook building)
3. **Persona Analyst** — Q3 (tagging, distribution analysis, probability modeling)
4. **Success Correlation Analyst** — Q5 (statistical analysis, genre clustering, survey design)
5. **Integration Lead** — Vectorization, Librarian coordination, quality assurance

All roles rotate; no single point of failure. Librarian handles final integration.

---

## VOCABULARY INDEX (for Notion export)

**Core Concepts:** Choice Point, Branching Narrative, Aesthetic Tension, Semantic Coherence, Constraint Propagation, Voice Consistency, Contradiction, Resolution Strategy

**Structural:** Decision Graph, Generative Path, Lyric Type, Theme, Rhyme Scheme Constraint, Stylistic Variation

**Research Constructs:** Contradiction Tree, Anomaly, Persona Archetype, Branching Depth, Topology, Early-Binding Choice

**Measurement:** Integration Readiness, Quality Score, Contradiction Density, Persona Probability, Branching Structure Model, Turing Test (Persona Consistency)

---

**Next Steps (Week 1):**
1. ✅ Finalize vocabulary + research questions (this doc)
2. ⏭️ Begin Q1 topology annotation (200 lyrics)
3. ⏭️ Launch Q2 lyricist interviews (recruitment)
4. ⏭️ Pull lyric databases (Q4 prep)
5. ⏭️ Coordinate with Semantic Cartographers + Style Archeologists on Q3 tagging

**Status:** 🟢 READY TO EXECUTE
