# Nightly Ingestion Process

**Pseudocode and pipeline design for automated research finding ingestion**

---

## Overview

Each night (automated, no human intervention), this process:
1. Watches `training/research/raw_findings/` for new findings from 8 teams
2. Validates schema + parses JSONL
3. Vectorizes (semantic + phonetic + structural embeddings)
4. Indexes across 7 indices (semantic, phonetic, structural, team, theme, contradiction, hermes)
5. Detects contradictions + quality issues
6. Routes to integration specs (beliefs, lexicon, personas, etc.)
7. Logs everything to append-only audit trail
8. Reports status

**Runtime target**: <100ms per finding  
**Scale target**: 200+ findings/night (Week 2+)

---

## Pipeline Architecture

```
Raw Findings
(training/research/raw_findings/*.jsonl)
     ↓
  [1] WATCH & DETECT
  Check for new files since last run
     ↓
  [2] INGEST & VALIDATE
  Parse JSONL, check schema, assign IDs
     ↓
  [3] ENRICH
  Add metadata (timestamp, team, corpus size, etc.)
     ↓
  [4] VECTORIZE
  Generate semantic + phonetic + structural embeddings
     ↓
  [5] INDEX
  Store in 7 indices, add to findings.db
     ↓
  [6] DETECT CONTRADICTIONS
  Query existing indices for conflicts
     ↓
  [7] VALIDATE QUALITY
  Check confidence, bias markers, authenticity
     ↓
  [8] MAP TO HERMES
  Route to integration specs (beliefs, lexicon, crossroads, etc.)
     ↓
  [9] AUDIT & LOG
  Write to validated_findings.jsonl + indices.json metadata
     ↓
  [10] REPORT
  Send status to EXECUTION_LOG + AUDIT_REPORT
     ↓
Indexed & Ready for Generation
```

---

## Pseudocode

