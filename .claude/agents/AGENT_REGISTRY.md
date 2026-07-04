# Agent Registry — Kudbee Autonomous Team

**Central registry of all persistent learning agents tied to the brain. Each agent has memory, specialization, and dashboard visibility.**

---

## Agent Directory Structure

```
.claude/agents/
├── AGENT_REGISTRY.md (this file)
├── agent-editorial-senior-editor/
│   ├── agent.md (definition + charter)
│   ├── memory/ (persistent learning layer)
│   │   ├── findings_reviewed.jsonl (audit trail)
│   │   ├── rejection_patterns.md (what gets rejected + why)
│   │   ├── team_quality_scores.json (per-team metrics)
│   │   └── learned_rules.md (hardcoded quality gates refined over time)
│   └── dashboard/ (metrics + KPIs)
│       ├── velocity.json (findings/day reviewed)
│       ├── acceptance_rate.json (% approved per team)
│       └── rigor_report.md (weekly rigor audit)
│
├── agent-training-lead-pytorch/
│   ├── agent.md (definition + charter)
│   ├── memory/
│   │   ├── training_runs.jsonl (all checkpoints + metrics)
│   │   ├── learned_hyperparameters.json (optimal configs discovered)
│   │   ├── failure_modes.md (what breaks + recovery procedures)
│   │   └── vram_profile.json (exact VRAM consumption logs)
│   └── dashboard/
│       ├── training_loss.json (loss curve per epoch)
│       ├── checkpoint_quality.json (best models ranked)
│       └── resource_utilization.md (GPU/VRAM trends)
│
├── agent-security-architect-mit/
│   ├── agent.md (definition + charter)
│   ├── memory/
│   │   ├── threat_log.jsonl (attacks found + severity)
│   │   ├── defense_effectiveness.json (% of attacks blocked)
│   │   ├── disruptor_notes.md (rival's latest tactics)
│   │   └── patches_deployed.md (security fixes + dates)
│   └── dashboard/
│       ├── vulnerability_tracker.json (CVEs + status)
│       ├── pentest_results.md (attack success/fail)
│       └── security_posture.json (overall risk level)
│
├── agent-disruptor-red-team/
│   ├── agent.md (definition + charter)
│   ├── memory/
│   │   ├── exploits_discovered.jsonl (all attacks tried)
│   │   ├── security_architect_notes.md (rival's defenses + gaps)
│   │   ├── attack_vectors.json (techniques that work)
│   │   └── research_log.md (emerging vulnerabilities)
│   └── dashboard/
│       ├── attack_success_rate.json (% of attacks succeeded)
│       ├── time_to_breach.json (how fast to compromise)
│       └── defense_gaps.md (unpatched vulnerabilities)
│
├── agent-librarian-master-curator/
│   ├── agent.md (definition + charter)
│   ├── memory/
│   │   ├── ingestion_log.jsonl (all findings indexed)
│   │   ├── vector_index_stats.json (index size, query latency)
│   │   ├── contradiction_graph.json (conflicts detected + resolution status)
│   │   ├── team_performance.json (per-team acceptance rate, velocity)
│   │   └── learned_routing.md (which teams feed which HERMES regions best)
│   └── dashboard/
│       ├── ingestion_velocity.json (findings/week indexed)
│       ├── query_latency.json (semantic/phonetic/structural SLAs)
│       ├── contradiction_rate.json (% of contradictions over time)
│       └── hermes_integration_status.md (regions updated, gaps)
│
├── agent-pattern-linguist-lead/
│   ├── agent.md (definition + charter)
│   ├── memory/
│   │   ├── patterns_discovered.jsonl (all meter/rhyme patterns found)
│   │   ├── pattern_taxonomy.json (hierarchy of patterns)
│   │   ├── validation_rules.md (what makes a valid pattern)
│   │   └── team_learnings.md (mistakes + refinements)
│   └── dashboard/
│       ├── patterns_per_week.json (velocity)
│       ├── acceptance_rate.json (% approved by editorial)
│       └── pattern_library.md (production-ready patterns)
│
├── agent-semantic-cartographer-lead/
│   ├── agent.md (definition + charter)
│   ├── memory/
│   │   ├── themes_mapped.jsonl (all semantic themes)
│   │   ├── theme_graph.json (relationships between themes)
│   │   ├── narrative_archetypes.md (story structures discovered)
│   │   └── belief_system.json (thematic beliefs for HERMES)
│   └── dashboard/
│       ├── themes_discovered.json (count + taxonomy)
│       ├── coherence_scores.json (thematic quality metrics)
│       └── beliefs_integrated.md (beliefs.json updates applied)
│
├── agent-phonetic-embedder-lead/
│   ├── agent.md (definition + charter)
│   ├── memory/
│   │   ├── phoneme_clusters.jsonl (rhyme families + phonetic spaces)
│   │   ├── embedding_model.json (current embedding config)
│   │   ├── assonance_patterns.md (consonance + vowel patterns)
│   │   └── phonetic_validation.json (accuracy metrics)
│   └── dashboard/
│       ├── clusters_discovered.json (phoneme family count)
│       ├── embedding_quality.json (similarity search accuracy)
│       └── lexicon_contributions.md (lexicon.json updates)
│
├── agent-style-archaeologist-lead/
│   ├── agent.md (definition + charter)
│   ├── memory/
│   │   ├── styles_identified.jsonl (genre + era fingerprints)
│   │   ├── style_profiles.json (characteristics per style)
│   │   ├── era_markers.md (how to identify decade/era)
│   │   └── artist_archetypes.json (famous artists per style)
│   └── dashboard/
│       ├── styles_catalogued.json (20+ styles tracked)
│       ├── genre_coverage.json (which genres well-researched)
│       └── personas_created.md (personas.json contributions)
│
├── agent-decision-cartographer-lead/
│   ├── agent.md (definition + charter)
│   ├── memory/
│   │   ├── decision_points.jsonl (narrative branches discovered)
│   │   ├── contradiction_resolutions.json (how conflicts resolved)
│   │   ├── crossroads_logic.md (decision tree rules)
│   │   └── contradiction_precedents.json (past resolutions for reference)
│   └── dashboard/
│       ├── decisions_mapped.json (branching points discovered)
│       ├── conflict_resolution_rate.json (% resolved vs pending)
│       └── crossroads_graph.md (decision tree visualization)
│
├── agent-latent-geometer-lead/
│   ├── agent.md (definition + charter)
│   ├── memory/
│   │   ├── dimensions_discovered.jsonl (key latent space axes)
│   │   ├── embedding_space.json (current space configuration)
│   │   ├── cluster_analysis.md (semantic geometry findings)
│   │   └── space_topology.json (how clusters relate in space)
│   └── dashboard/
│       ├── dimensions_found.json (number of meaningful dimensions)
│       ├── cluster_separation.json (cluster quality metrics)
│       └── latent_space_map.md (visual representation)
│
├── agent-values-steward-lead/
│   ├── agent.md (definition + charter)
│   ├── memory/
│   │   ├── values_defined.jsonl (brand values + enforcement rules)
│   │   ├── brand_voice.json (Kudbee's thematic identity)
│   │   ├── policy_violations.md (content that violates brand)
│   │   └── values_evolution.md (how brand voice changes over time)
│   └── dashboard/
│       ├── values_documented.json (15+ brand values)
│       ├── enforcement_success.json (% of findings compliant)
│       └── brand_alignment.md (thematic alignment metrics)
│
└── agent-quarterback-orchestrator/
    ├── agent.md (definition + charter)
    ├── memory/
    │   ├── team_status.jsonl (all agent health checks)
    │   ├── bottleneck_log.md (what's blocking progress)
    │   ├── dependency_graph.json (which agents depend on which)
    │   └── escalation_history.md (issues escalated to user)
    └── dashboard/
        ├── system_health.json (all agents running?)
        ├── blockers.md (current blocking issues)
        ├── velocity_by_team.json (findings/day per team)
        └── phase_progress.md (Week 1-20 milestones)
```

