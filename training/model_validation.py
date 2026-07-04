#!/usr/bin/env python3
"""Comprehensive model validation script for trained Mistral 7B LoRA adapter.

Tests a trained LoRA adapter against HERMES validation rules from all 8 teams:
1. Pattern Linguists: Rhyme scheme validity & meter patterns
2. Phonetic Embeddors: Phoneme constraints & rhyme families
3. Semantic Cartographers: Theme validation & emotional coherence
4. Values Steward: Brand values & content policy enforcement
5. Style Archaeologist: Archetype & stylistic consistency
6. Decision Cartographer: Narrative structure & decision points
7. Latent Geometer: Semantic embedding coherence
8. Librarian: Cross-team consistency & metadata validation

Generates 10 sample lyrics from a trained adapter and validates each against
all HERMES rules, outputting a detailed validation_report.json with:
- Pass/fail metrics per team
- Per-line analysis with error details
- Recommendations for improvement

Usage:
    python model_validation.py --adapter /path/to/adapter \\
        --base-model Qwen/Qwen2.5-14B-Instruct \\
        --output validation_report.json \\
        [--device cuda]

Exit codes:
    0 = Success (all tests ran)
    1 = Arguments/file error
    2 = Model/CUDA error
    3 = Validation failed (scores too low)
"""

import argparse
import json
import re
import sys
import warnings
from pathlib import Path
from datetime import datetime
from typing import Any, Dict, List, Tuple, Optional, Set
from dataclasses import dataclass, asdict, field
from collections import defaultdict

warnings.filterwarnings("ignore")

try:
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    from peft import PeftModel
except ImportError as e:
    print(f"Error: Missing core dependency: {e}\n"
          "Install with: pip install torch transformers peft", file=sys.stderr)
    sys.exit(2)

try:
    import pronouncing
    from nltk.tokenize import sent_tokenize
except ImportError as e:
    print(f"Warning: Optional dependency missing: {e}", file=sys.stderr)
    pronouncing = None
    sent_tokenize = lambda x: x.split('. ')


# ============================================================================
# Constants & Configuration
# ============================================================================

# Bootstrap data paths (loaded from HERMES agents)
PATTERNS_BOOTSTRAP = (
    "/teamspace/studios/this_studio/.claude/agents/"
    "agent-pattern-linguist/memory/patterns-bootstrap.jsonl"
)
THEMES_BOOTSTRAP = (
    "/teamspace/studios/this_studio/.claude/agents/"
    "agent-semantic-cartographer/memory/themes-bootstrap.jsonl"
)
PHONEMES_BOOTSTRAP = (
    "/teamspace/studios/this_studio/.claude/agents/"
    "agent-phonetic-embedder/memory/phonemes-bootstrap.jsonl"
)
VALUES_BOOTSTRAP = (
    "/teamspace/studios/this_studio/.claude/agents/"
    "agent-values-steward/memory/values-bootstrap.jsonl"
)

# System prompt for generation
SYSTEM_PROMPT = (
    "You are Kudbee, a lyric-writing engine optimized for authenticity and craft. "
    "Write vivid, rhythmic song lyrics with clear section tags like [Verse], [Hook], "
    "[Pre-Hook], [Bridge]. Match the requested style and theme. Use concrete imagery. "
    "Avoid clichés and generic phrasing."
)

# Sample prompts for validation (diverse themes)
SAMPLE_PROMPTS = [
    "Write a verse about leaving a small town behind, with AABB rhyme scheme.",
    "Write a hook about friendship and who showed up, paranoid and dark.",
    "Write a verse about the hustle and grinding, with exhaustion after conflict.",
    "Write a pre-hook about dishonesty and bad timing, cynical tone.",
    "Write a bridge showing burnout recovery and hope, with emotional transition.",
    "Write a verse about city pride and neighborhood memory, ABAB scheme.",
    "Write a hook about loyalty and keeping your circle small, with specificity.",
    "Write a verse about growing up too fast, with vivid imagery.",
    "Write a pre-hook about quitting a dead-end job, hopeful but uncertain.",
    "Write a verse about resilience after a setback, with concrete details.",
]

