# Editorial Quality Gates & Rigor Framework

**Document Version:** 1.0  
**Last Updated:** 2026-07-04  
**Owner:** Kudbee Editorial Board  
**Audience:** Research Teams, Editorial Staff, HERMES Integration Lead

---

## Overview

This document defines the quality gates, validation rules, and editorial workflow that govern all findings entering the HERMES lyric diffusion system. Every finding must pass a 10-point rigor checklist before indexing, ensuring consistency, correctness, and credibility across the knowledge base.

---

## Part 1: Validation Rules

All findings undergo automated validation before reaching editorial review. Violations cause immediate rejection with feedback to the source team.

### 1.1 Rhyme Scheme Validation

**Rule:** If a finding specifies a target rhyme scheme, all lyric content must satisfy it.

- **Required fields:** `rhyme_scheme` (string), `lyrics` (string array)
- **Validation logic:**
  - Parse scheme notation (e.g., `AABB`, `ABAB`, `AAA`, `free`)
  - Extract end-words from each lyric line
  - Check phonetic similarity against scheme pattern
  - Allow 2-phoneme tolerance for near-rhymes and slant rhymes
- **Pass criteria:** ≥90% line pairs match scheme expectation
- **Failure handling:** Return finding to team with mismatch examples

**Example:**
```
Scheme: AABB
Line 1: "Catch the morning light" (A)
Line 2: "Hold it burning bright" (A)  ✓ Rhymes with line 1
Line 3: "Running through the rain" (B)
Line 4: "Never felt this pain" (B)   ✓ Rhymes with line 3
Result: PASS
```

### 1.2 Thematic Coherence

**Rule:** Finding content must align with its declared domain/category.

- **Required fields:** `domain` (string), `finding_content` (string), `category` (string)
- **Domains:** `emotional`, `technical`, `narrative`, `compositional`, `cultural`, `historical`, `metaphorical`
- **Validation logic:**
  - Extract key terms from finding content
  - Compare against domain keyword whitelist (maintained per domain)
  - Compute semantic similarity using embedding-based scoring
  - Flag findings with <0.65 similarity threshold
- **Pass criteria:** Semantic similarity ≥ 0.65
- **Failure handling:** Request clarification or recategorization

**Domain Whitelists:**

| Domain | Example Keywords | Examples |
|--------|------------------|----------|
| **emotional** | love, loss, joy, fear, anger, longing, pain, hope | "Expresses deep longing through metaphor of ocean waves" |
| **technical** | meter, rhyme, rhyme_scheme, cadence, syllable, rhythm, tempo | "Uses perfect iambic tetrameter throughout the verse" |
| **narrative** | story, character, plot, arc, journey, conflict, resolution | "Traces protagonist's transformation from despair to triumph" |
| **compositional** | production, arrangement, instrumentation, harmony, timbre, texture | "Layered synths create lush harmonic backdrop" |
| **cultural** | society, tradition, movement, social, cultural, historical context | "References 1960s protest movement culture" |
| **historical** | era, period, date, historical event, year, decade, century | "Reflects post-war disillusionment of 1945–1950" |
| **metaphorical** | metaphor, symbol, allegory, analogy, imagery, figurative | "Fire represents desire; ashes represent consequence" |

### 1.3 Banned Word Detection

**Rule:** Findings must not contain copyrighted material, offensive language, or policy-violating terms.

- **Maintained lists:**
  - `copyrighted_phrases.txt` — protected song/artist phrases
  - `offensive_terms.txt` — slurs, explicit profanity (context-dependent)
  - `policy_violations.txt` — hate speech, harassment, illegal content references
  - `competitor_ip.txt` — third-party proprietary terminology
- **Validation logic:**
  - Exact substring match against lists
  - Fuzzy match (Levenshtein distance <0.1) for intentional misspellings
  - N-gram matching for phrase-level violations
- **Pass criteria:** Zero matches in all lists
- **Failure handling:** Redact terms if possible; reject if core content is affected

