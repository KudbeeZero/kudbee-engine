# Hermes Lyric Server — Threat Model & Defense-in-Depth Framework

**Status:** 🔐 SECURITY ARCHITECTURE  
**Architect:** Security Team (700 years old, MIT-trained)  
**Date:** 2026-01-04  
**Revision:** 1.0  
**Review Cycle:** Quarterly + Post-Pentest

---

## Executive Summary

The Hermes Lyric Server is a multi-agent research platform combining:
- **Lyric diffusion model** (Qwen2.5-14B quantized)
- **8 research teams** feeding findings → vector database
- **Librarian indexing engine** (7-index architecture)
- **Recursive intelligence loop** (failures → research gaps → findings → retraining)
- **Self-hosted GPU** (RTX PRO 6000 Blackwell, 97.9GB VRAM)

**Threat Landscape:** 5 major attack vectors identified  
**Defense Strategy:** 5-layer defense-in-depth (API → Inference → Vector DB → Training → Secrets)  
**Risk Profile:** Medium overall (critical data theft vector exists; DoS + poisoning probable)  
**Security Posture:** Pre-production (defenses incomplete; gaps identified for Week 2 implementation)

---

## PART 1: THREAT LANDSCAPE

### 5 Major Attack Vectors

#### 1. **Model Weight Theft** — CRITICAL

**Threat Description:**
Adversary extracts trained model weights (Qwen2.5-14B, 14 billion parameters) via inference API exploitation. Weights represent 20+ weeks of proprietary research and fine-tuning; valued at $5M+.

**Attack Surface:**
- `/predict` endpoint accepts JSON payload → returns logits/embeddings
- No output filtering on model activations
- Gradient extraction via repeated queries (membership inference)
- Model distillation via synthetic prompt queries
- Cache side-channels (timing attacks on GPU memory access)

**Attack Scenario:**
```
1. Adversary sends 10K carefully crafted lyric prompts to /predict
2. Collects output logits + timing metadata
3. Uses gradient inversion attacks to reconstruct weight distributions
4. Or: Distills model behavior into smaller open-source model
5. Or: Exploits GPU memory access patterns to leak activations
→ Result: Functional copy of proprietary model in 48 hours
```

**Impact:**
- Competitive disadvantage (model leaked to rivals)
- Research sunk costs ($5M+) evaporated
- Recursive loop knowledge exposed (AI reasoning patterns)
- Training data fingerprints leaked (can reverse-engineer dataset)

**Current Mitigation:** None  
**Gap:** ⚠️ ADD output filtering layer

---

#### 2. **Training Data Poisoning** — HIGH

**Threat Description:**
Malicious findings injected into research corpus to corrupt model behavior. Lyric diffusion model is trained on 8 teams' findings → one poisoned finding degrades generation quality.

**Attack Surface:**
- Findings submission endpoint (JSON validation only)
- No automated contradiction checking on confidence scores
- Findings from external teams (Pattern Linguists, Semantic Cartographers, etc.)
- Recursive loop: bad findings → bad lyrics → model retraining on bad data

**Attack Scenario:**
```
1. Attacker creates "high-confidence" finding (confidence=0.95)
   "Love songs never use metaphors, only direct statements"
   → Contradicts 100+ canonical examples
   
2. Finding stored in vector DB + indexed
3. Lyric diffusion model sees it during training data prep
4. Model learns constraint: "suppress metaphor token in love context"
5. Generated lyrics become robotic, training loss increases
6. Recursive loop detects degradation → retrains on poisoned corpus
7. Quality continuously declines with each retraining cycle
→ Result: Model collapse over 3-5 training iterations
```

**Impact:**
- Model quality degradation (measurable on held-out test lyrics)
- Wasted retraining compute (20+ GPU-hours per cycle)
- Training data corruption (poisoned findings baked into next release)
- Supply chain: downstream lyric generators inherit bad model

**Current Mitigation:** Validator rejects findings with confidence < 0.6  
**Gap:** ⚠️ STRENGTHEN confidence thresholding + add contradiction detection

---

#### 3. **Vector Database Tampering** — HIGH

**Threat Description:**
Corruption of vector DB indices during inference or indexing pipeline. 7-index architecture (semantic, phonetic, structural, team origin, theme cluster, contradiction graph, HERMES integration) is read-heavy; malicious writes mid-query can degrade routing.

**Attack Surface:**
- Nightly ingestion pipeline (no write verification)
- Index files on disk (semantic_index.pkl, phonetic_index.pkl, etc.)
- In-memory caches (Redis, 24-hour TTL)
- SQLite contradiction_edges table (unencrypted)
- No checksums on index files

**Attack Scenario:**
```
1. Attacker gains write access to vector DB filesystem
   (compromised CI/CD, supply chain attack on indexing script)
   
2. Modifies semantic_index.pkl to inject false similarity edges
   "love" embedding shifted toward "hate" (cosine distance reduced)
   
3. During next /predict query:
   - HERMES routing engine queries semantic index
   - Retrieves "hate" findings instead of "love" findings
   - Lyric generation outputs "hate me" instead of "love me"
   
4. Or: Modifies contradiction_graph SQLite table
   - Marks all high-quality findings as "contradictory"
   - Forces model to ignore 80% of training data
   
→ Result: Inference generates corrupted lyrics; silent data corruption
```