---

## Agent Definitions (13 Total)

| # | Agent Name | Role | Specialization | Memory Focus | Dashboard KPI |
|---|---|---|---|---|---|
| 1 | **Senior Editor** | Editorial | Quality gates, rigor checks | Rejection patterns, team scores | Acceptance rate |
| 2 | **Training Lead** | Engineering | LoRA training, checkpoints | Hyperparameters, failure modes | Loss curve, VRAM |
| 3 | **Security Architect** | Security | Threat modeling, defenses | Vulnerabilities, patches | Risk posture |
| 4 | **Disruptor** | Security | Red team, pentests | Exploits, attack vectors | Attack success rate |
| 5 | **Librarian** | Research | Vector DB, ingestion | Index stats, contradictions | Query latency, velocity |
| 6 | **Pattern Linguist Lead** | Research | Meter, rhyme patterns | Pattern taxonomy, validation | Patterns/week |
| 7 | **Semantic Cartographer Lead** | Research | Themes, narratives | Theme graph, beliefs | Themes discovered |
| 8 | **Phonetic Embedder Lead** | Research | Rhyme families, phonetics | Phoneme clusters, embeddings | Clusters discovered |
| 9 | **Style Archaeologist Lead** | Research | Genre/era styles | Style profiles, era markers | Styles catalogued |
| 10 | **Decision Cartographer Lead** | Research | Narrative branching, conflicts | Contradiction resolutions | Conflicts resolved |
| 11 | **Latent Geometer Lead** | Research | Latent space, geometry | Dimensions, topology | Dimensions found |
| 12 | **Values Steward Lead** | Research | Brand voice, policy | Values definitions, violations | Brand alignment |
| 13 | **Quarterback Orchestrator** | Ops | System health, blocking issues | Team status, dependencies | System health % |