**Example violation:**
```
Finding: "This lyric mirrors the exact chorus from [Artist]'s 'Famous Song'"
Status: REJECTED (copyrighted phrase detected)
Feedback: Remove artist/song name references or rewrite as analysis
```

### 1.4 Source Citation

**Rule:** Every finding must cite the research team and traceable research question.

- **Required fields:**
  - `source_team` (string) — which team produced this finding
  - `source_research_question` (string) — RQ that prompted this finding
  - `source_timestamp` (ISO 8601) — when finding was submitted
  - `source_method` (string) — how finding was discovered (e.g., "manual annotation", "model inference", "literature review")
- **Validation logic:**
  - Check that source team exists in team registry
  - Verify research question matches team's active roadmap
  - Confirm timestamp is recent (within 30 days for standard findings, within 7 days for corrections)
- **Pass criteria:** All fields present, verifiable
- **Failure handling:** Request corrected metadata

**Example:**
```json
{
  "source_team": "lyric-semantics",
  "source_research_question": "RQ-2026-0347: Emotional valence shifts in chorus refrains",
  "source_timestamp": "2026-07-03T14:22:33Z",
  "source_method": "manual annotation + semantic embeddings"
}
```

### 1.5 Confidence Threshold

**Rule:** Only findings with confidence ≥ 0.6 are eligible for indexing.

- **Confidence scale:** 0.0 (no confidence) to 1.0 (certain)
- **Scoring guidelines:**
  - **0.9–1.0:** Verified by multiple sources or automated check; no ambiguity
  - **0.8–0.89:** High confidence; single strong source or consistent model output
  - **0.7–0.79:** Moderate-high confidence; reasonable but not definitive
  - **0.6–0.69:** Moderate confidence; worth indexing but requires review
  - **0.5–0.59:** Low confidence; typically rejected (may accept with editorial override)
  - **<0.5:** Not suitable for indexing
- **Validation logic:**
  - Inspect confidence field (must be float between 0.0 and 1.0)
  - If confidence is 0.6–0.7, flag for full human review (not spot-check)
  - If confidence is >0.8, auto-approve unless editorial flags
- **Pass criteria:** confidence ≥ 0.6
- **Failure handling:** Reject if <0.6; escalate for override decision if 0.5–0.59 with justification

---

## Part 2: Rigor Checklist

Every finding must pass all 10 points before approval. Editorial staff and automated systems use this checklist.

### Finding Acceptance Checklist