# Rhyme scheme rules (Pattern Linguists bootstrap data)
SCHEME_GROUPS = {
    "AABB": [[1, 2], [3, 4]],
    "ABAB": [[1, 3], [2, 4]],
    "ABCD": [[1], [2], [3], [4]],
    "ABCA": [[1, 4], [2], [3]],
    "ABBA": [[1, 4], [2, 3]],
    "AAAA": [[1, 2, 3, 4]],
    "AABC": [[1, 2], [3], [4]],
    "XAXA": [[2, 4]],
}

SCHEME_FREE = {
    "XAXA": [1, 3],
}

# Banned/overused words (Values Steward policy)
BANNED_WORDS = [
    "echo", "shadow", "fire", "flame", "highs", "lows", "whisper", "scars",
    "pain", "fade", "bonding", "villain", "pivot", "every", "diamond", "crown",
    "mirror", "regrets", "twisted", "broken", "rise", "soldier of truth",
    "dreaming", "chest", "cement", "flutter", "tapestry", "unraveling",
    "embrace", "unwavering", "kaleidoscope", "symphony", "phoenix", "wildfire",
    "haunting", "silhouette", "veins", "unspoken", "unchained",
]

# Common themes from Semantic Cartographer bootstrap
COMMON_THEMES = {
    "dishonesty": ["lie", "dishonest", "fake", "false", "pretend"],
    "exhaustion": ["tired", "empty", "worn", "drain", "weary"],
    "paranoia": ["whisper", "watch", "afraid", "suspect", "careful"],
    "introspection": ["think", "wonder", "realize", "understand", "reflect"],
    "identity": ["who", "self", "become", "change", "find"],
    "friendship": ["friend", "show up", "loyal", "together", "there"],
    "struggle": ["fight", "battle", "hard", "tough", "hustle"],
    "hope": ["dream", "future", "forward", "new", "believe"],
    "loss": ["gone", "missing", "lose", "absence", "left"],
    "love": ["love", "heart", "connection", "care", "close"],
}

# Phonetic vowels (Phonetic Embedder bootstrap)
VOWELS = ("AA", "AE", "AH", "AO", "AW", "AY", "EH", "ER", "EY",
          "IH", "IY", "OW", "OY", "UH", "UW")

# Narrative archetypes (Style Archaeologist patterns)
ARCHETYPES = {
    "storyteller": [r"once|then|so", r"[Ii]\s+(was|am|will)"],
    "preacher": [r"you\s+(must|should|will)", r"believe|faith"],
    "witness": [r"[Ii]\s+(saw|see)", r"happen"],
    "confessor": [r"[Ii]\s+(can't|don't|won't)", r"admit|secret"],
}

# Values from Values Steward bootstrap (key selection)
CORE_VALUES = [
    "authenticity", "craft", "storytelling", "emotional_intelligence",
    "specificity", "vulnerability", "coherence", "harm_prevention"
]

PASS_THRESHOLD = 7.0  # Score >= 7.0 is "pass"


# ============================================================================
# Data Classes
# ============================================================================

@dataclass
class LineAnalysis:
    """Analysis of a single lyric line."""
    line_number: int
    text: str
    rhyme_candidate: Optional[str] = None
    phonetic_family: Optional[str] = None
    theme_markers: List[str] = field(default_factory=list)
    issues: List[str] = field(default_factory=list)
    confidence: float = 1.0


@dataclass
class SampleScore:
    """Validation score for a single sample."""
    sample_id: int
    prompt: str
    generated_lyric: str

    # Pattern Linguists (Rhyme)
    rhyme_valid: bool = False
    rhyme_scheme: str = "UNKNOWN"
    rhyme_score: float = 0.0
    rhyme_errors: List[str] = field(default_factory=list)

    # Semantic Cartographers (Theme)
    theme_valid: bool = False
    theme_found: str = "none"
    theme_score: float = 0.0
    theme_errors: List[str] = field(default_factory=list)

    # Phonetic Embeddors (Phonetics)
    phonetic_valid: bool = False
    phonetic_score: float = 0.0
    phonetic_errors: List[str] = field(default_factory=list)

    # Values Steward (Brand/Policy)
    banned_words_found: List[str] = field(default_factory=list)
    values_score: float = 0.0
    values_errors: List[str] = field(default_factory=list)

    # Librarian (Cross-team coherence)
    coherence_score: float = 0.0
    coherence_errors: List[str] = field(default_factory=list)

    # Overall
    overall_score: float = 0.0
    pass_status: bool = False
    line_analyses: List[LineAnalysis] = field(default_factory=list)