```python
def nightly_ingestion_run():
    """
    Main nightly ingestion orchestrator.
    Runs: 23:00 UTC each night (or on-demand during Week 2+)
    """
    
    start_time = now()
    run_id = generate_uuid()
    findings_ingested = 0
    findings_failed = 0
    contradictions_detected = 0
    
    # [1] WATCH & DETECT
    raw_findings_dir = "training/research/raw_findings"
    new_files = find_files_since_last_run(raw_findings_dir, last_run_time)
    
    if not new_files:
        log(f"[{run_id}] No new findings. Exiting.")
        return
    
    log(f"[{run_id}] Found {len(new_files)} new finding files")
    
    for file_path in new_files:
        team_name = extract_team_from_path(file_path)  # e.g., "semantic-cartographers"
        
        # [2] INGEST & VALIDATE
        findings = parse_jsonl(file_path)
        
        for raw_finding in findings:
            try:
                # Validate schema
                finding = validate_finding_schema(raw_finding, team_name)
                
                # Assign unique ID
                finding["id"] = f"{team_name}#{generate_short_id()}"
                finding["ingestion_timestamp"] = now_iso8601()
                finding["run_id"] = run_id
                
                # [3] ENRICH
                finding["team"] = team_name
                finding["corpus_size"] = len(finding.get("corpus", []))
                finding["confidence_base"] = calculate_base_confidence(finding)
                
                # [4] VECTORIZE
                embeddings = vectorize_finding(finding)
                # Returns: {
                #   "semantic_384d": [...],      # 384-dim semantic embedding
                #   "phonetic_96d": [...],       # 96-dim phonetic embedding
                #   "structural_64d": [...]     # 64-dim structural patterns
                # }
                
                finding["embeddings"] = embeddings
                
                # [5] INDEX
                store_in_semantic_index(finding, embeddings["semantic_384d"])
                store_in_phonetic_index(finding, embeddings["phonetic_96d"])
                store_in_structural_index(finding, embeddings["structural_64d"])
                store_in_team_index(finding, team_name)
                store_in_theme_cluster(finding, embeddings["semantic_384d"])
                
                # Add to findings.db main table
                findings_db.insert("findings", finding)
                
                # [6] DETECT CONTRADICTIONS
                contradictions = detect_contradictions(finding, all_existing_findings)
                
                if contradictions:
                    finding["contradictions_detected"] = len(contradictions)
                    contradictions_detected += len(contradictions)
                    
                    # Store contradiction edges in findings.db
                    for contradiction in contradictions:
                        findings_db.insert("contradiction_edges", {
                            "finding_a_id": finding["id"],
                            "finding_b_id": contradiction["id"],
                            "conflict_type": contradiction["type"],
                            "severity": contradiction["severity"],
                            "resolution_status": "pending_audit",
                            "detected_at": now_iso8601()
                        })
                        
                        # Log for weekly DECISIONS.md audit
                        log_to_decision_audit(finding, contradiction)
                
                # [7] VALIDATE QUALITY
                quality_check = run_quality_audit(finding)
                
                if quality_check["status"] == "FAIL":
                    finding["verification_status"] = "quality_failed"
                    finding["quality_issues"] = quality_check["issues"]
                    findings_failed += 1
                    alert(f"Quality failure for {finding['id']}: {quality_check['issues']}")
                    continue
                
                finding["verification_status"] = "pending_hermes_mapping"
                
                # [8] MAP TO HERMES
                hermes_mappings = map_to_hermes_regions(finding)
                # Returns: {
                #   "beliefs": [{"region": "beliefs.json", "mapping": {...}}],
                #   "lexicon": [{"region": "lexicon/core.json", "mapping": {...}}],
                #   "personas": [...],
                #   ...
                # }
                
                finding["hermes_mappings"] = hermes_mappings
                
                # Store HERMES routing edges in findings.db
                for region_name, mappings in hermes_mappings.items():
                    for mapping in mappings:
                        findings_db.insert("hermes_integration_edges", {
                            "finding_id": finding["id"],
                            "brain_region": region_name,
                            "mapping_confidence": mapping.get("confidence", 0.8),
                            "mapping_details": json.dumps(mapping)
                        })
                
                # [9] AUDIT & LOG
                # Append to immutable audit trail
                append_to_validated_findings_log(finding)
                
                # Update indices.json metadata
                update_indices_metadata(
                    total_findings_indexed=findings_db.count("findings"),
                    last_updated=now_iso8601()
                )
                
                findings_ingested += 1
                
            except ValidationError as e:
                log_error(f"Validation failed for finding in {file_path}: {e}")
                findings_failed += 1
                continue
            except Exception as e:
                log_error(f"Unexpected error processing {file_path}: {e}")
                findings_failed += 1
                continue
    
    # [10] REPORT
    end_time = now()
    elapsed_ms = (end_time - start_time).total_seconds() * 1000
    
    report = {
        "run_id": run_id,
        "timestamp": now_iso8601(),
        "findings_ingested": findings_ingested,
        "findings_failed": findings_failed,
        "contradictions_detected": contradictions_detected,
        "elapsed_ms": elapsed_ms,
        "avg_ms_per_finding": elapsed_ms / max(findings_ingested, 1),
        "status": "SUCCESS" if findings_failed == 0 else "PARTIAL"
    }
    
    append_to_execution_log(report)
    update_velocity_dashboard(report)
    
    if contradictions_detected > 0:
        alert_decision_cartographers(f"Detected {contradictions_detected} contradictions; awaiting weekly audit")
    
    if findings_failed > 0:
        alert_values_stewards(f"{findings_failed} findings failed quality checks")
    
    log(f"[{run_id}] Ingestion complete: {findings_ingested} ingested, "
        f"{findings_failed} failed, {contradictions_detected} contradictions, "
        f"{elapsed_ms:.0f}ms total, {report['avg_ms_per_finding']:.1f}ms/finding")


def vectorize_finding(finding: dict) -> dict:
    """
    Generate 3 embedding types from finding text.
    Assumes embedding models already loaded in memory.
    """
    
    text = finding.get("claim", "")
    
    # Semantic: What does this mean? (384-dim, quantized int8, 4:1 compression)
    semantic_embedding = semantic_model.encode(text)  # 384-dim float32
    semantic_embedding = quantize_to_int8(semantic_embedding)  # Compress
    
    # Phonetic: How does this sound? (96-dim, unquantized)
    # Extract phonetic features from finding if it's about sound/rhyme
    if is_phonetic_finding(finding):
        phonetic_embedding = phonetic_model.encode(extract_phonetic_text(finding))
    else:
        phonetic_embedding = phonetic_model.encode(text)  # Generic encoding
    
    phonetic_embedding = np.array(phonetic_embedding, dtype=np.float32)
    
    # Structural: What's the pattern? (64-dim, quantized int4, 8:1 compression)
    if is_structural_finding(finding):
        structural_embedding = structural_model.encode(extract_structural_text(finding))
    else:
        structural_embedding = structural_model.encode(text)
    
    structural_embedding = quantize_to_int4(structural_embedding)  # Aggressive compression
    
    return {
        "semantic_384d": semantic_embedding.tolist(),
        "phonetic_96d": phonetic_embedding.tolist(),
        "structural_64d": structural_embedding.tolist()
    }


def detect_contradictions(finding: dict, all_findings: list) -> list:
    """
    Query vector indices for contradicting findings.
    Semantic similarity + explicit conflict detection.
    """
    
    contradictions = []
    
    # [SEMANTIC SIMILARITY] Find similar findings
    semantic_embedding = np.array(finding["embeddings"]["semantic_384d"])
    similar_findings = semantic_index.query(semantic_embedding, top_k=10)
    
    for similar_finding in similar_findings:
        # Check for contradiction markers
        if has_contradiction_markers(finding, similar_finding):
            contradiction_type = infer_contradiction_type(finding, similar_finding)
            severity = assess_contradiction_severity(finding, similar_finding)
            
            contradictions.append({
                "id": similar_finding["id"],
                "type": contradiction_type,
                "severity": severity,  # "low", "medium", "high"
                "finding_a_claim": finding.get("claim"),
                "finding_b_claim": similar_finding.get("claim")
            })
    
    # [EXPLICIT CONFLICT] Check if finding explicitly mentions contradiction
    if "contradicts" in finding:
        for contradicted_id in finding["contradicts"]:
            contradicted = findings_db.get("findings", contradicted_id)
            if contradicted:
                contradictions.append({
                    "id": contradicted_id,
                    "type": "explicit_contradiction",
                    "severity": "high",
                    "finding_a_claim": finding.get("claim"),
                    "finding_b_claim": contradicted.get("claim")
                })
    
    return contradictions


def run_quality_audit(finding: dict) -> dict:
    """
    Multi-stage quality validation.
    Returns: {"status": "PASS"/"FAIL", "issues": [...], "score": 0.0-1.0}
    """
    
    issues = []
    scores = []
    
    # [SCHEMA] All required fields present?
    required = ["claim", "team", "corpus", "confidence", "methodology"]
    for field in required:
        if field not in finding:
            issues.append(f"Missing required field: {field}")
    
    if issues:
        return {"status": "FAIL", "issues": issues, "score": 0.0}
    
    # [CORPUS SIZE] Reasonable sample?
    corpus_size = len(finding.get("corpus", []))
    if corpus_size < 10:
        issues.append(f"Corpus too small: {corpus_size} (recommend ≥ 100)")
        scores.append(0.5)
    elif corpus_size >= 100:
        scores.append(0.9)
    else:
        scores.append(0.7)
    
    # [CONFIDENCE JUSTIFICATION] Is claimed confidence justified?
    base_confidence = calculate_base_confidence(finding)
    claimed_confidence = finding.get("confidence", 0.5)
    
    if abs(claimed_confidence - base_confidence) > 0.2:
        issues.append(f"Confidence mismatch: claimed {claimed_confidence}, "
                     f"estimated from corpus size {base_confidence}")
        scores.append(0.6)
    else:
        scores.append(0.9)
    
    # [BIAS DETECTION] Any obvious biases?
    bias_score = detect_bias_markers(finding)
    if bias_score < 0.6:
        issues.append(f"Potential bias detected (score: {bias_score:.2f})")
        scores.append(0.5)
    else:
        scores.append(0.9)
    
    # [METHODOLOGY] Clearly described?
    if "methodology" not in finding or len(finding["methodology"]) < 20:
        issues.append("Methodology unclear or too brief")
        scores.append(0.6)
    else:
        scores.append(0.85)
    
    # Overall
    overall_score = np.mean(scores)
    status = "PASS" if overall_score >= 0.70 else "FAIL"
    
    return {"status": status, "issues": issues, "score": overall_score}


def map_to_hermes_regions(finding: dict) -> dict:
    """
    Route finding to relevant HERMES brain regions.
    Returns mapping specifications for integration.
    """
    
    mappings = {
        "beliefs.json": [],
        "lexicon/core.json": [],
        "personas.json": [],
        "patternPacks.json": [],
        "occasionPacks.json": [],
        "crossroads.json": [],
        "roadmap.json": []
    }
    
    # Analyze finding domain to determine target regions
    domain = finding.get("domain", "general")
    
    if domain == "semantic":
        # Semantic finding → beliefs + lexicon
        mappings["beliefs.json"].append({
            "mapping_type": "theme_cluster",
            "confidence": finding.get("confidence"),
            "claim_summary": finding.get("claim")
        })
        mappings["lexicon/core.json"].append({
            "mapping_type": "semantic_theme",
            "sub_themes": finding.get("sub_themes", []),
            "confidence": finding.get("confidence")
        })
    
    elif domain == "phonetic":
        # Phonetic finding → beliefs + patterns
        mappings["beliefs.json"].append({
            "mapping_type": "phonetic_constraint",
            "confidence": finding.get("confidence"),
            "claim_summary": finding.get("claim")
        })
        mappings["patternPacks.json"].append({
            "mapping_type": "rhyme_pattern",
            "confidence": finding.get("confidence")
        })
    
    elif domain == "structural":
        # Structural finding → patterns + beliefs
        mappings["patternPacks.json"].append({
            "mapping_type": "structure_template",
            "confidence": finding.get("confidence"),
            "pattern_name": finding.get("pattern_name")
        })
        mappings["beliefs.json"].append({
            "mapping_type": "structural_belief",
            "confidence": finding.get("confidence")
        })
    
    elif domain == "style":
        # Style finding → personas + occasions + roadmap
        if "persona_signature" in finding:
            mappings["personas.json"].append({
                "mapping_type": "persona_characteristic",
                "confidence": finding.get("confidence")
            })
        if "occasion_marker" in finding:
            mappings["occasionPacks.json"].append({
                "mapping_type": "occasion_pattern",
                "confidence": finding.get("confidence")
            })
        mappings["roadmap.json"].append({
            "mapping_type": "style_evolution_tracking",
            "confidence": finding.get("confidence")
        })
    
    elif domain == "decision":
        # Decision finding → crossroads + roadmap
        mappings["crossroads.json"].append({
            "mapping_type": "routing_rule",
            "confidence": finding.get("confidence"),
            "conditions": finding.get("conditions", {})
        })
        mappings["roadmap.json"].append({
            "mapping_type": "decision_bottleneck_resolution",
            "confidence": finding.get("confidence")
        })
    
    elif domain == "quality":
        # Quality finding → all regions (quality gates)
        for region in mappings:
            mappings[region].append({
                "mapping_type": "quality_gate",
                "confidence": finding.get("confidence"),
                "metric": finding.get("metric")
            })
    
    return {k: v for k, v in mappings.items() if v}  # Return non-empty mappings only


def append_to_validated_findings_log(finding: dict):
    """
    Append finding to immutable audit trail.
    File: training/research/vector_db/validated_findings.jsonl
    """
    
    with open("training/research/vector_db/validated_findings.jsonl", "a") as f:
        f.write(json.dumps(finding, default=str) + "\n")
```