```
Finding ID: ___________________
Source Team: __________________
Reviewed By: __________________ Date: __________

[ ] 1. Rhyme Scheme Verification (if applicable)
     ├─ Finding specifies scheme? ☐ Yes ☐ N/A
     ├─ Scheme validated against lyrics? ☐ Pass ☐ Fail
     └─ Notes: _________________________________

[ ] 2. Theme Matches Domain
     ├─ Domain declared: ____________________
     ├─ Semantic similarity score: __________
     ├─ Meets ≥0.65 threshold? ☐ Yes ☐ No
     └─ Notes: _________________________________

[ ] 3. No Banned Words Detected
     ├─ Copyrighted phrases? ☐ Clear ☐ Flagged
     ├─ Offensive terms? ☐ Clear ☐ Flagged
     ├─ Policy violations? ☐ Clear ☐ Flagged
     └─ Notes: _________________________________

[ ] 4. Source Team Cited & Traceable
     ├─ Team in registry? ☐ Yes ☐ No
     ├─ Research question in roadmap? ☐ Yes ☐ No
     ├─ Timestamp valid? ☐ Yes ☐ No
     ├─ Source method documented? ☐ Yes ☐ No
     └─ Notes: _________________________________

[ ] 5. Confidence Score Present & >0.6
     ├─ Confidence field populated? ☐ Yes ☐ No
     ├─ Value: __________ (must be 0.0–1.0)
     ├─ Meets ≥0.6 threshold? ☐ Yes ☐ No
     └─ Notes: _________________________________

[ ] 6. No Duplicate of Indexed Finding
     ├─ Semantic similarity check run? ☐ Yes ☐ No
     ├─ Highest match similarity: __________
     ├─ Below 0.95 threshold? ☐ Yes ☐ No
     └─ Matching finding ID (if any): _______________

[ ] 7. Grammatically Correct (or Intentionally Stylized)
     ├─ Grammar check passed? ☐ Yes ☐ Minor issues ☐ Fails
     ├─ If stylized, is intent clear? ☐ Yes ☐ Unclear
     └─ Notes: _________________________________

[ ] 8. Length Reasonable (Not Truncated/Corrupted)
     ├─ Expected length range: __________ words
     ├─ Actual length: __________ words
     ├─ Within range? ☐ Yes ☐ No
     ├─ Shows corruption signs? ☐ No ☐ Yes
     └─ Notes: _________________________________

[ ] 9. Metadata Complete
     ├─ Required fields present?
     │  ├─ id? ☐ Yes ☐ No
     │  ├─ source_team? ☐ Yes ☐ No
     │  ├─ source_research_question? ☐ Yes ☐ No
     │  ├─ source_timestamp? ☐ Yes ☐ No
     │  ├─ confidence? ☐ Yes ☐ No
     │  ├─ domain? ☐ Yes ☐ No
     │  ├─ content? ☐ Yes ☐ No
     │  └─ Other required fields? ☐ Yes ☐ No
     └─ All valid JSON? ☐ Yes ☐ No

[ ] 10. Cross-Checked Against Contradiction Graph
     ├─ Contradiction check run? ☐ Yes ☐ No
     ├─ Conflicts found? ☐ No ☐ Yes
     ├─ If conflicts, resolved? ☐ N/A ☐ Yes ☐ No
     ├─ Previous conflicts cited? ☐ N/A ☐ Yes ☐ No
     └─ Notes: _________________________________

DECISION:
☐ APPROVE — All points pass
☐ APPROVE WITH NOTES — Passes; minor observations logged
☐ CONDITIONAL APPROVE — Passes if team addresses noted items within 24h
☐ REJECT — Fails one or more critical points (see feedback)

Reviewer Signature: __________________ Date: __________
```

### Detailed Guidance per Checkpoint

**Checkpoint 1 — Rhyme Scheme Verification**
- If finding includes lyrics with a declared scheme, run automated phonetic matcher
- Allow slant rhymes and near-rhymes (assonance, consonance) if finding explicitly documents them
- If scheme is "free", mark as N/A and move to next checkpoint

**Checkpoint 2 — Theme Matches Domain**
- Use embedding-based similarity scoring (e.g., OpenAI embeddings, Sentence-BERT)
- Compare finding text against domain keyword embeddings
- Document the similarity score; reviewers may override if score is 0.60–0.70 with strong justification

**Checkpoint 3 — No Banned Words**
- Automated tool flags potential matches; reviewer confirms context
- If term appears in quotation or analysis, may be acceptable (document override reason)
- If term is core to finding and cannot be removed, reject

**Checkpoint 4 — Source Attribution**
- Cross-reference source team against roster in `/docs/teams/`
- Cross-reference research question against team's active RQ log
- Timestamp must be within 30 days for standard findings, 7 days for corrections/urgent items

**Checkpoint 5 — Confidence Threshold**
- If 0.6–0.7: **Mandatory full review** (see Editorial Workflow, section 3.2)
- If >0.8: Auto-approve unless reviewer flags specific concern
- Document reason for any confidence overrides

**Checkpoint 6 — No Duplicates**
- Run semantic similarity against indexed findings in vector DB
- Threshold: Similarity <0.95 is required (>0.95 indicates likely duplicate)
- If near-duplicate found, compare timestamps; newer finding may refine older one

**Checkpoint 7 — Grammar & Style**
- Run spell-check and grammar tool (e.g., LanguageTool)
- Allow intentional stylization (e.g., dialect, poetic forms) if documented
- Reject findings with unclear/confusing language