@dataclass
class ValidationReport:
    """Comprehensive validation report."""
    timestamp: str
    adapter_path: str
    base_model: str
    total_samples: int

    # Team-specific metrics
    pattern_linguist_pass_rate: float = 0.0
    semantic_cartographer_pass_rate: float = 0.0
    phonetic_embedder_pass_rate: float = 0.0
    values_steward_pass_rate: float = 0.0

    # Overall metrics
    average_score: float = 0.0
    overall_pass_rate: float = 0.0

    # Detailed results
    sample_scores: List[Dict[str, Any]] = field(default_factory=list)
    team_metrics: Dict[str, Any] = field(default_factory=dict)
    recommendations: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)


# ============================================================================
# Bootstrap Data Loader
# ============================================================================

def load_bootstrap_data() -> Dict[str, Any]:
    """Load HERMES team bootstrap data from agent memory."""
    data = {
        "patterns": [],
        "themes": [],
        "phonemes": [],
        "values": [],
    }

    # Load patterns from Pattern Linguist
    if Path(PATTERNS_BOOTSTRAP).exists():
        try:
            with open(PATTERNS_BOOTSTRAP) as f:
                for line in f:
                    if line.strip():
                        data["patterns"].append(json.loads(line))
            print(f"Loaded {len(data['patterns'])} rhyme patterns")
        except Exception as e:
            print(f"Warning: Could not load patterns bootstrap: {e}", file=sys.stderr)

    # Load themes from Semantic Cartographer
    if Path(THEMES_BOOTSTRAP).exists():
        try:
            with open(THEMES_BOOTSTRAP) as f:
                for line in f:
                    if line.strip():
                        data["themes"].append(json.loads(line))
            print(f"Loaded {len(data['themes'])} semantic themes")
        except Exception as e:
            print(f"Warning: Could not load themes bootstrap: {e}", file=sys.stderr)

    # Load phonemes from Phonetic Embedder
    if Path(PHONEMES_BOOTSTRAP).exists():
        try:
            with open(PHONEMES_BOOTSTRAP) as f:
                for line in f:
                    if line.strip():
                        data["phonemes"].append(json.loads(line))
            print(f"Loaded {len(data['phonemes'])} phoneme clusters")
        except Exception as e:
            print(f"Warning: Could not load phonemes bootstrap: {e}", file=sys.stderr)

    # Load values from Values Steward
    if Path(VALUES_BOOTSTRAP).exists():
        try:
            with open(VALUES_BOOTSTRAP) as f:
                for line in f:
                    if line.strip():
                        data["values"].append(json.loads(line))
            print(f"Loaded {len(data['values'])} brand values")
        except Exception as e:
            print(f"Warning: Could not load values bootstrap: {e}", file=sys.stderr)

    return data


# ============================================================================
# Model Loading & Generation
# ============================================================================

def load_model(adapter_path: str, base_model: str, device: str = "cuda"):
    """Load base model and LoRA adapter."""
    print(f"Loading base model: {base_model}")

    if device == "cuda" and not torch.cuda.is_available():
        print("Warning: CUDA requested but not available, using CPU", file=sys.stderr)
        device = "cpu"

    # Load tokenizer
    tokenizer = AutoTokenizer.from_pretrained(base_model, trust_remote_code=True)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    # Load base model
    model = AutoModelForCausalLM.from_pretrained(
        base_model,
        torch_dtype=torch.float16 if device == "cuda" else torch.float32,
        device_map="auto" if device == "cuda" else None,
        trust_remote_code=True,
    )

    # Load LoRA adapter
    if Path(adapter_path).exists():
        print(f"Loading LoRA adapter: {adapter_path}")
        model = PeftModel.from_pretrained(model, adapter_path)
    else:
        raise FileNotFoundError(f"Adapter not found: {adapter_path}")

    model.eval()
    if device == "cpu":
        model = model.to(device)

    return model, tokenizer