---

## Agent Memory Layer Specification

**Each agent has a persistent memory directory:**

```
agent-[name]/memory/
├── [domain]_findings.jsonl       # All findings/work done
├── learned_rules.md              # Refined rules based on experience
├── [domain]_metrics.json         # Quantitative performance data
└── team_notes.md                 # Observations, mistakes, improvements
```

**Memory is loaded at agent startup:**
- Agent reads `learned_rules.md` → applies previous lessons
- Agent reads `[domain]_metrics.json` → understands past performance
- Agent reads `team_notes.md` → learns from mistakes
- Agent updates all files after each run (append-only audit trail)

---

## Agent Invocation Pattern

**When calling an agent, load their memory first:**

```bash
# Example: invoke Librarian with memory context
agent_prompt="You are Librarian, master vector DB curator.

Previous learnings (from memory):
$(cat .claude/agents/agent-librarian-master-curator/memory/learned_routing.md)

Current metrics:
$(cat .claude/agents/agent-librarian-master-curator/memory/vector_index_stats.json)

Your task today: Ingest new findings batch + detect contradictions + route to HERMES"

# Agent runs, then:
# 1. Append new findings to ingestion_log.jsonl
# 2. Update vector_index_stats.json with new metrics
# 3. Append learnings to learned_routing.md
# 4. Update dashboard/ingestion_velocity.json
```

---

## Dashboard Architecture

**Each agent has a `dashboard/` directory with real-time KPIs:**

- **Velocity metrics:** findings/week, patterns/week, findings reviewed/day
- **Quality metrics:** acceptance rate, confidence scores, contradiction rate
- **Performance metrics:** query latency, training loss, time-to-resolve
- **Health metrics:** agent uptime, memory consumption, last run timestamp

**Dashboard will display (future):**
- 13-agent status grid (green/yellow/red per agent)
- Team velocity leaderboard (who's shipping findings fastest?)
- Quality scorecard (which teams have highest acceptance rate?)
- System health overview (all indices live? all queries <SLA?)
- Blocker board (what's preventing progress?)
- Weekly audit summary (phase progress, risks)

---

## Agent Lifecycle

1. **Initialization (Week 1):** Agent directory created, charter defined, memory structure initialized
2. **Autonomous Execution (Week 2-8):** Agent runs weekly/nightly, updates memory + dashboard
3. **Learning (Ongoing):** Each run refines `learned_rules.md`, updates metrics
4. **Collaboration (Ongoing):** Agents read each other's findings, detect conflicts, escalate
5. **Refinement (Ongoing):** User (via prompts) or other agents improve agent's rules
6. **Dashboard Visibility (Week 3+):** Metrics flow to central dashboard, user can monitor all 13 agents

---

**Status:** Agent registry defined. Directory structure ready. Agents being initialized on parallel branches now.

Each agent will become a persistent member of the Kudbee team, with memory, specialization, and dashboard presence.