**Checkpoint 8 — Length Sanity**
- Typical finding: 20–500 words
- Track baseline per domain (emotional findings may run longer than technical ones)
- Flag findings <10 words (likely incomplete) or >2000 words (may need splitting)
- Check for truncation (incomplete sentences, cut-off mid-word)

**Checkpoint 9 — Metadata Completeness**
- JSON schema validation required
- All required fields must be non-empty strings, numbers, or dates as specified
- No null or undefined values

**Checkpoint 10 — Contradiction Graph**
- Check finding against known contradictions in `contradiction_graph.json`
- If contradiction found, reviewer documents which prior findings conflict
- If no resolution is documented, reject and request team to address
- If resolution is documented (e.g., newer data supersedes), approve with note

---

## Part 3: Editorial Workflow

Findings flow through Editorial via this multi-stage pipeline. Each stage has clear entry/exit criteria and owner.

### 3.1 Submission & Intake

**Input:** `validated_findings.jsonl` (findings awaiting editorial review)

**Stage Owner:** Editorial Intake Coordinator

**Process:**
1. Findings arrive from research teams in standardized JSONL format
2. Automated intake script validates JSON format and required field presence
3. Findings failing automated checks are logged separately (see Rejection, 3.5)
4. Passing findings are queued for spot-check or full review (determined by confidence)
5. Team is notified of intake status within 1 hour

**SLA:** 1 hour to triage and queue

---

### 3.2 Review Routing by Confidence

Findings are routed to different review pathways based on confidence:

| Confidence Range | Pathway | Review Coverage | Approver |
|------------------|---------|-----------------|----------|
| 0.5–0.59 | **Escalation Hold** | N/A | Editorial Lead + Team Lead | 
| 0.6–0.7 | **Full Review** | 100% reviewed by domain expert | Domain Expert | 
| 0.71–0.8 | **Spot-Check** | 10–20% sampled + 100% scanned | Editorial + QA | 
| 0.81–0.95 | **Auto-Approve** | Scanned for flags only (2 min) | QA Bot | 
| 0.96–1.0 | **Auto-Approve** | Minimal scan (flagging only) | QA Bot | 

**Escalation Hold (0.5–0.59):**
- Not indexed unless explicitly overridden
- Requires joint decision from Editorial Lead + source team lead
- Used for borderline findings that may be valuable with caveats
- Decision must be documented in finding metadata

**Full Review (0.6–0.7):**
- Assigned to domain expert matched to finding domain
- Expert applies full 10-point checklist
- Review time budget: 15–30 minutes per finding
- Outcome: Approve, Conditional Approve, or Reject

**Spot-Check (0.71–0.8):**
- Editorial samples 10–20% of findings daily per source team
- 100% automated scans for banned words, schema validation, duplicate detection
- Sampled findings receive manual review (10 min per finding)
- If sample failure rate >5%, escalate all findings from that team to Full Review

**Auto-Approve (0.81–1.0):**
- QA bot scans for structural issues, banned words, obvious contradictions
- Flags are logged but do not block approval
- Flagged findings are marked for manual spot-check within 48 hours
- Minimum review time: 2 minutes per finding

---

### 3.3 Approval

**Condition:** Finding passes 10-point checklist with no critical failures

**Approver:** Domain Expert (Full Review) or QA Bot (Auto-Approve)

**Actions:**
1. Mark finding as `status: approved` in metadata
2. Add `approval_timestamp` (ISO 8601) and `approval_reviewer` (name/ID)
3. Index finding into vector DB with embedding
4. Notify source team of approval
5. Log to metrics dashboard

**Approval Note:** Reviewer may attach optional `approval_notes` field for context (e.g., "Approved with understanding that this refines prior RQ-2026-0123")

---

### 3.4 Conditional Approval

**Condition:** Finding mostly passes but has minor issues requiring team action

**Approver:** Domain Expert