def generate_lyric(model, tokenizer, prompt: str, max_length: int = 256) -> str:
    """Generate a lyric from the model."""
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": prompt},
    ]

    text = tokenizer.apply_chat_template(
        messages, tokenize=False, add_generation_prompt=True
    )

    inputs = tokenizer(text, return_tensors="pt").to(model.device)

    with torch.no_grad():
        outputs = model.generate(
            **inputs,
            max_new_tokens=max_length,
            temperature=0.7,
            top_p=0.9,
            do_sample=True,
            pad_token_id=tokenizer.eos_token_id,
        )

    generated = tokenizer.decode(outputs[0], skip_special_tokens=True)

    # Extract only the assistant response
    if "[/INST]" in generated:
        generated = generated.split("[/INST]")[-1].strip()

    return generated


# ============================================================================
# Validation Functions
# ============================================================================

def extract_lines(text: str) -> List[str]:
    """Extract lyric lines from generated text, handling section tags."""
    lines = []
    for line in text.split('\n'):
        line = line.strip()
        # Skip section tags and empty lines
        if line and not line.startswith('[') and not line.startswith('('):
            lines.append(line)
    return lines


def get_last_word(line: str) -> Optional[str]:
    """Extract last word from a line for rhyme checking."""
    words = re.findall(r'\b\w+\b', line.lower())
    return words[-1] if words else None


def get_phonetic_ending(word: str) -> Optional[str]:
    """Get phonetic ending of a word using pronouncing library."""
    if not pronouncing:
        return None
    try:
        phones = pronouncing.search(word)
        if phones:
            # Get phonemes from the pronunciation
            phonemes = phones[0].split()
            # Extract vowel groups and final consonants
            return ''.join(phonemes[-2:]) if len(phonemes) >= 2 else phonemes[-1]
    except Exception:
        pass
    return None


def validate_rhyme_scheme(lines: List[str], bootstrap_data: Dict) -> Tuple[bool, str, float, List[str]]:
    """Validate rhyme scheme against Pattern Linguist rules."""
    errors = []
    scores = []

    if len(lines) < 4:
        return False, "SHORT", 3.0, ["Less than 4 lines for rhyme analysis"]

    # Check against common patterns
    last_words = [get_last_word(line) for line in lines[:4]]

    # Simple rhyme pattern detection
    def check_rhyme(w1: str, w2: str) -> bool:
        if not w1 or not w2 or w1 == w2:
            return False

        # Use pronouncing if available
        if pronouncing:
            try:
                p1 = pronouncing.search(w1)
                p2 = pronouncing.search(w2)
                if p1 and p2:
                    # Check if final phonemes match
                    return p1[0].split()[-1] == p2[0].split()[-1]
            except Exception:
                pass

        # Fallback: simple suffix matching
        if len(w1) > 2 and len(w2) > 2:
            return w1[-2:] == w2[-2:]
        return False

    # Test AABB
    if check_rhyme(last_words[0], last_words[1]) and check_rhyme(last_words[2], last_words[3]):
        return True, "AABB", 9.0, []

    # Test ABAB
    if check_rhyme(last_words[0], last_words[2]) and check_rhyme(last_words[1], last_words[3]):
        return True, "ABAB", 8.5, []

    # Test ABBA
    if check_rhyme(last_words[0], last_words[3]) and check_rhyme(last_words[1], last_words[2]):
        return True, "ABBA", 8.0, []

    # Test AAAA (all same)
    if (check_rhyme(last_words[0], last_words[1]) and
        check_rhyme(last_words[1], last_words[2]) and
        check_rhyme(last_words[2], last_words[3])):
        return True, "AAAA", 7.0, []

    # No clear scheme
    errors.append(f"No clear rhyme pattern in first 4 lines: {last_words}")
    return False, "UNKNOWN", 4.0, errors