---

## Data Structures

### Finding Schema (input from research teams)

```json
{
  "claim": "Love theme clusters into 7 sub-themes",
  "team": "semantic-cartographers",
  "domain": "semantic",
  "methodology": "K-means clustering on 384-dim semantic embeddings of 500 love songs",
  "corpus": ["song_id_1", "song_id_2", ...],
  "corpus_size": 500,
  "confidence": 0.92,
  "evidence": [
    {
      "sub_theme": "romantic",
      "description": "Affection and desire between partners",
      "frequency": 0.85
    }
  ],
  "contradicts": ["finding_id_X"],
  "notes": "Optional additional context"
}
```

### Indexed Finding (after vectorization + enrichment)

```json
{
  "id": "semantic-cartographer#a3f2k1",
  "claim": "Love theme clusters into 7 sub-themes",
  "team": "semantic-cartographers",
  "domain": "semantic",
  "ingestion_timestamp": "2026-01-15T23:42:18Z",
  "run_id": "run#abc123",
  "embeddings": {
    "semantic_384d": [0.124, -0.056, ...],
    "phonetic_96d": [0.034, 0.128, ...],
    "structural_64d": [0.012, -0.089, ...]
  },
  "verification_status": "pending_hermes_mapping",
  "contradictions_detected": 0,
  "quality_score": 0.92,
  "hermes_mappings": {
    "beliefs.json": [{"mapping_type": "theme_cluster", "confidence": 0.92}],
    "lexicon/core.json": [{"mapping_type": "semantic_theme", "confidence": 0.92}]
  }
}
```

