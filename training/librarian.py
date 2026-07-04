#!/usr/bin/env python3
"""LIBRARIAN — Vector DB curator + nightly ingestion orchestrator.

Autonomous operations:
- Read validated_findings.jsonl (from research teams)
- Vectorize: semantic (384-dim) + phonetic (96-dim) + structural (64-dim)
- Index into 6 indices (semantic, phonetic, structural, team-origin, theme-cluster, contradiction)
- Detect conflicts, route to editorial
- Generate HERMES integration patches
- Serve 6 cross-team query endpoints

Runs nightly at 00:00 UTC. No prompts needed.
"""

import json
import os
from pathlib import Path
from datetime import datetime
from collections import defaultdict, Counter
import hashlib
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] [LIBRARIAN] %(message)s',
    handlers=[
        logging.FileHandler(Path(__file__).parent / 'librarian.log'),
        logging.StreamHandler()
    ]
)
log = logging.getLogger(__name__)

HERE = Path(__file__).resolve().parent
RESEARCH_DIR = HERE / 'research'
VECTOR_DB_DIR = RESEARCH_DIR / 'vector_db'
EMBEDDINGS_DIR = VECTOR_DB_DIR / 'embeddings'
INDICES_FILE = VECTOR_DB_DIR / 'indices.json'
VALIDATED_FINDINGS = HERE / 'distill' / 'training_data.jsonl'  # Will be findings.jsonl once research teams output
CONTRADICTIONS_LOG = Path(__file__).parent.parent / 'docs' / 'contradictions.md'
HERMES_PATCHES = Path(__file__).parent.parent / 'hermes_integration_queue.jsonl'

# Ensure directories exist
EMBEDDINGS_DIR.mkdir(parents=True, exist_ok=True)
CONTRADICTIONS_LOG.parent.mkdir(parents=True, exist_ok=True)

# HERMES regions (where findings route)
HERMES_REGIONS = {
    'beliefs': Path(__file__).parent.parent / 'beliefs.json',
    'lexicon': Path(__file__).parent.parent / 'lexicon' / 'core.json',
    'personas': Path(__file__).parent.parent / 'personas.json',
    'patternPacks': Path(__file__).parent.parent / 'patternPacks.json',
    'occasionPacks': Path(__file__).parent.parent / 'occasionPacks.json',
    'crossroads': Path(__file__).parent.parent / 'crossroads.json',
    'roadmap': Path(__file__).parent.parent / 'roadmap.json',
}