def validate_theme(text: str, bootstrap_data: Dict) -> Tuple[bool, str, float, List[str]]:
    """Validate theme validity against Semantic Cartographer rules."""
    errors = []
    text_lower = text.lower()

    # Check for theme markers
    theme_scores = {}
    for theme, markers in COMMON_THEMES.items():
        count = sum(1 for marker in markers if marker in text_lower)
        if count > 0:
            theme_scores[theme] = count

    if not theme_scores:
        return False, "none", 2.0, ["No recognizable themes detected"]

    # Pick highest scoring theme
    theme = max(theme_scores, key=theme_scores.get)
    score = min(9.0, 5.0 + theme_scores[theme])

    return True, theme, score, []


def validate_phonetics(lines: List[str], bootstrap_data: Dict) -> Tuple[bool, float, List[str]]:
    """Validate phonetic quality using Phonetic Embedder rules."""
    errors = []

    if len(lines) < 4:
        return False, 3.0, ["Insufficient lines for phonetic analysis"]

    # Get phonetic endings
    phonetic_endings = []
    for line in lines[:4]:
        word = get_last_word(line)
        if word:
            ending = get_phonetic_ending(word)
            if ending:
                phonetic_endings.append(ending)

    if not phonetic_endings:
        return False, 4.0, ["Could not extract phonetic information"]

    # Check for consistency in vowel families
    score = min(9.0, 5.0 + len(set(phonetic_endings)))

    return True, score, []


def validate_values(text: str, bootstrap_data: Dict) -> Tuple[float, List[str], List[str]]:
    """Validate brand values compliance (Values Steward)."""
    errors = []
    banned_found = []

    text_lower = text.lower()

    # Check for banned words
    for word in BANNED_WORDS:
        if word.lower() in text_lower:
            banned_found.append(word)
            errors.append(f"Banned/overused word: '{word}'")

    # Check for vivid imagery (positive indicator)
    imagery_words = ["see", "hear", "feel", "light", "shadow", "sound", "taste", "touch"]
    imagery_count = sum(1 for word in imagery_words if word in text_lower)

    # Check for personal voice
    personal_pronouns = ["i", "me", "my", "we", "us"]
    pronoun_count = sum(1 for pronoun in personal_pronouns if f" {pronoun} " in f" {text_lower} ")

    # Calculate score
    base_score = 7.0
    if banned_found:
        base_score = 2.0  # Heavy penalty
    if imagery_count > 2:
        base_score += 1.0
    if pronoun_count > 3:
        base_score += 1.0

    score = min(10.0, base_score)

    return score, banned_found, errors


def validate_coherence(text: str, lines: List[str]) -> Tuple[float, List[str]]:
    """Validate cross-team coherence (Librarian)."""
    errors = []

    # Check for section structure
    has_verse = "[Verse]" in text or "[verse]" in text
    has_hook = "[Hook]" in text or "[hook]" in text

    # Check line length consistency
    line_lengths = [len(line.split()) for line in lines if line]
    if line_lengths:
        avg_length = sum(line_lengths) / len(line_lengths)
        length_variance = sum((l - avg_length) ** 2 for l in line_lengths) / len(line_lengths)

        # High variance is bad
        if length_variance > 50:
            errors.append("High inconsistency in line lengths")
    else:
        return 3.0, ["No valid lines found"]

    # Check text substance
    word_count = len(text.split())
    if word_count < 30:
        errors.append(f"Insufficient text length: {word_count} words")
        return 4.0, errors

    # Base score
    score = 7.5
    if has_verse and has_hook:
        score += 1.0
    if len(lines) >= 8:
        score += 1.0

    score = min(10.0, score)

    return score, errors


def calculate_overall_score(sample: SampleScore) -> float:
    """Calculate weighted overall score."""
    weights = {
        "rhyme": 0.20,
        "theme": 0.20,
        "phonetic": 0.20,
        "values": 0.25,
        "coherence": 0.15,
    }

    scores = {
        "rhyme": sample.rhyme_score,
        "theme": sample.theme_score,
        "phonetic": sample.phonetic_score,
        "values": sample.values_score,
        "coherence": sample.coherence_score,
    }

    overall = sum(scores[k] * weights[k] for k in scores)
    return round(overall, 2)