---

## Performance Targets

| Metric | Target | Current (Week 1) |
|--------|--------|------------------|
| Time to ingest one finding | < 100ms | N/A (no data yet) |
| Vectorization latency | < 50ms | N/A |
| Index update latency | < 10ms | N/A |
| Contradiction detection | < 30ms | N/A |
| Quality audit | < 20ms | N/A |
| HERMES mapping | < 10ms | N/A |
| Total per-finding time | < 100ms | N/A |
| Throughput | 200+ findings/hour | N/A |

---

## Error Handling & Rollback

- **Ingestion failures**: Keep finding in raw_findings/ directory; retry next cycle
- **Vectorization failures**: Mark with `vectorization_status=failed`; alert values-stewards
- **Indexing failures**: Rollback to last checkpoint; fix + rebuild
- **Contradiction detection failure**: Continue; catch in weekly audit
- **HERMES mapping failure**: Finding waits; doesn't block other findings

All failures logged with timestamp + reason for investigation.

---

## Monitoring

Nightly process health checked via:
- Log file size (should grow monotonically)
- Latest entry timestamp (should be < 24 hours old)
- Latency metrics (avg/p95 ms per finding)
- Error rate (failures / total findings)

Alert thresholds:
- Error rate > 5% → Page on-call team
- Avg latency > 150ms → Investigate vectorization / indexing
- No new entries in 48 hours → Check raw_findings/ directory

---

**Version**: 1.0  
**Last Updated**: 2026-01-04  
**Status**: Ready to deploy (Week 2 go-live)