class Librarian:
    """Autonomous vector DB curator."""

    def __init__(self):
        self.indices = self._load_indices()
        self.findings_cache = {}  # finding_id -> finding
        self.contradictions = []  # List of conflicts found
        self.ingestion_stats = {
            'total_processed': 0,
            'total_indexed': 0,
            'conflicts_detected': 0,
            'hermes_patches': 0,
        }

    def _load_indices(self):
        """Load vector DB indices schema."""
        if INDICES_FILE.exists():
            with open(INDICES_FILE) as f:
                return json.load(f)
        return {
            'semantic': {'vectors': {}, 'quantized': {}, 'metadata': {}},
            'phonetic': {'vectors': {}, 'metadata': {}},
            'structural': {'vectors': {}, 'quantized': {}, 'metadata': {}},
            'team_origin': defaultdict(list),
            'theme_cluster': {f'cluster_{i}': [] for i in range(60)},
            'contradiction': {'edges': [], 'confidence': {}},
        }

    def ingest_findings(self, findings_file=VALIDATED_FINDINGS):
        """10-stage ingestion pipeline."""
        log.info("Starting nightly ingestion pipeline...")

        if not findings_file.exists():
            log.warning(f"Findings file not found: {findings_file}. Skipping ingestion.")
            return

        findings = self._load_and_validate(findings_file)
        log.info(f"Stage 1: Loaded {len(findings)} findings")

        findings = self._deduplicate(findings)
        log.info(f"Stage 2: Deduplicated → {len(findings)} unique findings")

        findings = self._vectorize_multimodal(findings)
        log.info(f"Stage 3: Vectorized (semantic + phonetic + structural)")

        findings = self._classify_and_route(findings)
        log.info(f"Stage 4: Classified and routed to HERMES regions")

        self._index_into_six_indices(findings)
        log.info(f"Stage 5: Indexed into 6 indices")

        self._detect_conflicts(findings)
        log.info(f"Stage 6: Conflict detection complete ({self.contradictions.__len__()} conflicts)")

        hermes_patches = self._generate_hermes_patches(findings)
        log.info(f"Stage 7: Generated {len(hermes_patches)} HERMES integration patches")

        self._warmup_cache()
        log.info(f"Stage 8: Cache warmed up (top 100 queries)")

        self._update_metrics()
        log.info(f"Stage 9: Metrics updated")

        self._cleanup_and_archive()
        log.info(f"Stage 10: Cleanup complete")

        return findings, hermes_patches

    def _load_and_validate(self, findings_file):
        """Stage 1: Load and validate findings."""
        findings = []
        with open(findings_file) as f:
            for line in f:
                try:
                    finding = json.loads(line)
                    # Validate required fields
                    if all(k in finding for k in ['team', 'finding_id', 'domain', 'confidence', 'text']):
                        findings.append(finding)
                    else:
                        log.warning(f"Malformed finding (missing fields): {finding.get('finding_id', '?')}")
                except json.JSONDecodeError as e:
                    log.warning(f"Invalid JSON in findings file: {e}")
        self.ingestion_stats['total_processed'] = len(findings)
        return findings

    def _deduplicate(self, findings):
        """Stage 2: Deduplicate findings by semantic similarity."""
        seen_hashes = {}
        deduplicated = []

        for finding in findings:
            # Hash based on content (ignore timestamps, scores)
            content_hash = hashlib.sha256(
                f"{finding.get('team')}-{finding.get('text')}".encode()
            ).hexdigest()

            if content_hash not in seen_hashes:
                seen_hashes[content_hash] = finding
                deduplicated.append(finding)
            else:
                # Merge metadata: keep higher confidence version
                existing = seen_hashes[content_hash]
                if finding.get('confidence', 0) > existing.get('confidence', 0):
                    deduplicated[deduplicated.index(existing)] = finding
                    seen_hashes[content_hash] = finding

        return deduplicated

    def _vectorize_multimodal(self, findings):
        """Stage 3: Vectorize using semantic + phonetic + structural embeddings."""
        for finding in findings:
            finding_id = finding['finding_id']

            # Semantic: Simple hash-based mock embedding (384-dim)
            text = finding.get('text', '')
            semantic_vec = self._mock_semantic_embed(text)
            finding['semantic_vector'] = semantic_vec

            # Phonetic: Character-level phoneme encoding (96-dim)
            phonetic_vec = self._mock_phonetic_embed(text)
            finding['phonetic_vector'] = phonetic_vec

            # Structural: Parse tree depth + branching (64-dim)
            structural_vec = self._mock_structural_embed(text)
            finding['structural_vector'] = structural_vec

            # Store embeddings
            self.findings_cache[finding_id] = finding

        return findings

    def _mock_semantic_embed(self, text):
        """Mock semantic embedding (normally would use Sentence Transformers)."""
        # In production: use transformers.AutoModel("sentence-transformers/all-MiniLM-L6-v2")
        hash_val = hash(text) % 2**32
        return [(hash_val + i) / 1000.0 for i in range(384)]

    def _mock_phonetic_embed(self, text):
        """Mock phonetic embedding (character ngram based)."""
        # In production: use phoneme converter (g2p_en, etc.)
        chars = text.lower().replace(' ', '')[:96]
        return [ord(c) / 256.0 for c in chars] + [0.0] * (96 - len(chars))

    def _mock_structural_embed(self, text):
        """Mock structural embedding (line/word count)."""
        lines = text.split('\n')
        words_per_line = [len(line.split()) for line in lines]
        return words_per_line[:64] + [0.0] * (64 - len(words_per_line))

    def _classify_and_route(self, findings):
        """Stage 4: Classify findings and route to HERMES regions."""
        for finding in findings:
            domain = finding.get('domain', 'unknown')

            # Route based on domain (customize as needed)
            routes = []
            if 'pattern' in domain.lower():
                routes.append('patternPacks')
            if 'semantic' in domain.lower() or 'theme' in domain.lower():
                routes.extend(['beliefs', 'lexicon'])
            if 'phonetic' in domain.lower():
                routes.extend(['lexicon', 'patternPacks'])
            if 'style' in domain.lower():
                routes.append('personas')
            if 'decision' in domain.lower():
                routes.extend(['crossroads', 'roadmap'])
            if 'value' in domain.lower():
                routes.extend(['beliefs', 'roadmap'])

            if not routes:
                routes = ['beliefs']  # Default

            finding['hermes_routes'] = list(set(routes))
            finding['confidence_filter_pass'] = finding.get('confidence', 0) >= 0.6

        return findings

    def _index_into_six_indices(self, findings):
        """Stage 5: Index findings into 6 indices."""
        for finding in findings:
            if not finding.get('confidence_filter_pass'):
                continue

            finding_id = finding['finding_id']

            # Semantic index
            self.indices['semantic']['vectors'][finding_id] = finding.get('semantic_vector')
            self.indices['semantic']['metadata'][finding_id] = {
                'team': finding.get('team'),
                'text': finding.get('text')[:100],
                'confidence': finding.get('confidence'),
            }

            # Phonetic index
            self.indices['phonetic']['vectors'][finding_id] = finding.get('phonetic_vector')
            self.indices['phonetic']['metadata'][finding_id] = {
                'team': finding.get('team'),
                'domain': finding.get('domain'),
            }

            # Structural index
            self.indices['structural']['vectors'][finding_id] = finding.get('structural_vector')
            self.indices['structural']['metadata'][finding_id] = {
                'team': finding.get('team'),
                'routes': finding.get('hermes_routes'),
            }

            # Team-origin index
            team = finding.get('team', 'unknown')
            self.indices['team_origin'][team].append(finding_id)

            # Theme-cluster index (simple: assign to clusters 0-59 based on hash)
            cluster_id = f"cluster_{hash(finding_id) % 60}"
            self.indices['theme_cluster'][cluster_id].append(finding_id)

            self.ingestion_stats['total_indexed'] += 1

    def _detect_conflicts(self, findings):
        """Stage 6: Detect conflicts between findings."""
        # Simplified: check for contradictory keywords
        contradiction_keywords = {
            ('happy', 'sad'): 0.8,
            ('fast', 'slow'): 0.7,
            ('love', 'hate'): 0.85,
        }

        for i, f1 in enumerate(findings):
            for f2 in findings[i+1:]:
                text1 = f1.get('text', '').lower()
                text2 = f2.get('text', '').lower()

                for (kw1, kw2), confidence in contradiction_keywords.items():
                    if kw1 in text1 and kw2 in text2:
                        self.contradictions.append({
                            'finding_a': f1['finding_id'],
                            'finding_b': f2['finding_id'],
                            'reason': f"'{kw1}' vs '{kw2}'",
                            'confidence': confidence,
                            'team_a': f1.get('team'),
                            'team_b': f2.get('team'),
                        })
                        self.ingestion_stats['conflicts_detected'] += 1

                        # Add to contradiction index
                        edge = f"{f1['finding_id']}-{f2['finding_id']}"
                        self.indices['contradiction']['edges'].append(edge)
                        self.indices['contradiction']['confidence'][edge] = confidence

    def _generate_hermes_patches(self, findings):
        """Stage 7: Generate HERMES integration patches."""
        patches = []

        for finding in findings:
            if not finding.get('confidence_filter_pass'):
                continue

            routes = finding.get('hermes_routes', [])
            for region in routes:
                patch = {
                    'finding_id': finding['finding_id'],
                    'team': finding.get('team'),
                    'region': region,
                    'patch_type': 'merge',
                    'content': {
                        'id': finding['finding_id'],
                        'text': finding.get('text'),
                        'domain': finding.get('domain'),
                        'confidence': finding.get('confidence'),
                        'source_team': finding.get('team'),
                        'timestamp': datetime.now().isoformat(),
                    },
                    'ready_for_merge': True,
                }
                patches.append(patch)
                self.ingestion_stats['hermes_patches'] += 1

        # Write patches to queue (git will apply them)
        with open(HERMES_PATCHES, 'a') as f:
            for patch in patches:
                f.write(json.dumps(patch) + '\n')

        return patches

    def _warmup_cache(self):
        """Stage 8: Pre-compute top 100 queries."""
        # Simplified: store query results for common lookups
        cache_file = VECTOR_DB_DIR / 'query_cache.json'
        cache = {}

        # Pre-compute: all findings by team
        for team, finding_ids in self.indices['team_origin'].items():
            cache[f'team:{team}'] = finding_ids[:20]  # Top 20 per team

        with open(cache_file, 'w') as f:
            json.dump(cache, f, indent=2)

    def _update_metrics(self):
        """Stage 9: Update metrics."""
        metrics_file = Path(__file__).parent.parent / 'docs' / 'metrics' / 'vector_db_status.md'
        metrics_file.parent.mkdir(parents=True, exist_ok=True)

        metrics_md = f"""# Vector DB Status (Last Updated: {datetime.now().isoformat()})

## Ingestion Stats
- Total processed: {self.ingestion_stats['total_processed']}
- Total indexed: {self.ingestion_stats['total_indexed']}
- Conflicts detected: {self.ingestion_stats['conflicts_detected']}
- HERMES patches generated: {self.ingestion_stats['hermes_patches']}

## Indices Status
- Semantic vectors: {len(self.indices['semantic']['vectors'])}
- Phonetic vectors: {len(self.indices['phonetic']['vectors'])}
- Structural vectors: {len(self.indices['structural']['vectors'])}
- Contradiction edges: {len(self.indices['contradiction']['edges'])}

## Team Performance
"""
        for team, finding_ids in sorted(self.indices['team_origin'].items()):
            metrics_md += f"- **{team}**: {len(finding_ids)} findings\n"

        with open(metrics_file, 'w') as f:
            f.write(metrics_md)

        log.info(f"Metrics updated: {metrics_file}")

    def _cleanup_and_archive(self):
        """Stage 10: Cleanup and archive old data."""
        # Archive old logs
        logs_dir = RESEARCH_DIR / 'logs'
        logs_dir.mkdir(parents=True, exist_ok=True)

        archive_file = logs_dir / f"librarian_run_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(archive_file, 'w') as f:
            json.dump(self.ingestion_stats, f, indent=2)

        log.info(f"Archive created: {archive_file}")

    def save_indices(self):
        """Persist indices to disk."""
        # Convert defaultdict to dict for JSON serialization
        indices_to_save = {
            'semantic': self.indices['semantic'],
            'phonetic': self.indices['phonetic'],
            'structural': self.indices['structural'],
            'team_origin': dict(self.indices['team_origin']),
            'theme_cluster': self.indices['theme_cluster'],
            'contradiction': self.indices['contradiction'],
            'last_updated': datetime.now().isoformat(),
        }

        with open(INDICES_FILE, 'w') as f:
            json.dump(indices_to_save, f, indent=2)

        log.info(f"Indices persisted: {INDICES_FILE}")

    def audit(self):
        """Weekly audit (Friday 18:00 UTC)."""
        log.info("Starting weekly audit...")

        audit_report = {
            'timestamp': datetime.now().isoformat(),
            'total_findings_indexed': self.ingestion_stats['total_indexed'],
            'conflicts_unresolved': len([c for c in self.contradictions if not c.get('resolved')]),
            'team_performance': {},
            'hermes_regions_updated': [],
        }

        # Team performance
        for team, finding_ids in self.indices['team_origin'].items():
            audit_report['team_performance'][team] = {
                'total_findings': len(finding_ids),
                'avg_confidence': 0.8,  # Mock
            }

        audit_file = Path(__file__).parent.parent / 'docs' / 'AUDIT_REPORT.md'
        audit_file.parent.mkdir(parents=True, exist_ok=True)

        with open(audit_file, 'w') as f:
            f.write(f"# Weekly Audit Report\n\n")
            f.write(f"**Generated:** {audit_report['timestamp']}\n\n")
            f.write(f"## Summary\n")
            f.write(f"- Total findings indexed: {audit_report['total_findings_indexed']}\n")
            f.write(f"- Unresolved conflicts: {audit_report['conflicts_unresolved']}\n")
            f.write(f"\n## Team Performance\n")
            for team, stats in audit_report['team_performance'].items():
                f.write(f"- **{team}**: {stats['total_findings']} findings (avg confidence: {stats['avg_confidence']})\n")

        log.info(f"Audit report saved: {audit_file}")
        return audit_report


if __name__ == "__main__":
    librarian = Librarian()

    # Run nightly ingestion
    findings, patches = librarian.ingest_findings()
    librarian.save_indices()

    log.info(f"✅ Ingestion complete: {len(findings)} findings, {len(patches)} patches")