**Actions:**
1. Mark finding as `status: conditional_approval`
2. Attach `conditional_feedback` (required actions for team)
3. Set `conditional_deadline` (24 hours from approval)
4. Notify team with specific requests
5. Finding remains unindexed until conditions are met

**Example Conditional Approval:**
```json
{
  "finding_id": "FND-2026-7744",
  "status": "conditional_approval",
  "conditional_feedback": "Rhyme scheme verified, but 2 of 8 lines are slant rhymes. Please document intentionality or revise.",
  "conditional_deadline": "2026-07-05T14:22:00Z",
  "approval_reviewer": "Dr. Sarah Chen (Lyric Semantics)"
}
```

**Team Resubmission:**
- Teams resubmit revised finding within deadline
- Revised finding re-enters review at same level
- If revised finding still has issues, escalate to full review or reject

---

### 3.5 Rejection

**Condition:** Finding fails one or more critical checkpoints (1–10)

**Approver:** Domain Expert or Editorial Lead

**Actions:**
1. Mark finding as `status: rejected`
2. Assign `rejection_reason` (must cite checkpoint(s) that failed)
3. Attach `rejection_feedback` (specific, actionable guidance for team)
4. Set `rejection_deadline_for_resubmission` (24 hours for standard issues, 4 hours for high-priority findings blocking HERMES integration)
5. Notify team with full rejection report
6. Log rejection to metrics dashboard

**Rejection Reasons (Standardized Codes):**

| Code | Checkpoint | Example Feedback |
|------|-----------|------------------|
| `CP1_RHYME_MISMATCH` | 1 | "Scheme AABB declared but lines 3–4 do not rhyme. Please verify end-word pronunciation or adjust scheme." |
| `CP2_THEME_MISMATCH` | 2 | "Finding categorized as 'technical' but content is primarily emotional. Recategorize or revise." |
| `CP3_BANNED_WORD` | 3 | "Copyrighted phrase detected: '[phrase]'. Remove reference or reframe as analysis." |
| `CP4_SOURCE_MISSING` | 4 | "Source team or RQ not provided. Add `source_team`, `source_research_question`, and `source_timestamp`." |
| `CP5_LOW_CONFIDENCE` | 5 | "Confidence 0.48 is below 0.6 threshold. Revise methodology or request escalation override." |
| `CP6_DUPLICATE` | 6 | "95.2% semantic match with indexed finding FND-2026-7003. Document how this refines the original or merge with it." |
| `CP7_GRAMMAR` | 7 | "Multiple grammar errors: '[example]'. Revise for clarity or document intentional stylization." |
| `CP8_LENGTH` | 8 | "Finding is 8 words; too short to be indexable. Expand or clarify scope." |
| `CP9_METADATA_INCOMPLETE` | 9 | "Missing required fields: `domain`, `confidence`. Add all required metadata." |
| `CP10_CONTRADICTION` | 10 | "Contradicts indexed findings FND-2026-6891 and FND-2026-7002 without documented resolution. Address conflicts." |

**Team Resubmission:**
- Teams address rejection feedback and resubmit within deadline
- Resubmitted finding is re-queued with history noted
- Track resubmission count (>3 resubmissions triggers team lead escalation)

---

### 3.6 Escalation

**Trigger:** One or more of the following
- Resubmission count >3 for same team
- Team rejection rate >20% in a 7-day window
- Contradiction discovery involving >2 prior findings
- Findings deemed high-priority that are conditional or rejected
- Tie-breaker needed (Editorial split 50/50)

**Escalation Process:**
1. Editorial Lead notifies source team lead + Decision Cartographers
2. Synchronous meeting (target <2 hours) to discuss finding and path forward
3. Outcomes:
   - **Accept:** Override and approve immediately
   - **Revise:** Return with specific revision guidance + extended deadline (48h)
   - **Reject:** Finalize rejection; find may not be resubmitted
   - **Defer:** Park finding for later review (e.g., awaiting new research)
4. Document escalation decision and rationale in finding metadata

