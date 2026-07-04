# Cross-Team Query API

**Design for research teams to query findings from each other**

---

## Overview

During Week 2+, research teams need to:
- Ask: "What did the semantic-cartographers find about love?"
- Ask: "Which findings contradict my phonetic patterns?"
- Ask: "Show me all theme findings with confidence > 0.85"
- Ask: "Which patterns work best for hip-hop generation?"

This API enables **cross-team knowledge sharing** via vector DB query engine, ensuring no duplication and enabling contradiction detection.

---

## API Design

### Endpoint 1: Semantic Search

**Use case**: Find findings by meaning (not keyword search)

```
POST /vector_db/query/semantic

Request:
{
  "query": "What linguistic patterns make authentic love lyrics?",
  "top_k": 10,
  "confidence_threshold": 0.75,
  "filter_team": null,  # Optional: filter by team
  "filter_domain": null  # Optional: filter by domain (semantic, phonetic, etc.)
}

Response:
{
  "query_id": "query#abc123",
  "query_embedding": [0.124, -0.056, ...],  # 384-dim
  "results": [
    {
      "finding_id": "values-steward#x1k2m9",
      "rank": 1,
      "similarity": 0.87,
      "team": "values-stewards",
      "claim": "Authentic love lyrics combine high pronoun 'I' ratio (>0.3) with emotional contrast",
      "confidence": 0.92,
      "corpus_size": 500
    },
    {
      "finding_id": "semantic-cartographer#a3f2k1",
      "rank": 2,
      "similarity": 0.79,
      "team": "semantic-cartographers",
      "claim": "Love theme splits into 7 sub-themes: romantic, loss, longing, ...",
      "confidence": 0.92,
      "corpus_size": 500
    }
  ],
  "query_time_ms": 28
}
```

### Endpoint 2: Phonetic Pattern Search

**Use case**: Find findings about sound, rhyme, phonetic constraints

```
POST /vector_db/query/phonetic

Request:
{
  "query": "/ɔɪ/ rhyme patterns",
  "top_k": 5,
  "filter_team": "phonetic-embeddors"
}

Response:
{
  "results": [
    {
      "finding_id": "phonetic-embedder#k9l2p5",
      "claim": "IPA /ɔɪ/ (oi sound) creates strongest rhyme with /aɪ/ (ai sound)",
      "confidence": 0.78,
      "phonetic_similarity": 0.94  # Phonetic space similarity
    }
  ]
}
```

### Endpoint 3: Filter by Domain & Team

**Use case**: "Show all structural findings from pattern-linguists"

```
POST /vector_db/query/filter

Request:
{
  "domain": "structural",  # semantic, phonetic, structural, style, decision, quality
  "team": "pattern-linguists",
  "confidence_min": 0.75,
  "limit": 50
}

Response:
{
  "results": [
    {
      "finding_id": "pattern-linguist#d4f1n2",
      "claim": "AABB rhyme scheme in 80% of pop verse",
      "confidence": 0.87
    },
    {
      "finding_id": "pattern-linguist#e5g2o3",
      "claim": "Iambic tetrameter (8-9 syllables) dominates pop",
      "confidence": 0.84
    }
  ],
  "total_results": 14,
  "returned": 2
}
```

### Endpoint 4: Find Contradictions for a Finding

**Use case**: "Does any other team's finding contradict mine?"

```
POST /vector_db/query/contradictions

Request:
{
  "finding_id": "decision-cartographer#h7i3q8",
  "include_related": true  # Return findings that are "tension points"
}

Response:
{
  "finding": {
    "id": "decision-cartographer#h7i3q8",
    "claim": "When generating for persona='experimental', use 30% free verse"
  },
  "contradictions": [
    {
      "contradiction_id": "pattern-linguist#f6k2r1",
      "contradiction_claim": "Structured verse generates 25% higher user ratings than free verse",
      "conflict_severity": "medium",
      "teams_involved": ["decision-cartographers", "pattern-linguists"],
      "resolution_status": "pending_audit"
    }
  ],
  "related_findings": [
    {
      "id": "latent-geometer#j9m4s2",
      "claim": "Free verse semantic space has lower cluster stability (0.62 vs 0.85)",
      "relevance": "tension_point"  # Not contradicting, but relevant to understanding the conflict
    }
  ]
}
```

### Endpoint 5: Trace Evidence Chain

**Use case**: "What corpus evidence supports this finding?"

```
POST /vector_db/query/evidence_trace

Request:
{
  "finding_id": "semantic-cartographer#a3f2k1",
  "expand_corpus": true  # Include example songs from corpus
}

Response:
{
  "finding": {
    "id": "semantic-cartographer#a3f2k1",
    "claim": "Love theme splits into 7 sub-themes",
    "corpus_size": 500,
    "methodology": "K-means clustering on 384-dim embeddings"
  },
  "corpus_examples": [
    {
      "song_id": "song_001",
      "title": "All of Me",
      "artist": "John Legend",
      "sub_theme_assigned": "romantic",
      "confidence": 0.96
    }
  ],
  "quality_audit": {
    "status": "PASS",
    "confidence_justified": true,
    "bias_score": 0.88
  }
}
```