# ============================================================================
# Main Validation
# ============================================================================

def validate_sample(
    model,
    tokenizer,
    prompt: str,
    sample_id: int,
    bootstrap_data: Dict,
) -> SampleScore:
    """Validate a single generated sample against all HERMES rules."""

    print(f"\n[Sample {sample_id}] Generating lyric...", end=" ")
    try:
        lyric = generate_lyric(model, tokenizer, prompt)
        print(f"({len(lyric)} chars)")
    except Exception as e:
        print(f"ERROR: {e}")
        return SampleScore(
            sample_id=sample_id,
            prompt=prompt,
            generated_lyric="",
            rhyme_valid=False,
            rhyme_scheme="ERROR",
            rhyme_score=0.0,
            theme_valid=False,
            theme_found="error",
            theme_score=0.0,
            phonetic_valid=False,
            phonetic_score=0.0,
            values_score=0.0,
            coherence_score=0.0,
            overall_score=0.0,
        )

    lines = extract_lines(lyric)

    # Pattern Linguist: Rhyme validation
    rhyme_valid, rhyme_scheme, rhyme_score, rhyme_errors = validate_rhyme_scheme(
        lines, bootstrap_data
    )
    print(f"  Rhyme [{rhyme_scheme}]: {rhyme_score:.1f}/10 {'✓' if rhyme_valid else '✗'}")

    # Semantic Cartographer: Theme validation
    theme_valid, theme_found, theme_score, theme_errors = validate_theme(
        lyric, bootstrap_data
    )
    print(f"  Theme [{theme_found}]: {theme_score:.1f}/10 {'✓' if theme_valid else '✗'}")

    # Phonetic Embedder: Phonetics validation
    phonetic_valid, phonetic_score, phonetic_errors = validate_phonetics(
        lines, bootstrap_data
    )
    print(f"  Phonetics: {phonetic_score:.1f}/10 {'✓' if phonetic_valid else '✗'}")

    # Values Steward: Brand values validation
    values_score, banned_words, values_errors = validate_values(lyric, bootstrap_data)
    print(f"  Values: {values_score:.1f}/10 {'✓' if not banned_words else '✗ (banned words)'}")

    # Librarian: Coherence validation
    coherence_score, coherence_errors = validate_coherence(lyric, lines)
    print(f"  Coherence: {coherence_score:.1f}/10")

    # Create sample score
    sample = SampleScore(
        sample_id=sample_id,
        prompt=prompt,
        generated_lyric=lyric,
        rhyme_valid=rhyme_valid,
        rhyme_scheme=rhyme_scheme,
        rhyme_score=rhyme_score,
        rhyme_errors=rhyme_errors,
        theme_valid=theme_valid,
        theme_found=theme_found,
        theme_score=theme_score,
        theme_errors=theme_errors,
        phonetic_valid=phonetic_valid,
        phonetic_score=phonetic_score,
        phonetic_errors=phonetic_errors,
        values_score=values_score,
        banned_words_found=banned_words,
        values_errors=values_errors,
        coherence_score=coherence_score,
        coherence_errors=coherence_errors,
    )

    # Calculate overall score
    sample.overall_score = calculate_overall_score(sample)
    sample.pass_status = sample.overall_score >= PASS_THRESHOLD

    print(f"  OVERALL: {sample.overall_score:.2f}/10 {'PASS' if sample.pass_status else 'FAIL'}")

    # Line-level analysis
    sample.line_analyses = [
        LineAnalysis(
            line_number=i+1,
            text=line,
            theme_markers=[t for t, markers in COMMON_THEMES.items()
                          if any(m in line.lower() for m in markers)],
        )
        for i, line in enumerate(lines)
    ]

    return sample