**Decision Cartographers:** Cross-functional team (Editorial Lead, Research Leads, HERMES Integration Owner) making tie-breaker and high-stakes calls.

---

## Part 4: SLA & Escalation Matrix

### 4.1 Service-Level Agreements

| Finding Type | Standard SLA | High-Priority SLA | Notes |
|--------------|-------------|-------------------|-------|
| Standard finding (0.71–1.0 confidence) | 24 hours | 4 hours | Blocks HERMES integration if >20 pending |
| Borderline finding (0.6–0.7 confidence) | 48 hours | 8 hours | Full review required |
| Correction/update | 12 hours | 2 hours | Overrides existing finding; fast-tracked |
| Escalation hold (0.5–0.59) | 72 hours | 24 hours | Requires Editorial + team lead decision |
| Resubmission (post-rejection) | 24 hours | 4 hours | Clock restarts after resubmission |

**SLA Calculation:** From intake timestamp to approval/rejection decision. Review time does not include team resubmission time.

**Breach Handling:**
- If SLA is breached, Editorial Lead investigates cause
- If due to capacity, escalate to bring in additional reviewers
- If due to team delay, notify team lead
- Document all SLA breaches in metrics

### 4.2 Escalation Matrix

```
Trigger                              | Escalation Level | Action
-------------------------------------+------------------+------------------------------
Single rejection (CP 1–10 fail)      | Level 0          | Return to team (auto)
2nd+ resubmission for same finding   | Level 1          | Editorial + team lead review
Team rejection rate >15% / 7-day     | Level 1          | Editorial lead → team lead
Team rejection rate >25% / 7-day     | Level 2          | Editorial lead + HERMES owner
SLA breach (standard)                | Level 1          | Escalate capacity
SLA breach (high-priority)           | Level 2          | Escalate + expedite decision
>3 resubmissions for finding         | Level 2          | Decision Cartographers override
Editorial 50/50 split (tie)          | Level 2          | Decision Cartographers tie-break
Contradiction involving >2 prior FND | Level 2          | Research lead + Editorial lead
Finding blocks HERMES integration    | Level 3          | Emergency meeting, same-day
```

**Escalation Levels:**

- **Level 0 (Auto):** No escalation; automated feedback to team
- **Level 1:** Editorial Lead + source team lead (target response 4 hours)
- **Level 2:** Editorial Lead + Research Lead + HERMES Integration Owner (target response 2 hours)
- **Level 3 (Emergency):** All Level 2 + Director of Research (target response <1 hour)

---

## Part 5: Metrics Dashboard

Editorial health is tracked via this dashboard, updated daily.

### 5.1 Core Metrics

| Metric | Definition | Target | Frequency |
|--------|-----------|--------|-----------|
| **Acceptance Rate** | % of findings approved (Approve + Conditional) / total submitted | >80% | Daily per team |
| **Avg Confidence** | Mean confidence score across approved findings | >0.75 | Daily per team |
| **Review Time** | Median time from intake to decision (hours) | ≤24h (std) / ≤4h (priority) | Daily |
| **Rejection Rate** | % rejected / total submitted | <20% | Daily per team |
| **Resubmission Rate** | % of rejected findings resubmitted within deadline | >70% | Weekly |
| **Spot-Check Failure** | % of sampled findings failing checklist | <5% | Daily |
| **Duplicate Detection** | % of findings caught as duplicates | 0–5% | Daily |
| **Escalation Rate** | # of findings escalated / total submitted | <5% | Weekly |

### 5.2 Rejection Breakdown

Track rejection reasons to identify systemic issues:

| Rejection Code | Count (7-day) | Trend | Recommended Action |
|----------------|---------------|-------|-------------------|
| CP1_RHYME_MISMATCH | — | ↗ | Provide rhyme validation training |
| CP2_THEME_MISMATCH | — | ↘ | Update domain definition docs |
| CP3_BANNED_WORD | — | — | Review banned word list; may be too strict |
| CP4_SOURCE_MISSING | — | — | Require metadata template in submission guide |
| CP5_LOW_CONFIDENCE | — | ↗ | Review confidence scoring rubric |
| CP6_DUPLICATE | — | ↗ | Improve pre-submission deduplication |
| CP7_GRAMMAR | — | ↗ | Require grammar check before submission |
| CP8_LENGTH | — | — | Clarify expected finding length ranges |
| CP9_METADATA_INCOMPLETE | — | ↘ | Automate metadata validation in intake |
| CP10_CONTRADICTION | — | ↗ | Update contradiction graph; brief teams |

**Trend Symbols:**
- ↗ = Increasing (more rejections)
- ↘ = Decreasing (fewer rejections)
- — = Stable (no significant change)

### 5.3 Per-Team Scorecard

Generated weekly; drives performance conversations and escalation:

```
Team Scorecard: [Team Name] — Week of [Date]

Findings Submitted:     [#]
Findings Approved:      [#]  ([%] acceptance rate)
Findings Rejected:      [#]  ([%] rejection rate)
Avg Confidence:         [0.00–1.00]
Avg Review Time:        [# hours]
Escalations:            [#]
SLA Breaches:           [#]

Top Rejection Reason:   [CP code] ([# instances])
Resubmission Status:    [# pending] / [# completed]

Status:  ☐ On Track  ☐ Watch List  ☐ Escalated
```

### 5.4 Dashboard Access & Ownership

| Role | Access | Frequency |
|------|--------|-----------|
| Editorial Staff | Full dashboard | Daily |
| Team Leads | Own team scorecard + aggregate stats | Weekly |
| HERMES Integration Owner | Approval trends, SLA status | Daily |
| Director of Research | Aggregate metrics + escalations | Weekly |

---

## Part 6: Implementation Guide

### 6.1 Setting Up Editorial Infrastructure

**Automated Systems Needed:**

1. **Intake Validator** (`intake_validator.py`)
   - Reads `validated_findings.jsonl`
   - Validates JSON schema
   - Checks for required fields
   - Logs schema violations separately

2. **Rhyme Scheme Checker** (`rhyme_validator.py`)
   - Input: finding with `rhyme_scheme` + `lyrics`
   - Output: pass/fail + mismatch details
   - Dependency: phonetic library (e.g., `epitran` or `g2p_en`)

3. **Theme Coherence Scorer** (`theme_scorer.py`)
   - Input: finding `domain` + `content`
   - Output: semantic similarity score (0.0–1.0)
   - Dependency: embedding model (e.g., Sentence-BERT)

4. **Banned Word Scanner** (`banned_word_scanner.py`)
   - Input: finding `content` + banned word lists
   - Output: flags + context
   - Lists: `copyrighted_phrases.txt`, `offensive_terms.txt`, `policy_violations.txt`

5. **Duplicate Detector** (`duplicate_detector.py`)
   - Input: finding embeddings + indexed findings
   - Output: similarity scores + match IDs
   - Dependency: vector DB (e.g., Pinecone, Weaviate)

6. **Contradiction Graph Checker** (`contradiction_checker.py`)
   - Input: finding + `contradiction_graph.json`
   - Output: conflict list + resolution status
   - Maintains directed graph of known contradictions

7. **Approval Tracker** (`approval_tracker.py`)
   - Input: checklist results + approver decision
   - Output: finding metadata update + index entry
   - Logs: approval_timestamp, approval_reviewer, approval_notes

### 6.2 Team Setup

**Editorial Board (minimum 3 FTE):**
- Editorial Lead (1) — oversees all workflows, tie-breakers, escalation
- Domain Experts (2+) — full review of borderline findings
- QA Coordinator (1) — spot-check sampling, metrics tracking

**Per Source Team:**
- Team Lead — escalation contact, resubmission approver
- Primary Submitter — handles intake + resubmissions
- Quality Reviewer — internal validation before submission

### 6.3 Checklist Usage