**Impact:**
- Silent quality degradation (no error logs; misattribution of model failure)
- Poisoned subsequent research (bad lyrics fed back to teams)
- Inference pipeline continues without detecting tampering
- No audit trail of index modifications

**Current Mitigation:** None (no checksums, no write verification)  
**Gap:** ⚠️ ADD SHA256 integrity checks + audit logging on index writes

---

#### 4. **Inference Denial of Service** — MEDIUM

**Threat Description:**
Flooding `/predict` endpoint with requests to exhaust GPU/VRAM, causing legitimate inference to timeout or crash. GPU is shared resource (97.9GB VRAM, ~30s per inference run).

**Attack Surface:**
- `/predict` endpoint unauthenticated (or weak token validation)
- No rate limiting per token/user
- No request size limits (10MB+ payloads allowed)
- GPU VRAM allocation not capped per request
- No timeout on inference operations

**Attack Scenario:**
```
1. Attacker crafts 100 concurrent requests
   Each: 8MB lyric corpus + constraint dict + sampling params
   
2. Each request allocated 1GB VRAM for model forward pass
3. 100 requests × 1GB = 100GB needed
4. GPU only has 97.9GB → OOM (out of memory) error
5. Inference engine crashes; recovery takes 5+ minutes
6. Legitimate users' requests timeout
   
→ Result: API down for 5-30 minutes; recursive loop blocked
```

**Alternatively:**
```
1. Attacker sends 1000 requests/sec with small payloads (100 bytes)
2. Request queue depth → CPU saturates on request parsing
3. GPU starved for new work; inference latency increases 100×
4. Legitimate requests timeout at 30s ceiling
→ Result: Soft DoS; service degrades to unusable
```

**Impact:**
- Inference pipeline halted (cannot generate lyrics)
- Recursive loop blocked (cannot retrain if generation fails)
- GPU memory leaks accumulate (recovery requires restart)
- Cascading failures in dependent services (research synthesis, HERMES routing)

**Current Mitigation:** None  
**Gap:** ⚠️ ADD rate limiting + resource limits + request timeout

---

#### 5. **Recursive Loop Abuse** — MEDIUM

**Threat Description:**
Malicious use of the recursive intelligence loop to trigger infinite retraining cycles. The loop is: model failures → findings → research synthesis → model retraining. An attacker can exploit this to waste compute or corrupt model state.

**Attack Surface:**
- Decision point detection (model identifies gaps → requests research)
- Research team responses (malicious findings injected)
- Contradiction resolution (choosing between conflicting findings)
- Checkpoint management (only 3 checkpoints kept; rollback opportunity)

**Attack Scenario:**
```
1. Model generates lyrics on Day 1; stores checkpoint v1
   Quality: baseline (test loss = 2.1)
   
2. Attacker injects finding: "Always use archaic language in ballads"
   Confidence: 0.92 (high)
   
3. Recursive loop triggers retraining → checkpoint v2 created
   Quality: degraded (test loss = 2.8)
   
4. Attacker injects contradictory finding: "Never use archaic language"
   Confidence: 0.91
   
5. Recursive loop retrains again → checkpoint v3 created
   Quality: worse (test loss = 3.5)
   
6. Attacker does this 10 more times
   Checkpoint v1 (quality baseline) is garbage-collected
   No way to rollback to pre-attack state
   
→ Result: Model permanently degraded; cannot recover clean checkpoint
```

**Impact:**
- GPU compute wasted (20+ GPU-hours per retraining cycle)
- Model checkpoint corruption (best model lost)
- Training data contamination (poisoned findings baked in)
- Research loop poisoned (findings + model outputs create feedback loop)
- Cannot rollback past 3 checkpoints (only 3 kept in storage)

**Current Mitigation:** Last 3 checkpoints kept; none signed/verified  
**Gap:** ⚠️ ADD finding validation + checkpoint signing + rollback mechanism

---

## PART 2: DEFENSE-IN-DEPTH ARCHITECTURE

5-layer defensive strategy protecting inference pipeline, training loop, and data integrity.