### Endpoint 6: Query by Use-Case (Cross-Domain)

**Use case**: "What findings help me generate a hip-hop love song?"

```
POST /vector_db/query/by_usecase

Request:
{
  "theme": "love",
  "genre": "hip-hop",
  "persona": "storyteller",
  "occasion": "introspection",
  "top_k": 20
}

Response:
{
  "use_case": {
    "theme": "love",
    "genre": "hip-hop",
    "persona": "storyteller",
    "occasion": "introspection"
  },
  "findings": [
    {
      "finding_id": "semantic-cartographer#xyz",
      "domain": "semantic",
      "claim": "Love theme sub-themes relevant to introspection: loss, longing, self-love",
      "relevance_score": 0.92
    },
    {
      "finding_id": "decision-cartographer#abc",
      "domain": "decision",
      "claim": "Hip-hop love songs: prioritize rhyme complexity, then authenticity",
      "relevance_score": 0.88
    },
    {
      "finding_id": "phonetic-embedder#def",
      "domain": "phonetic",
      "claim": "Multisyllable rhymes enable hip-hop flow authenticity",
      "relevance_score": 0.84
    }
  ]
}
```

---

## Query Latency SLA

| Query Type | P50 | P95 | P99 |
|------------|-----|-----|-----|
| Semantic search (top-10) | 25ms | 50ms | 100ms |
| Phonetic search | 20ms | 40ms | 80ms |
| Filter (domain + team) | 15ms | 35ms | 70ms |
| Contradiction detection | 30ms | 70ms | 150ms |
| Evidence trace | 40ms | 100ms | 200ms |
| Use-case query | 50ms | 150ms | 300ms |

Target: All queries < 500ms in production (Week 3+)

---

## Authentication & Rate Limiting

```
Header: Authorization: Bearer <team_token>

Rate limits (per team):
  - 1000 queries/day during Week 2 (exploration phase)
  - 10,000 queries/day during Week 3+ (heavy usage)
  - Burst limit: 100 queries/minute

Response on rate limit:
{
  "error": "Rate limit exceeded",
  "retry_after_seconds": 60
}
```

---

## Example Workflows

### Workflow 1: Semantic-Cartographer Checking for Duplicates

```
Step 1: "I'm about to submit finding: Love theme has 7 sub-themes"
  Query: /vector_db/query/semantic
  Query text: "Love theme sub-themes"
  Result: "semantic-cartographer#a3f2k1 already submitted this finding (similarity 0.95)"

Step 2: "Avoid duplicate; instead submit variation on existing finding"
  Or: "Extend existing finding with new evidence"
```

### Workflow 2: Decision-Cartographer Finding Contradictions

```
Step 1: "I'm proposing: Experimental personas use 30% free verse"
  Query: /vector_db/query/contradictions
  Finding: decision-cartographer#h7i3q8
  Result: "CONTRADICTION DETECTED: pattern-linguist#f6k2r1 says structured verse 
           generates 25% higher ratings. Severity: medium. Awaiting audit."

Step 2: "Cross-check with related finding"
  Query: /vector_db/query/evidence_trace
  Finding: pattern-linguist#f6k2r1
  Result: "Corpus: 1000 songs analyzed via user ratings. Methodology: A/B test comparison"

Step 3: "OK, this is a real contradiction. Escalate to DECISIONS.md for audit"
  Action: Document in decisions.md, propose routing rule (experimental personas 
          opt-in to lower effectiveness as trade-off for innovation)
```

### Workflow 3: Pattern-Linguist Discovering Phonetic Constraint

```
Step 1: "I found: Iambic tetrameter works well for pop verses"
  Query: /vector_db/query/by_domain
  Domain: phonetic
  Genre: pop
  Result: "phonetic-embedder#k9l2p5 found: IPA /ɔɪ/ rhymes create flow challenges 
           in certain stress positions. This constrains your meter pattern."

Step 2: "Use this constraint to refine my pattern finding"
  Update: "Iambic tetrameter works well IF it avoids /ɔɪ/ rhymes in weak syllables"
```

---

## Implementation Notes

### Backend

- Query engine built on vector indices (semantic, phonetic, structural)
- Contradiction detection: semantic similarity + explicit conflict markers
- All queries cached in Redis (24-hour TTL) to reduce repeated queries
- Audit trail: all queries logged with team + timestamp (optional privacy later)

### Frontend (for research teams)

- CLI tool: `kudbee-query`
- Example: `kudbee-query semantic "What love patterns exist?" --top-k 10 --confidence-min 0.75`
- Web UI (optional, Week 4+): Graphical query builder + results visualization

---

## Status

- **Week 1**: API design (this document)
- **Week 2**: API deployed, teams start querying
- **Week 3**: Usage patterns analyzed, optimization applied
- **Week 4+**: Full cross-team knowledge integration operational

---

**Version**: 1.0  
**Last Updated**: 2026-01-04  
**Status**: Design ready, implementation pending (Week 2 go-live)