**For Automated Systems:**
- Checkpoints 1, 3, 5, 6, 9 are fully automatable
- Checkpoints 2, 7, 8 require human judgment (can be pre-scored for fast review)
- Checkpoints 4, 10 require validation against external sources

**For Manual Reviewers:**
- Print or download checklist template (see Part 2)
- Fill out all 10 checkpoints; document reasoning
- Mark APPROVE / CONDITIONAL / REJECT at bottom
- Attach reviewer signature (digital or physical scanned) and timestamp

### 6.4 Metrics Dashboard Implementation

**Tools:**
- Aggregate from `approval_tracker.py` logs
- Visualize via dashboarding tool (Metabase, Looker, Grafana, or Google Sheets)
- Schedule daily refresh at 08:00 UTC

**Required Logs:**
- Each finding submission → intake_timestamp, source_team, confidence
- Each review → review_timestamp, checkpoints passed/failed, decision, reviewer
- Each resubmission → resubmission_timestamp, delta from original

---

## Part 7: Appendix

### A. Glossary

| Term | Definition |
|------|-----------|
| **Finding** | A discrete, validated claim about lyric composition, meaning, or technique |
| **Domain** | Category of finding (emotional, technical, narrative, compositional, cultural, historical, metaphorical) |
| **Confidence** | Submitter's belief in finding accuracy/relevance (0.0–1.0 scale) |
| **Checklist** | 10-point gate all findings must pass before approval |
| **Spot-Check** | 10–20% sample review of high-confidence findings |
| **Contradiction Graph** | Directed graph of known logical conflicts between indexed findings |
| **Vector DB** | Database storing finding embeddings for similarity/duplicate detection |
| **SLA** | Service-level agreement; target time from intake to decision |
| **Escalation** | Route to higher decision-making authority when standard process cannot resolve |
| **Decision Cartographer** | Senior cross-functional reviewer making tie-break decisions |

### B. Template Files

**Finding Submission Template** (`submission_template.json`):
```json
{
  "id": "FND-YYYY-NNNN",
  "source_team": "team-name",
  "source_research_question": "RQ-YYYY-NNNN",
  "source_timestamp": "2026-07-04T14:22:33Z",
  "source_method": "manual annotation | model inference | literature review",
  "domain": "emotional | technical | narrative | compositional | cultural | historical | metaphorical",
  "category": "subcategory",
  "content": "Finding text (20–500 words)",
  "rhyme_scheme": "AABB | ABAB | AAA | free | [custom]",
  "lyrics": ["Line 1", "Line 2", "..."],
  "confidence": 0.75,
  "metadata": {
    "artist": "optional",
    "song_title": "optional",
    "album": "optional",
    "lyricist": "optional",
    "year": "optional"
  }
}
```

**Rejection Email Template:**
```
Subject: Findings Rejected — Action Required [FND-IDs listed]

Dear [Team Lead],

The following findings have been rejected and require resubmission by [deadline]:

[Table of FND-IDs, Rejection Codes, Feedback]

Guidance:
- [For each rejection code, brief explanation]
- Please resubmit via [submission URL]
- Contact [Editorial Lead email] with questions

SLA for resubmission: 24 hours (standard) / 4 hours (high-priority)

Best regards,
Editorial Board
```

### C. Related Documents

- `/docs/teams/` — Research team registry
- `/docs/CONTRADICTION_GRAPH.json` — Known conflicts between findings
- `/docs/BANNED_WORDS.txt` — Copyrighted, offensive, policy-violating terms
- `/docs/DOMAIN_KEYWORDS.json` — Thematic keywords per domain
- `/docs/METRICS_DASHBOARD.md` — Daily performance tracking

### D. Change Log

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-07-04 | Initial framework release |

---

## Contact & Support

**Questions about Editorial Gates?**
- Editorial Lead: [name, email]
- Process Questions: [name, email]
- Metrics/Dashboard: [name, email]

**Document Owner:** Kudbee Editorial Board  
**Last Updated:** 2026-07-04  
**Next Review:** 2026-08-04