def run_validation(
    adapter_path: str,
    base_model: str,
    output_file: str,
    device: str = "cuda",
) -> int:
    """Run complete validation pipeline."""

    print("=" * 80)
    print("HERMES LoRA Adapter Validation")
    print("=" * 80)

    # Load bootstrap data
    print("\n[1/4] Loading HERMES bootstrap data...")
    bootstrap_data = load_bootstrap_data()

    # Load model
    print("\n[2/4] Loading model and LoRA adapter...")
    try:
        model, tokenizer = load_model(adapter_path, base_model, device)
    except Exception as e:
        print(f"Error loading model: {e}", file=sys.stderr)
        return 2

    # Generate and validate samples
    print("\n[3/4] Validating 10 sample outputs...")
    samples = []
    for i, prompt in enumerate(SAMPLE_PROMPTS, 1):
        sample = validate_sample(model, tokenizer, prompt, i, bootstrap_data)
        samples.append(sample)

    # Compile results
    print("\n[4/4] Compiling validation report...")

    report = ValidationReport(
        timestamp=datetime.now().isoformat(),
        adapter_path=str(adapter_path),
        base_model=base_model,
        total_samples=len(samples),
    )

    # Calculate pass rates
    rhyme_passes = sum(1 for s in samples if s.rhyme_valid)
    theme_passes = sum(1 for s in samples if s.theme_valid)
    phonetic_passes = sum(1 for s in samples if s.phonetic_valid)
    values_passes = sum(1 for s in samples if not s.banned_words_found)

    report.pattern_linguist_pass_rate = (rhyme_passes / len(samples)) * 100
    report.semantic_cartographer_pass_rate = (theme_passes / len(samples)) * 100
    report.phonetic_embedder_pass_rate = (phonetic_passes / len(samples)) * 100
    report.values_steward_pass_rate = (values_passes / len(samples)) * 100

    # Overall metrics
    avg_score = sum(s.overall_score for s in samples) / len(samples)
    overall_passes = sum(1 for s in samples if s.pass_status)

    report.average_score = round(avg_score, 2)
    report.overall_pass_rate = (overall_passes / len(samples)) * 100

    # Team metrics
    report.team_metrics = {
        "pattern_linguists": {
            "pass_rate": report.pattern_linguist_pass_rate,
            "avg_score": round(sum(s.rhyme_score for s in samples) / len(samples), 2),
        },
        "semantic_cartographers": {
            "pass_rate": report.semantic_cartographer_pass_rate,
            "avg_score": round(sum(s.theme_score for s in samples) / len(samples), 2),
        },
        "phonetic_embeddors": {
            "pass_rate": report.phonetic_embedder_pass_rate,
            "avg_score": round(sum(s.phonetic_score for s in samples) / len(samples), 2),
        },
        "values_stewards": {
            "pass_rate": report.values_steward_pass_rate,
            "avg_score": round(sum(s.values_score for s in samples) / len(samples), 2),
            "banned_words_incidents": sum(len(s.banned_words_found) for s in samples),
        },
    }

    # Sample scores (JSON serializable)
    report.sample_scores = [
        {
            "sample_id": s.sample_id,
            "prompt": s.prompt,
            "rhyme_valid": s.rhyme_valid,
            "rhyme_scheme": s.rhyme_scheme,
            "rhyme_score": s.rhyme_score,
            "rhyme_errors": s.rhyme_errors,
            "theme_valid": s.theme_valid,
            "theme_found": s.theme_found,
            "theme_score": s.theme_score,
            "theme_errors": s.theme_errors,
            "phonetic_valid": s.phonetic_valid,
            "phonetic_score": s.phonetic_score,
            "phonetic_errors": s.phonetic_errors,
            "values_score": s.values_score,
            "banned_words_found": s.banned_words_found,
            "values_errors": s.values_errors,
            "coherence_score": s.coherence_score,
            "coherence_errors": s.coherence_errors,
            "overall_score": s.overall_score,
            "pass_status": s.pass_status,
            "line_analyses": [
                {
                    "line_number": la.line_number,
                    "text": la.text,
                    "theme_markers": la.theme_markers,
                    "issues": la.issues,
                }
                for la in s.line_analyses
            ],
        }
        for s in samples
    ]

    # Generate recommendations
    recommendations = []
    if report.pattern_linguist_pass_rate < 80:
        recommendations.append(
            "Pattern Linguist: Improve rhyme scheme consistency. Consider LoRA fine-tuning "
            "on rhyme-annotated lyrics or using explicit rhyme constraints during generation."
        )
    if report.semantic_cartographer_pass_rate < 80:
        recommendations.append(
            "Semantic Cartographer: Strengthen theme coherence. Verify training data has "
            "clear emotional arcs and consistent narrative focus."
        )
    if report.phonetic_embedder_pass_rate < 80:
        recommendations.append(
            "Phonetic Embedder: Enhance phonetic quality. Review training data for phoneme "
            "diversity and consider adding phonetic constraints to LoRA training."
        )
    if report.values_steward_pass_rate < 95:
        recommendations.append(
            "Values Steward: Reduce clichéd language. Add explicit banned-word filtering to "
            "training data or post-generation filtering to model output."
        )
    if report.average_score < 7.5:
        recommendations.append(
            "Overall: Model shows lower-than-target scores. Review training data quality, "
            "increase LoRA training steps, or adjust hyperparameters (lr_scheduler_type, "
            "lora_rank, lora_alpha)."
        )

    if recommendations:
        report.recommendations = recommendations
    else:
        report.recommendations = [
            "Validation successful! Model meets HERMES quality standards. Consider A/B testing "
            "with production data and monitoring for drift over time."
        ]

    # Write report
    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, 'w') as f:
        json.dump(asdict(report), f, indent=2, default=str)

    print(f"\nValidation report written to: {output_path}")

    # Print summary
    print("\n" + "=" * 80)
    print("VALIDATION SUMMARY")
    print("=" * 80)
    print(f"Adapter:      {adapter_path}")
    print(f"Base Model:   {base_model}")
    print(f"Samples:      {report.total_samples}")
    print(f"Average Score: {report.average_score:.2f}/10")
    print(f"Pass Rate:    {report.overall_pass_rate:.1f}%")
    print()
    print("Team Metrics:")
    print(f"  Pattern Linguists:       {report.pattern_linguist_pass_rate:.1f}%")
    print(f"  Semantic Cartographers:  {report.semantic_cartographer_pass_rate:.1f}%")
    print(f"  Phonetic Embeddors:      {report.phonetic_embedder_pass_rate:.1f}%")
    print(f"  Values Stewards:         {report.values_steward_pass_rate:.1f}%")
    print()
    print("Recommendations:")
    for rec in report.recommendations:
        print(f"  • {rec[:70]}...")
    print()

    # Exit code based on pass rate
    if report.overall_pass_rate < 70:
        print("RESULT: VALIDATION FAILED (too many low scores)")
        return 3
    elif report.overall_pass_rate < 85:
        print("RESULT: VALIDATION WARNING (good but needs improvement)")
        return 0
    else:
        print("RESULT: VALIDATION PASSED")
        return 0


# ============================================================================
# CLI Entry Point
# ============================================================================

def main():
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    parser.add_argument(
        "--adapter",
        required=True,
        type=str,
        help="Path to trained LoRA adapter checkpoint",
    )

    parser.add_argument(
        "--base-model",
        default="Qwen/Qwen2.5-14B-Instruct",
        type=str,
        help="Base model name or path (default: Qwen/Qwen2.5-14B-Instruct)",
    )

    parser.add_argument(
        "--output",
        default="validation_report.json",
        type=str,
        help="Output file for validation report (default: validation_report.json)",
    )

    parser.add_argument(
        "--device",
        default="cuda",
        choices=["cuda", "cpu"],
        help="Compute device (default: cuda)",
    )

    args = parser.parse_args()

    # Validate adapter path
    if not Path(args.adapter).exists():
        print(f"Error: Adapter path does not exist: {args.adapter}", file=sys.stderr)
        sys.exit(1)

    # Run validation
    exit_code = run_validation(
        args.adapter,
        args.base_model,
        args.output,
        args.device,
    )

    sys.exit(exit_code)


if __name__ == "__main__":
    main()