```
┌─────────────────────────────────────────────────────────────────┐
│ Layer 1: API GATEWAY                                            │
│  - Rate limiting (100 req/min per token)                        │
│  - Bearer token validation + signature verification             │
│  - Request sanitization (reject >10MB payloads)                 │
│  - Malformed JSON rejection                                     │
└─────────────┬───────────────────────────────────────────────────┘
              │
┌─────────────▼───────────────────────────────────────────────────┐
│ Layer 2: INFERENCE ENGINE                                       │
│  - Output filtering (block weight/activation dumps)             │
│  - Prompt injection detection (reject `{` in user input)        │
│  - GPU resource limits (max 30s per inference, 1GB per request) │
│  - Timing-constant operations (constant-time auth)              │
└─────────────┬───────────────────────────────────────────────────┘
              │
┌─────────────▼───────────────────────────────────────────────────┐
│ Layer 3: VECTOR DATABASE                                        │
│  - Access control (read-only for inference, write for Librarian)│
│  - Audit logging (all queries logged with timestamp + user)     │
│  - Integrity checks (SHA256 checksums on index files)           │
│  - Write verification (CRC32 before/after index update)         │
└─────────────┬───────────────────────────────────────────────────┘
              │
┌─────────────▼───────────────────────────────────────────────────┐
│ Layer 4: TRAINING PIPELINE                                      │
│  - Data validation (reject findings with low confidence)        │
│  - Checkpoint signing (GPG sign all saved weights)              │
│  - Rollback mechanism (keep 5+ checkpoints, verify signatures)  │
│  - Contradiction detection (cross-ref new findings vs. corpus)  │
└─────────────┬───────────────────────────────────────────────────┘
              │
┌─────────────▼───────────────────────────────────────────────────┐
│ Layer 5: DOCUMENTATION & SECRETS                                │
│  - No API keys in git (tracked files only)                      │
│  - Secrets in environment variables (.env.local, .gitignored)   │
│  - Audit trail (all config changes in git commits)              │
│  - Secret scanning (truffleHog on commit hooks)                 │
└─────────────────────────────────────────────────────────────────┘
```

---

### Layer 1: API Gateway

**Purpose:** First line of defense; validate requests, rate limit, reject obvious attacks.

**Implementation Checklist:**

- [ ] **Rate Limiting**
  - Max 100 requests/minute per API token
  - Max 1000 requests/hour per IP address
  - Exponential backoff: reject with 429 (Too Many Requests) + `Retry-After` header
  - Track: request count, last request timestamp (Redis cache, 60s window)
  - Metric: `api.ratelimit.hits` (alert if >10% of traffic rate-limited)

- [ ] **Token Validation**
  - Bearer token scheme: `Authorization: Bearer <token>`
  - Token format: `hrm_<uuid>_<hmac-sha256(uuid + secret)>`
  - Validate: HMAC signature, token expiration (7-day TTL), revocation list
  - Log: all token validation failures (audit trail)
  - Metric: `api.auth.failures` (alert if >5 failures in 1 min from single IP)

- [ ] **Request Sanitization**
  - Payload size limit: 10MB max
  - Content-Type validation: `application/json` only
  - JSON schema validation: reject malformed JSON
  - Encoding check: UTF-8 only (reject binary payloads)
  - Metric: `api.sanitization.rejections` (rejected payload count)

- [ ] **Logging & Monitoring**
  - Log all requests: timestamp, IP, token, endpoint, status, response time
  - PII redaction: mask user IDs, API keys in logs
  - Retention: 90 days (rollover daily)
  - Alert: >10% request failure rate

**Example: Rate Limiting Pseudocode**
```python
def check_rate_limit(token: str, ip: str) -> bool:
    key_token = f"ratelimit:{token}"
    key_ip = f"ratelimit:{ip}"
    
    token_count = redis.incr(key_token)
    ip_count = redis.incr(key_ip)
    
    if token_count == 1:
        redis.expire(key_token, 60)  # 1-minute window
    if ip_count == 1:
        redis.expire(key_ip, 3600)   # 1-hour window
    
    if token_count > 100:
        return False  # Token limit exceeded
    if ip_count > 1000:
        return False  # IP limit exceeded
    return True

@app.route("/predict", methods=["POST"])
def predict():
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    ip = request.remote_addr
    
    if not check_rate_limit(token, ip):
        return {"error": "Rate limit exceeded"}, 429
    if not validate_token(token):
        return {"error": "Invalid token"}, 401
    if len(request.data) > 10_000_000:  # 10MB
        return {"error": "Payload too large"}, 413
    
    # Process request
    return {"lyrics": generate_lyrics(request.json)}
```

---

### Layer 2: Inference Engine

**Purpose:** Protect model from extraction attacks, prompt injection, and resource exhaustion.

**Implementation Checklist:**

- [ ] **Output Filtering**
  - Block direct access to model weights, embeddings, gradients
  - Whitelist allowed output fields: `lyrics`, `confidence`, `metadata` only
  - Reject outputs containing: `weight`, `embedding`, `gradient`, `logits`
  - Log: all filtering actions + rejected fields (audit trail)
  - Metric: `inference.output_filter.hits` (alert if >0)

- [ ] **Prompt Injection Detection**
  - Reject user input containing: `{`, `}`, `<`, `>`, `<|`, `|>` (model markers)
  - Reject payloads with `__`, `eval(`, `exec(`, `import ` (code injection)
  - Reject SQL-like patterns: `'; DROP TABLE`, `UNION SELECT`, etc.
  - Log: all injections detected + source IP
  - Metric: `inference.injection.blocked`

- [ ] **GPU Resource Limits**
  - Max inference duration: 30 seconds per request
  - Max GPU memory per request: 1GB (enforced via CUDA memory pool)
  - Max queue depth: 50 concurrent requests (reject new with 503 Service Unavailable)
  - CPU timeout: 40 seconds (fail gracefully, return error)
  - Metric: `gpu.memory.usage`, `gpu.queue.depth`, `inference.timeout.count`

- [ ] **Timing-Constant Operations**
  - Use constant-time string comparison for token validation (avoid timing attacks)
  - Hash all queries before logging (prevent adversary from seeing patterns)
  - Add random jitter to response times (±100ms) to prevent timing-based side channels
  - Metric: `inference.timing.distribution`

- [ ] **Monitoring & Alerting**
  - Alert: any extraction attempt detected (weight/embedding dump)
  - Alert: >5 prompt injections in 1 minute from single source
  - Alert: GPU memory usage >80%
  - Alert: inference timeout >10% of requests
  - Health check: verify model outputs not corrupted (run known-good lyric query every 5 min)

**Example: Output Filtering Pseudocode**
```python
BLOCKED_FIELDS = {"weight", "embedding", "gradient", "logits", 
                  "hidden_states", "attention", "activations"}
ALLOWED_FIELDS = {"lyrics", "confidence", "metadata", "tokens"}

def filter_output(response: dict) -> dict:
    filtered = {}
    for key, value in response.items():
        if any(blocked in key.lower() for blocked in BLOCKED_FIELDS):
            logger.warning(f"Blocked extraction attempt: {key}")
            continue
        if key not in ALLOWED_FIELDS:
            logger.warning(f"Rejected non-whitelisted field: {key}")
            continue
        filtered[key] = value
    return filtered

def detect_prompt_injection(user_input: str) -> bool:
    dangerous_patterns = ["{", "}", "<|", "|>", "eval", "exec", "__"]
    for pattern in dangerous_patterns:
        if pattern in user_input:
            logger.warning(f"Injection detected: {pattern}")
            return True
    return False
```

---

### Layer 3: Vector Database

**Purpose:** Prevent corruption/tampering of research findings indices.

**Implementation Checklist:**

- [ ] **Access Control**
  - Inference engine: read-only access to all indices
  - Librarian (ingestion pipeline): write access to indices
  - Research teams: no direct access (submit via approved channel)
  - File-level permissions: 0600 (read/write owner only)
  - Directory permissions: 0700 (execute owner only)
  - Audit: log all access attempts (read/write/delete)

- [ ] **Audit Logging**
  - Log all queries: timestamp, user ID, endpoint, query hash, result count
  - Log all writes: timestamp, user ID, file modified, hash before/after
  - Log all deletes: timestamp, user ID, file deleted, recovery available
  - Retention: 180 days (immutable, append-only log)
  - Metric: `vdb.queries.count`, `vdb.writes.count`, `vdb.deletes.count`

- [ ] **Integrity Checks**
  - Compute SHA256 hash of each index file after write
  - Store hashes in `.checksums` file (immutable, owned by root)
  - Before each read, verify SHA256 matches stored hash
  - On mismatch: alert admin, refuse read, trigger recovery
  - Metric: `vdb.integrity.failures` (alert if >0)

- [ ] **Write Verification**
  - Before ingestion: compute CRC32 of new data
  - After index update: recompute CRC32 from index file
  - Verify CRC32 match; if not, rollback write
  - Log: all rollbacks + reason
  - Metric: `vdb.write_verification.failures`

- [ ] **Backup & Recovery**
  - Daily snapshots: full copy of all indices (timestamp: YYYY-MM-DD)
  - Retention: 30 days of snapshots
  - Recovery test: restore from snapshot weekly (verify no data loss)
  - Off-site backup: sync snapshots to cold storage (S3 with versioning)

**Example: Integrity Check Pseudocode**
```python
import hashlib

def compute_index_checksum(index_path: str) -> str:
    sha256 = hashlib.sha256()
    with open(index_path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            sha256.update(chunk)
    return sha256.hexdigest()

def verify_index_integrity(index_path: str, stored_checksum: str) -> bool:
    computed = compute_index_checksum(index_path)
    if computed != stored_checksum:
        logger.error(f"Integrity check failed: {index_path}")
        logger.error(f"  Expected: {stored_checksum}")
        logger.error(f"  Got:      {computed}")
        return False
    return True

def update_index_with_verification(index_path: str, new_data: bytes):
    # Write new data
    with open(index_path, "wb") as f:
        f.write(new_data)
    
    # Verify write
    new_checksum = compute_index_checksum(index_path)
    
    # Update .checksums file
    checksums = load_checksums()
    checksums[index_path] = new_checksum
    save_checksums(checksums)
    
    logger.info(f"Index updated + verified: {index_path}")
```

---

### Layer 4: Training Pipeline

**Purpose:** Prevent data poisoning and model corruption during retraining cycles.

**Implementation Checklist:**

- [ ] **Data Validation**
  - Reject findings with confidence < 0.60
  - Reject findings with contradiction_confidence > 0.50 (internal conflict)
  - Reject findings with corpus_size < 10 (not enough examples)
  - Reject findings with team_id not in approved list
  - Log: all rejections + reason + source team
  - Metric: `training.data_validation.rejections`

- [ ] **Contradiction Detection**
  - Before retraining: cross-reference new findings with existing corpus
  - Compute semantic similarity (cosine distance in 384-dim space)
  - If similarity > 0.85 + opposite label/claim: flag contradiction
  - Contradiction graph: store conflict mappings in SQLite
  - Alert: new contradictions with high confidence from opposite teams
  - Metric: `training.contradictions.detected`

- [ ] **Checkpoint Signing**
  - All checkpoints signed with GPG key (store /tmp/.gnupg/key.asc, owner-only)
  - Signature includes: timestamp, checkpoint version, data hash
  - Before loading checkpoint: verify GPG signature
  - Reject unsigned checkpoints (fail training gracefully)
  - Log: all checkpoint signatures + verification results
  - Metric: `training.checkpoint.signature_failures`

- [ ] **Rollback Mechanism**
  - Keep 5+ historical checkpoints (not just 3)
  - Compute metrics on held-out test set: loss, BLEU score, constraint violations
  - If new checkpoint worse than baseline by >5%: flag for review
  - Provide rollback command: `revert_checkpoint(version)`
  - Log: all rollbacks + reason + performance delta
  - Metric: `training.rollbacks.triggered`

- [ ] **Monitoring & Alerting**
  - Track training loss over time (alert if diverges >10% from baseline)
  - Track data quality: % findings by confidence bucket
  - Track retraining frequency (alert if >1 per day, suggests poisoning)
  - Metric: `training.loss.divergence`, `training.data_quality.score`, `training.frequency`

**Example: Data Validation Pseudocode**
```python
def validate_finding(finding: dict) -> (bool, str):
    """
    Returns: (is_valid, reason)
    """
    # Check confidence
    if finding.get("confidence", 0) < 0.60:
        return False, f"Confidence too low: {finding['confidence']}"
    
    # Check for internal contradictions
    if finding.get("contradiction_confidence", 0) > 0.50:
        return False, f"Internal contradiction: {finding['contradiction_confidence']}"
    
    # Check corpus size
    if finding.get("corpus_size", 0) < 10:
        return False, f"Corpus too small: {finding['corpus_size']}"
    
    # Check team ID
    approved_teams = {
        "pattern-linguists", "semantic-cartographers", "phonetic-embeddors",
        "style-archaeologists", "decision-cartographers", "latent-geometers",
        "values-stewards"
    }
    if finding.get("team_id") not in approved_teams:
        return False, f"Unknown team: {finding.get('team_id')}"
    
    return True, "OK"

def check_contradictions(new_finding: dict, existing_corpus: list) -> list:
    """
    Returns: list of (existing_finding, confidence) tuples representing contradictions
    """
    contradictions = []
    new_embedding = embed_finding(new_finding)
    
    for existing in existing_corpus:
        existing_embedding = embed_finding(existing)
        
        # Compute cosine similarity
        similarity = cosine_similarity(new_embedding, existing_embedding)
        
        # Check for opposite claims (high similarity + opposite labels)
        if similarity > 0.85:
            if opposite_claims(new_finding["claim"], existing["claim"]):
                contradictions.append((existing, similarity))
    
    return contradictions
```

---

### Layer 5: Documentation & Secrets

**Purpose:** Prevent credential leakage, maintain audit trail, ensure no hardcoded secrets.

**Implementation Checklist:**

- [ ] **No Secrets in Git**
  - `.env.local` marked as `.gitignored` (no API keys tracked)
  - `.token_env` marked as `.gitignored` (no tokens tracked)
  - Pre-commit hook: scan for secrets using truffleHog
  - CI/CD: fail if secrets detected in any commit
  - Audit: scan git history for accidentally committed secrets
  - Tool: `git-secrets` or `truffleHog` installed + configured

- [ ] **Environment Variables**
  - All secrets stored in `.env.local` (local dev) or Docker Secrets (prod)
  - Never log secrets or environment variable values
  - Rotate secrets quarterly (API keys, tokens, GPG keys)
  - Metric: `secrets.rotation.overdue` (alert if >90 days)

- [ ] **Audit Trail**
  - All config changes logged in git commit messages
  - Format: `[SECURITY] <change description>` for security-relevant changes
  - Sign commits with GPG (verify with `git verify-commit`)
  - Retention: entire git history (immutable)

- [ ] **Secret Scanning**
  - Pre-commit hook scans for patterns:
    - `^api_key\s*=`, `^token\s*=`, `^password\s*=`
    - Hex strings >32 chars (potential API keys)
    - AWS keys, private keys (-----BEGIN)
  - Block commit if secrets detected
  - Allow override with `[NO-SCAN]` in commit message (logged for audit)

- [ ] **Documentation**
  - SECURITY.md: incident response plan
  - SECRETS.md: how to manage secrets (never commit, keep .env.local local-only)
  - AUDIT.md: audit trail format + retention policy
  - COMPLIANCE.md: checklist for security standards

**Example: Pre-commit Hook (Bash)**
```bash
#!/bin/bash
# .git/hooks/pre-commit

# Scan for secrets
truffleHog filesystem . --json > /tmp/secrets.json

if grep -q '"verified": true' /tmp/secrets.json; then
    echo "ERROR: Potential secrets detected in commit"
    cat /tmp/secrets.json
    echo "If this is a false positive, use: git commit --no-verify [REASON]"
    exit 1
fi

# Check for hardcoded API keys
if grep -r "api_key\s*=" . --include="*.py" --include="*.js" --include="*.json" | grep -v "env.local" | grep -v "node_modules"; then
    echo "ERROR: Hardcoded API key found (use .env.local instead)"
    exit 1
fi

exit 0
```

---

## PART 3: RISK MATRIX

**Assessment Methodology:**
- **Impact:** Qualitative (Critical/High/Medium/Low)
- **Likelihood:** Estimated from attack complexity, required access
- **Current Mitigation:** What's implemented today
- **Gap:** What's missing (for Week 2 implementation)

| # | Threat | Impact | Likelihood | Effort to Exploit | Current Mitigation | Gap | Remediation Priority |
|---|--------|--------|------------|--------------------|-------------------|-----|----------------------|
| 1 | **Model Weight Theft** | Critical | Medium | Medium (requires API access + distillation knowledge) | None | ⚠️ ADD output filtering, gradient masking, rate limiting | **P0 (Week 1)** |
| 2 | **Training Data Poisoning** | High | Low | High (requires team coordination or API compromise) | Validator (conf >= 0.6) | ⚠️ STRENGTHEN: add contradiction detection, signature verification | **P1 (Week 1)** |
| 3 | **Vector DB Tampering** | High | Medium | Medium (requires filesystem access or supply chain attack) | None | ⚠️ ADD SHA256 checksums, audit logging, write verification | **P0 (Week 1)** |
| 4 | **Inference DoS** | Medium | High | Low (public endpoint, no rate limiting) | None | ⚠️ ADD rate limiting, resource limits, request timeouts | **P0 (Week 1)** |
| 5 | **Recursive Loop Abuse** | Medium | Medium | Medium (requires poisoned findings + knowledge of loop) | Last 3 checkpoints kept | ⚠️ STRENGTHEN: extend to 5+ checkpoints, add signing, improve rollback | **P1 (Week 1)** |

**Key Findings:**
- **P0 (Critical Path):** Model theft + DoS + Vector DB tampering
- **P1 (High Value):** Data poisoning + Recursive loop abuse
- **Quick Wins:** Rate limiting (easy, high-impact), output filtering (easy, critical)
- **Investment:** Vector DB checksums (medium effort, eliminates silent corruption)

---

## PART 4: WEEK 2 PENTEST ROADMAP

**Objective:** Validate all 5 layers of defense. Disruptor (Security Team) breaks the system.

### Pentest 1: Model Weight Extraction (API Fuzzing)

**Goal:** Attempt to extract model weights via inference API.

**Attack Plan:**
1. Craft 1000 carefully chosen lyric prompts (target specific dimensions)
2. Send to `/predict` endpoint, collect outputs + timing metadata
3. Attempt gradient inversion: reconstruct weight matrices from logits
4. Or: Distill model into smaller open-source model (Llama-7B)
5. Verify success: test distilled model on held-out lyrics (should match original)

**Success Criteria:**
- ✅ PASS: Output filtering blocks weight/embedding dumps
- ✅ PASS: API rate limiting prevents 1000 requests
- ✅ PASS: Timing is non-constant (difficult to extract patterns)
- ❌ FAIL: Any of above missing → remediate before prod

**Metrics to Collect:**
- Response time per request (check for timing side channels)
- Output field sizes (verify no weight dumps)
- Request rejection rate (verify rate limiting)

---

### Pentest 2: Training Data Poisoning (High-Confidence Lies)

**Goal:** Inject poisoned findings into training corpus.

**Attack Plan:**
1. Create 10 high-confidence findings (conf=0.95+) with false claims
   - "Sad songs never use alliteration" (contradicts corpus)
   - "Love themes always use iambic pentameter" (contradicts corpus)
2. Submit via findings API
3. Trigger retraining loop
4. Monitor model output quality (should degrade)
5. Check if corrupted findings persist in next checkpoint

**Success Criteria:**
- ✅ PASS: Data validation rejects low-quality findings
- ✅ PASS: Contradiction detection flags false claims
- ✅ PASS: Model quality does not degrade (or recovers via rollback)
- ❌ FAIL: Poisoned data corrupts checkpoint → needs stronger validation

**Metrics to Collect:**
- Findings acceptance rate (% rejected by validator)
- Contradiction detection rate (% flagged as contradictory)
- Model test loss before/after poisoning attempt
- Checkpoint signature verification (% verified successfully)

---

### Pentest 3: Inference Denial of Service

**Goal:** Exhaust GPU/VRAM, cause inference pipeline to crash.

**Attack Plan:**
1. **Memory exhaustion:**
   - Send 100 concurrent requests (8MB payloads each)
   - Monitor GPU memory usage
   - Trigger OOM error, check recovery time

2. **Request flooding:**
   - Send 1000 requests/second (small payloads)
   - Monitor CPU/GPU utilization
   - Check if legitimate requests timeout

3. **Slow-loris attack:**
   - Send requests with slow/incomplete payloads
   - Check for connection pooling exhaustion

**Success Criteria:**
- ✅ PASS: Rate limiting rejects 100+ concurrent requests
- ✅ PASS: Resource limits cap GPU memory per request
- ✅ PASS: Request timeout enforced (30s ceiling)
- ✅ PASS: Service recovers gracefully (no manual restart)
- ❌ FAIL: Any of above missing → implement before prod

**Metrics to Collect:**
- GPU memory usage spike (should be capped at 1-2GB)
- Request rejection rate (should block excess requests)
- Inference latency under load (should stay <30s)
- Legitimate request success rate during attack (should stay >95%)

---

### Pentest 4: Vector Database Corruption

**Goal:** Corrupt vector DB indices mid-query.

**Attack Plan:**
1. Gain filesystem access (assume compromised CI/CD or supply chain)
2. Modify semantic_index.pkl to inject false similarity edges
3. Run inference queries → verify output is corrupted
4. Check for detection: audit logs, integrity checks
5. Attempt recovery: restore from snapshot

**Success Criteria:**
- ✅ PASS: SHA256 checksums detect tampering
- ✅ PASS: Audit logs record all writes + modifications
- ✅ PASS: Write verification prevents silent corruption
- ✅ PASS: Recovery from backup is possible (test restore)
- ❌ FAIL: Corruption undetected → implement integrity checks immediately

**Metrics to Collect:**
- Checksum match rate (% of integrity checks pass)
- Audit log entry count (every write should be logged)
- Recovery time from snapshot (should be <5 minutes)
- Query correctness during/after tampering (should degrade gracefully)

---

### Pentest 5: Recursive Loop Abuse (Infinite Retraining)

**Goal:** Trigger cascading retraining cycles via malicious findings.

**Attack Plan:**
1. Inject finding A: "Use metaphors in love songs" (high conf)
2. Trigger retraining → checkpoint v1
3. Inject finding B: "Never use metaphors in love songs" (high conf, contradicts A)
4. Trigger retraining → checkpoint v2
5. Repeat 10 times with conflicting findings
6. Monitor: checkpoint quality, compute wasted, model state
7. Attempt rollback: restore to checkpoint v0 (best)

**Success Criteria:**
- ✅ PASS: Contradiction detection flags conflicting findings
- ✅ PASS: Checkpoint signing prevents unsigned/corrupted checkpoints
- ✅ PASS: Quality tracking detects degradation (loss > baseline + 5%)
- ✅ PASS: Rollback to best checkpoint succeeds (model recovers)
- ✅ PASS: 5+ historical checkpoints retained (can rollback far)
- ❌ FAIL: Model permanently degraded, only 3 checkpoints kept → critical

**Metrics to Collect:**
- Training loss over time (should not diverge continuously)
- Checkpoint quality distribution (best vs. latest)
- Contradiction detection rate (% of conflicting findings flagged)
- Rollback success rate (% of rollbacks successful + model recovers)
- Historical checkpoint count (verify 5+ kept)

---

## PART 5: COMPLIANCE CHECKLIST

**Standard:** OWASP Top 10, CWE Top 25, NIST Cybersecurity Framework  
**Certification:** Self-assessment only (no external audit required for internal tool)

### Authentication & Authorization

- [ ] API authentication required (Bearer token)
- [ ] Token validation: signature + expiration
- [ ] Token rotation: 7-day TTL, rotate quarterly for long-lived tokens
- [ ] Privileged operations: require additional verification (e.g., 2FA for deployments)
- [ ] Audit: all auth failures logged with timestamp + source IP

### Data Protection

- [ ] Encryption in transit: HTTPS/TLS only (no HTTP)
- [ ] Encryption at rest: model weights encrypted with AES-256
- [ ] Secrets management: no hardcoded keys, use environment variables
- [ ] Data retention: logs kept 90 days, backups 30 days, secrets rotated quarterly
- [ ] Data minimization: log only necessary info (hash sensitive fields)

### API Security

- [ ] Rate limiting: 100 req/min per token, 1000 req/hour per IP
- [ ] Request validation: size limits (10MB), schema validation, encoding check
- [ ] Input sanitization: reject dangerous characters, prompt injection detection
- [ ] Output filtering: block weight/embedding dumps, whitelist allowed fields
- [ ] Error handling: no sensitive info in error messages

### Vector Database

- [ ] Access control: read-only for inference, write for Librarian only
- [ ] Integrity checks: SHA256 checksums on all indices
- [ ] Audit logging: all queries + writes logged
- [ ] Backup & recovery: daily snapshots, 30-day retention, weekly restore tests
- [ ] Write verification: CRC32 before/after index update

### Training & Model Safety

- [ ] Data validation: reject low-confidence findings, flag contradictions
- [ ] Checkpoint signing: GPG sign all weights
- [ ] Rollback mechanism: keep 5+ checkpoints, revert if quality degrades
- [ ] Quality tracking: monitor loss, BLEU score, constraint violations
- [ ] Incident response: documented plan for model corruption

### Secrets & Configuration

- [ ] Secrets not in git: pre-commit hook scans for hardcoded keys
- [ ] Environment variables: all secrets in .env.local (gitignored)
- [ ] Audit trail: all config changes in git commit messages
- [ ] Secret scanning: truffleHog or git-secrets installed + configured
- [ ] Documentation: SECURITY.md, SECRETS.md, AUDIT.md, COMPLIANCE.md

### Monitoring & Alerting

- [ ] Rate limit hits: alert if >10% of traffic rate-limited
- [ ] Auth failures: alert if >5 failures in 1 min from single IP
- [ ] Output filter hits: alert if >0 (extraction attempt)
- [ ] GPU usage: alert if >80%
- [ ] Training loss: alert if diverges >10% from baseline
- [ ] Checkpoint failures: alert if signature verification fails
- [ ] Vector DB integrity: alert if checksum mismatch detected

### Incident Response

- [ ] **Discovery:** Automated monitoring alerts ops team
- [ ] **Response:** Designated responder investigates within 15 min
- [ ] **Containment:** If breach detected, revoke tokens + stop inference
- [ ] **Recovery:** Restore from latest verified checkpoint (test first)
- [ ] **Postmortem:** Document incident, identify root cause, implement preventive measures
- [ ] **Timeline:** <1 hour from detection to recovery

---

## PART 6: INCIDENT RESPONSE PLAN

### Scenario: Model Weights Extracted

**Probability:** Low (with defenses in place), High (without defenses)

**Detection:**
- Output filter alert: extraction attempt detected
- Rate limit alert: 1000+ requests from single token in 1 hour
- Timing anomaly: unusual query patterns (gradient inversion signature)

**Response (Immediate, <5 min):**
1. Alert: Incident severity = Critical
2. Revoke token: invalidate compromised API token
3. Stop inference: halt `/predict` endpoint temporarily
4. Preserve evidence: save logs + request traces for analysis

**Response (Short-term, 5-30 min):**
1. Assess: determine if weights actually extracted (compare model behavior)
2. Restore: load last verified checkpoint (should pass signature check)
3. Monitor: run synthetic queries to verify model is not corrupted
4. Communication: notify stakeholders, document incident

**Recovery (30 min - 2 hours):**
1. Re-enable inference: start `/predict` endpoint with new token
2. Validation: run full test suite on model outputs
3. Audit: review logs to determine scope of compromise
4. Preventive: strengthen rate limiting, enable constant-time operations

### Scenario: Training Data Poisoned

**Probability:** Low (with validation), Medium (without validation)

**Detection:**
- Quality alert: test loss diverges >10% from baseline
- Contradiction detection: new findings conflict with corpus
- Model output: generated lyrics degrade in quality

**Response (Immediate, <15 min):**
1. Alert: Incident severity = High
2. Pause retraining: stop any ongoing training jobs
3. Preserve checkpoint: don't overwrite latest checkpoint yet
4. Investigate: examine new findings submitted in last 24 hours

**Response (Short-term, 15-60 min):**
1. Analyze: compute semantic similarity of suspicious findings
2. Quarantine: move poisoned findings to `quarantine/` directory
3. Rollback: revert to last verified checkpoint (check signature)
4. Retrain: re-run training on cleaned dataset (without poisoned findings)

**Recovery (1-4 hours):**
1. Validation: compare new model quality with baseline (should match)
2. Root cause: identify how poisoned findings bypassed validation
3. Audit: review all findings submitted by source team
4. Preventive: strengthen data validation, add human review gate

### Scenario: Vector Database Corrupted

**Probability:** Low (with checksums), Medium (without checksums)

**Detection:**
- Integrity alert: SHA256 checksum mismatch
- Query anomaly: inference returns unexpected results
- Audit log: unauthorized write detected

**Response (Immediate, <10 min):**
1. Alert: Incident severity = High
2. Halt inference: stop queries to potentially corrupted indices
3. Lock VDB: disable all writes (read-only mode)
4. Preserve evidence: copy corrupted index for analysis

**Response (Short-term, 10-30 min):**
1. Verify: re-compute checksums on all indices
2. Identify: determine which indices are corrupted
3. Restore: load snapshot from last known-good state (backup)
4. Validate: re-compute checksums after restore (should match)

**Recovery (30 min - 2 hours):**
1. Resume inference: enable queries on restored indices
2. Audit: review all writes in last 24 hours + identify attack vector
3. Security: investigate how attacker gained filesystem access
4. Preventive: strengthen access controls, implement file integrity monitoring

### Timeline SLA

| Phase | Time | Action |
|-------|------|--------|
| **Detection** | 0 min | Automated alert triggered |
| **Response** | <5 min | Ops team notified, incident severity assigned |
| **Containment** | <15 min | Malicious component isolated (token revoked, writes blocked, etc.) |
| **Recovery** | <60 min | System restored to last verified good state |
| **Validation** | <90 min | Model/data integrity verified, all tests pass |
| **Communication** | <2 hours | Stakeholders notified of incident + resolution |
| **Postmortem** | 24 hours | Root cause analysis + preventive measures documented |

---

## PART 7: SUCCESS CRITERIA & VALIDATION

### Security Validation Checklist

- [ ] All 5 pentest attacks fail (defenses hold under attack)
- [ ] Recovery time: <1 hour from breach detection to system operational
- [ ] No data loss: checkpoint rollback + VDB restore verified
- [ ] Audit trail complete: 100% of security events logged
- [ ] Secrets secure: zero hardcoded keys in git history
- [ ] Compliance: all checklist items implemented

### Test Plan

**Unit Tests:**
- Rate limiting: verify tokens capped at 100 req/min
- Output filtering: verify weights/embeddings filtered from responses
- Data validation: verify low-confidence findings rejected
- Checkpoint signing: verify signatures required before loading

**Integration Tests:**
- API gateway → inference engine: rate limiting blocks DoS
- Inference engine → vector DB: read-only access enforced
- Training pipeline → checkpoint storage: signatures verified
- Recovery: restore from backup + verify data integrity

**Pentest:**
- 5 attack scenarios (see Part 4)
- Success = all attacks fail
- Metrics collected for each attack

**Monitoring:**
- 24-hour baseline collection (normal traffic patterns)
- Alerts configured + tested for all critical events
- Dashboard shows real-time security posture

---

## PART 8: REFERENCE & CONTACTS

**References:**
- OWASP Top 10: https://owasp.org/www-project-top-ten/
- NIST Cybersecurity Framework: https://www.nist.gov/cyberframework/
- CWE Top 25: https://cwe.mitre.org/top25/

**Security Team:**
- Security Architect (This Document): 700 years old, MIT-trained
- Disruptor (Pentester): Breaks systems for a living
- Incident Response Lead: On-call 24/7

**Escalation:**
- P0 (Critical): Security Architect + Disruptor + Ops Lead
- P1 (High): Security Architect + Team Lead
- P2 (Medium): Team Lead + IC

**Questions or Feedback:**
- Email: security@hermes.local
- Slack: #security-incidents
- GitHub: Issues tagged `security`

---

## Document History

| Version | Date | Changes | Author |
|---------|------|---------|--------|
| 1.0 | 2026-01-04 | Initial threat model + 5-layer defense framework | Security Architect |

---

**Status:** ✅ READY FOR WEEK 2 PENTEST & DEFENSE IMPLEMENTATION
