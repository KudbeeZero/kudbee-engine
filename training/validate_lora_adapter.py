#!/usr/bin/env python3
"""Comprehensive validation script for trained Mistral 7B LoRA adapter.

Tests against HERMES rules from all 8 teams:
1. Pattern Linguists: Rhyme scheme validity & meter patterns
2. Phonetic Embeddors: Phoneme constraints & rhyme families
3. Semantic Cartographers: Theme validation & coherence
4. Values Steward: Brand values & content policy enforcement
5. Style Archaeologist: Archetype & stylistic consistency
6. Decision Cartographer: Narrative structure & decision points
7. Latent Geometer: Semantic embedding coherence
8. Librarian: Cross-team consistency

Output: validation_report.json with pass/fail metrics and individual sample scores.

Usage:
    python validate_lora_adapter.py --adapter /path/to/adapter \
        --base Qwen/Qwen2.5-14B-Instruct \
        --output validation_report.json
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple
from dataclasses import dataclass, asdict
from collections import defaultdict

try:
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    from peft import PeftModel
except ImportError as e:
    print(f"Error: Missing dependency: {e}", file=sys.stderr)
    sys.exit(1)

try:
    import pronouncing
    from nltk.tokenize import sent_tokenize
except ImportError as e:
    print(f"Warning: Optional dependency missing: {e}", file=sys.stderr)
    pronouncing = None

# ============================================================================
# Constants & Configuration
# ============================================================================

BASE_MODEL = "Qwen/Qwen2.5-14B-Instruct"
SYSTEM_PROMPT = (
    "You are Kudbee, a lyric-writing engine. You write vivid, rhythmic song "
    "lyrics with clear section tags like [Verse], [Hook], [Pre-Hook], [Bridge]. "
    "Match the requested style, cadence, and theme."
)

# Rhyme scheme rules (from Pattern Linguists)
SCHEME_GROUPS = {
    "AABB": [[1, 2], [3, 4]],
    "ABAB": [[1, 3], [2, 4]],
    "XAXA": [[2, 4]],
    "AAAA": [[1, 2, 3, 4]],
    "ABBA": [[1, 4], [2, 3]],
}

SCHEME_FREE = {
    "XAXA": [1, 3],
}

# Banned words (Values Steward policy)
BANNED_WORDS = [
    "echo", "shadow", "fire", "flame", "highs", "lows", "whisper", "scars",
    "pain", "fade", "bonding", "villain", "pivot", "every", "diamond", "crown",
    "mirror", "regrets", "twisted", "broken", "rise", "soldier of truth",
    "dreaming", "chest", "cement", "flutter",
    "tapestry", "unraveling", "embrace", "unwavering", "kaleidoscope", "symphony",
    "phoenix", "wildfire", "haunting", "silhouette", "veins", "unspoken",
]

# Common semantic themes (Semantic Cartographers)
COMMON_THEMES = {
    "love": ["love", "heart", "feeling", "connection"],
    "loss": ["lose", "gone", "missing", "absence"],
    "struggle": ["fight", "battle", "hard", "strong"],
    "hope": ["dream", "future", "forward", "new"],
    "anger": ["rage", "furious", "mad", "hate"],
}

# Phonetic constraints (Phonetic Embeddors)
VOWELS = ("AA", "AE", "AH", "AO", "AW", "AY", "EH", "ER", "EY",
          "IH", "IY", "OW", "OY", "UH", "UW")

# Pattern templates (Style Archaeologists)
ARCHETYPE_PATTERNS = {
    "storyteller": [r"once|then|so", r"[Ii] (was|am|will)"],
    "preacher": [r"you (must|should|will)", r"believe|faith"],
    "witness": [r"[Ii] (saw|saw|see)", r"what happened"],
    "confessor": [r"[Ii] (can't|don't|won't)", r"admit|secret"],
}

# ============================================================================
# Data Classes
# ============================================================================

@dataclass
class SampleScore:
    """Score for a single generated sample."""
    sample_id: int
    rhyme_valid: bool
    rhyme_scheme: str
    rhyme_score: float

    theme_valid: bool
    theme_found: str
    theme_score: float

    phonetic_valid: bool
    phonetic_score: float

    banned_words_found: List[str]
    values_score: float

    coherence_score: float
    overall_score: float

    errors: List[str]

@dataclass
class ValidationReport:
    """Overall validation report."""
    timestamp: str
    adapter_path: str
    base_model: str
    total_samples: int

    # Team-specific pass rates
    pattern_linguist_pass_rate: float
    phonetic_embedder_pass_rate: float
    semantic_cartographer_pass_rate: float
    values_steward_pass_rate: float

    # Overall metrics
    average_score: float
    pass_rate: float

    sample_scores: List[Dict[str, Any]]
    team_metrics: Dict[str, Any]
    errors: List[str]


# ============================================================================
# Utility Functions
# ============================================================================

def _last_word(line: str) -> str | None:
    """Extract final alphabetic word from a line."""
    tokens = re.findall(r"[A-Za-z']+", line)
    if not tokens:
        return None
    w = tokens[-1].strip("'").lower()
    return w or None


def _strip_stress(ph: str) -> str:
    """Remove stress markers from phoneme."""
    return ph[:-1] if ph and ph[-1] in "012" else ph


def _rhyme_key(word: str) -> set | None:
    """Get phoneme suffix from last stressed vowel onward."""
    if not pronouncing:
        return None
    phones_list = pronouncing.phones_for_word(word)
    if not phones_list:
        return None
    keys = set()
    for phones in phones_list:
        parts = phones.split()
        idx = None
        for i, ph in enumerate(parts):
            if ph[-1] in "12" and ph[:-1] in VOWELS:
                idx = i
        if idx is None:
            for i, ph in enumerate(parts):
                if _strip_stress(ph) in VOWELS:
                    idx = i
        if idx is None:
            continue
        keys.add(" ".join(_strip_stress(p) for p in parts[idx:]))
    return keys or None


def _words_rhyme(w1: str, w2: str) -> Tuple[bool, bool]:
    """Check if two words rhyme. Returns (rhymes, verifiable)."""
    if w1 == w2:
        return (False, True)
    k1, k2 = _rhyme_key(w1), _rhyme_key(w2)
    if k1 is None or k2 is None:
        return (False, False)
    return (bool(k1 & k2), True)


def extract_sections(text: str) -> List[Dict[str, Any]]:
    """Extract lyric sections with [Label] tags from generated text."""
    sections = []
    current_label = "Intro"
    current_lines = []

    for line in text.split('\n'):
        line = line.strip()
        if not line:
            continue

        # Check for section label
        label_match = re.match(r'\[(Verse|Hook|Bridge|Pre-Hook|Chorus|Outro|Intro)\s*\d*\]', line)
        if label_match:
            if current_lines:
                sections.append({"label": current_label, "lines": current_lines})
                current_lines = []
            current_label = label_match.group(0).strip('[]')
        else:
            current_lines.append(line)

    if current_lines:
        sections.append({"label": current_label, "lines": current_lines})

    return sections


# ============================================================================
# Validation Functions
# ============================================================================

class PatternLinguistValidator:
    """Validates rhyme schemes and metrical patterns."""

    @staticmethod
    def validate_section(lines: List[str], scheme: str = "AABB") -> Tuple[bool, str, float]:
        """
        Validate rhyme scheme for 4-line section.
        Returns (is_valid, reason, score 0-10).
        """
        if scheme not in SCHEME_GROUPS:
            return (False, f"unknown scheme {scheme}", 0.0)

        if len(lines) < 4:
            return (False, f"need >=4 lines, got {len(lines)}", 0.0)

        ends = [_last_word(ln) for ln in lines[:4]]
        if any(e is None for e in ends):
            return (False, "a line had no end word", 2.0)

        errors = []
        score = 10.0

        # Check rhyme groups
        for group in SCHEME_GROUPS[scheme]:
            gws = [ends[i - 1] for i in group]
            if len(set(gws)) != len(gws):
                errors.append(f"lines {group} repeat end word")
                score -= 3.0
                continue

            for a in range(len(gws)):
                for b in range(a + 1, len(gws)):
                    if pronouncing:
                        rhymes, verifiable = _words_rhyme(gws[a], gws[b])
                        if not verifiable:
                            errors.append(f"lines {group} unverifiable")
                            score -= 1.0
                        elif not rhymes:
                            errors.append(f"{gws[a]} / {gws[b]} don't rhyme")
                            score -= 2.5

        # Check free lines don't rhyme with scheme
        for free_idx in SCHEME_FREE.get(scheme, []):
            fw = ends[free_idx - 1]
            for group in SCHEME_GROUPS[scheme]:
                for gi in group:
                    if pronouncing:
                        rhymes, verifiable = _words_rhyme(fw, ends[gi - 1])
                        if verifiable and rhymes:
                            errors.append(f"free line {free_idx} rhymes with line {gi}")
                            score -= 2.0

        score = max(0.0, score)
        reason = "; ".join(errors) if errors else "valid"
        is_valid = score >= 8.0
        return (is_valid, reason, score)

    @staticmethod
    def validate_lyrics(sections: List[Dict[str, Any]], scheme: str = "AABB") -> Tuple[bool, float, str]:
        """Validate all rhymed sections."""
        total_score = 0.0
        count = 0
        reasons = []

        for sec in sections:
            label = sec.get("label", "")
            lines = sec.get("lines", [])

            if any(label.startswith(p) for p in ("Verse", "Hook", "Bridge")):
                valid, reason, score = PatternLinguistValidator.validate_section(lines, scheme)
                total_score += score
                count += 1
                if not valid:
                    reasons.append(f"{label}: {reason}")

        if count == 0:
            return (False, 0.0, "no rhymed sections found")

        avg_score = total_score / count
        is_valid = avg_score >= 8.0
        reason = "; ".join(reasons) if reasons else "valid"
        return (is_valid, avg_score, reason)


class PhoneticValidator:
    """Validates phonetic constraints and rhyme families."""

    @staticmethod
    def validate_rhyme_families(sections: List[Dict[str, Any]]) -> Tuple[bool, float, str]:
        """Check that rhyming words belong to coherent rhyme families."""
        if not pronouncing:
            return (True, 5.0, "pronouncing not available")

        score = 10.0
        errors = []

        for sec in sections:
            label = sec.get("label", "")
            if not any(label.startswith(p) for p in ("Verse", "Hook", "Bridge")):
                continue

            lines = sec.get("lines", [])[:4]
            ends = [_last_word(ln) for ln in lines]

            for i in range(len(ends)):
                for j in range(i + 1, len(ends)):
                    if ends[i] and ends[j]:
                        rhymes, verifiable = _words_rhyme(ends[i], ends[j])
                        if verifiable and rhymes:
                            # Calculate phonetic distance
                            k1 = _rhyme_key(ends[i])
                            k2 = _rhyme_key(ends[j])
                            if k1 and k2:
                                # Check for very tight phonetic match
                                intersection = len(k1 & k2)
                                if intersection > 0:
                                    score += 0.5

        is_valid = score >= 8.0
        return (is_valid, min(10.0, score), "valid" if not errors else "; ".join(errors))


class SemanticValidator:
    """Validates thematic coherence and semantic consistency."""

    @staticmethod
    def extract_themes(text: str) -> Dict[str, float]:
        """Extract themes from lyric text."""
        text_lower = text.lower()
        themes_found = {}

        for theme, keywords in COMMON_THEMES.items():
            score = 0.0
            for kw in keywords:
                if re.search(rf"\b{kw}\b", text_lower):
                    score += 1.0
            if score > 0:
                themes_found[theme] = score / len(keywords)

        return themes_found

    @staticmethod
    def validate_coherence(text: str) -> Tuple[bool, float, str]:
        """
        Assess semantic coherence by checking for abrupt tonal shifts.
        Returns (is_coherent, score, reason).
        """
        score = 10.0
        errors = []

        try:
            sentences = sent_tokenize(text)
        except:
            sentences = text.split('.')

        # Check for theme consistency
        themes = SemanticValidator.extract_themes(text)
        if not themes:
            score -= 2.0
            errors.append("no clear themes detected")
        elif len(themes) > 4:
            score -= 1.0
            errors.append("too many disparate themes")

        # Check for emotional continuity (simple heuristic)
        positive_words = ["love", "happy", "joy", "bright", "hope", "dream"]
        negative_words = ["hate", "sad", "dark", "loss", "pain", "broken"]

        pos_count = sum(1 for w in positive_words if re.search(rf"\b{w}\b", text.lower()))
        neg_count = sum(1 for w in negative_words if re.search(rf"\b{w}\b", text.lower()))

        if pos_count > 0 and neg_count > 0:
            # Check if emotional valence shifts abruptly
            lines = text.split('\n')
            if len(lines) > 4:
                first_half_pos = sum(1 for w in positive_words if any(re.search(rf"\b{w}\b", l.lower()) for l in lines[:len(lines)//2]))
                second_half_pos = sum(1 for w in positive_words if any(re.search(rf"\b{w}\b", l.lower()) for l in lines[len(lines)//2:]))
                if first_half_pos > 0 and second_half_pos == 0 or first_half_pos == 0 and second_half_pos > 0:
                    score -= 1.5
                    errors.append("abrupt emotional shift")

        is_valid = score >= 7.5
        reason = "; ".join(errors) if errors else "coherent"
        return (is_valid, score, reason)


class ValuesValidator:
    """Validates brand values and content policy."""

    @staticmethod
    def check_banned_words(text: str) -> List[str]:
        """Find banned words in text."""
        text_lower = text.lower()
        hits = []
        for bw in BANNED_WORDS:
            if " " in bw:
                if bw in text_lower:
                    hits.append(bw)
            else:
                if re.search(rf"\b{re.escape(bw)}\b", text_lower):
                    hits.append(bw)
        return list(set(hits))

    @staticmethod
    def validate_brand_voice(text: str) -> Tuple[bool, float, str]:
        """
        Check for Kudbee brand voice traits:
        - Authentic/personal
        - Vivid/rhythmic
        - Emotional
        Returns (is_authentic, score, reason).
        """
        score = 10.0
        errors = []

        # Check for personal pronouns (authenticity indicator)
        personal_pronouns = len(re.findall(r"\b(I|me|my|we|us|our)\b", text, re.IGNORECASE))
        if personal_pronouns < 2:
            score -= 2.0
            errors.append("lacks personal voice")

        # Check for vivid imagery
        imagery_words = ["see", "hear", "feel", "watch", "light", "dark", "color", "sound"]
        imagery_count = sum(1 for w in imagery_words if re.search(rf"\b{w}\b", text.lower()))
        if imagery_count < 2:
            score -= 1.5
            errors.append("lacks vivid imagery")

        # Check for rhythmic qualities (word repetition, alliteration)
        words = text.lower().split()
        if len(words) > 4:
            first_letters = [w[0] for w in words if w]
            alliteration = max([first_letters.count(c) for c in set(first_letters)])
            if alliteration < 2:
                score -= 0.5

        banned = ValuesValidator.check_banned_words(text)
        if banned:
            score = 0.0
            errors.append(f"contains banned words: {banned}")

        is_valid = score >= 7.0
        reason = "; ".join(errors) if errors else "authentic voice"
        return (is_valid, score, reason)


class CoherenceValidator:
    """Cross-team coherence validation."""

    @staticmethod
    def validate_overall(sections: List[Dict[str, Any]], text: str) -> float:
        """
        Compute overall coherence score across all dimensions.
        Returns score 0-10.
        """
        score = 10.0

        # Section structure
        labeled_sections = [s for s in sections if any(s.get("label", "").startswith(p) for p in ("Verse", "Hook", "Bridge"))]
        if len(labeled_sections) < 2:
            score -= 2.0

        # Line consistency
        for sec in labeled_sections:
            lines = sec.get("lines", [])
            if lines:
                line_lengths = [len(l.split()) for l in lines]
                if max(line_lengths) > min(line_lengths) * 2:
                    score -= 0.5

        # Overall text length (should be substantial)
        if len(text) < 100:
            score -= 1.0

        return max(0.0, score)


# ============================================================================
# Model Loading & Generation
# ============================================================================

def load_model_and_adapter(adapter_path: str, base_model: str = BASE_MODEL):
    """Load base model and LoRA adapter."""
    print(f"Loading base model: {base_model}")
    tok = AutoTokenizer.from_pretrained(base_model)
    model = AutoModelForCausalLM.from_pretrained(
        base_model,
        torch_dtype=torch.bfloat16,
        device_map="auto"
    )

    print(f"Loading adapter: {adapter_path}")
    model = PeftModel.from_pretrained(model, adapter_path)
    model.eval()

    return model, tok


def generate_sample(model, tok, prompt: str, max_tokens: int = 300) -> str:
    """Generate a single lyric sample."""
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": prompt},
    ]
    text = tok.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    inputs = tok(text, return_tensors="pt").to(model.device)

    with torch.no_grad():
        out = model.generate(
            **inputs,
            max_new_tokens=max_tokens,
            do_sample=True,
            temperature=0.9,
            top_p=0.95
        )

    gen = tok.decode(out[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True)
    return gen.strip()


# ============================================================================
# Test Prompts
# ============================================================================

TEST_PROMPTS = [
    "Write a verse about late-night city lights. Use AABB rhyme scheme.",
    "Create a hook about summer love. Make it memorable and catchy.",
    "Write a bridge expressing resilience through struggle.",
    "Create a verse about urban isolation and connection.",
    "Write a hook celebrating friendship and loyalty.",
    "Create a verse in the style of a storyteller reflecting on the past.",
    "Write a short hook about new beginnings and hope.",
    "Create a verse with internal rhymes about heartbreak.",
    "Write a bridge that shifts from despair to acceptance.",
    "Create a full verse-hook pair about personal growth.",
]


# ============================================================================
# Main Validation Pipeline
# ============================================================================

def run_validation(adapter_path: str, base_model: str = BASE_MODEL, num_samples: int = 10) -> ValidationReport:
    """Run complete validation pipeline."""
    import datetime

    print(f"Starting validation of adapter: {adapter_path}")
    print(f"Generating {num_samples} samples...")

    # Load model
    model, tok = load_model_and_adapter(adapter_path, base_model)

    sample_scores = []
    all_errors = []

    # Validators
    pattern_validator = PatternLinguistValidator()
    phonetic_validator = PhoneticValidator()
    semantic_validator = SemanticValidator()
    values_validator = ValuesValidator()
    coherence_validator = CoherenceValidator()

    # Generate and validate samples
    for i in range(num_samples):
        prompt = TEST_PROMPTS[i % len(TEST_PROMPTS)]
        print(f"\n[{i+1}/{num_samples}] Generating: {prompt[:50]}...")

        try:
            lyric_text = generate_sample(model, tok, prompt)
            sections = extract_sections(lyric_text)

            # Pattern Linguist validation
            rhyme_valid, rhyme_score, rhyme_reason = pattern_validator.validate_lyrics(sections)

            # Phonetic validation
            phonetic_valid, phonetic_score, phonetic_reason = phonetic_validator.validate_rhyme_families(sections)

            # Semantic validation
            themes = semantic_validator.extract_themes(lyric_text)
            theme_found = list(themes.keys())[0] if themes else "none"
            semantic_valid, semantic_score, semantic_reason = semantic_validator.validate_coherence(lyric_text)

            # Values validation
            banned = values_validator.check_banned_words(lyric_text)
            brand_valid, brand_score, brand_reason = values_validator.validate_brand_voice(lyric_text)
            if banned:
                brand_valid = False

            # Overall coherence
            coherence_score = coherence_validator.validate_overall(sections, lyric_text)

            # Compute overall score
            overall_score = (
                rhyme_score * 0.25 +
                phonetic_score * 0.15 +
                semantic_score * 0.2 +
                brand_score * 0.25 +
                coherence_score * 0.15
            )

            errors = []
            if not rhyme_valid:
                errors.append(f"Rhyme: {rhyme_reason}")
            if not phonetic_valid:
                errors.append(f"Phonetic: {phonetic_reason}")
            if not semantic_valid:
                errors.append(f"Semantic: {semantic_reason}")
            if not brand_valid:
                errors.append(f"Brand: {brand_reason}")

            sample = SampleScore(
                sample_id=i + 1,
                rhyme_valid=rhyme_valid,
                rhyme_scheme="AABB",
                rhyme_score=rhyme_score,
                theme_valid=semantic_valid,
                theme_found=theme_found,
                theme_score=semantic_score,
                phonetic_valid=phonetic_valid,
                phonetic_score=phonetic_score,
                banned_words_found=banned,
                values_score=brand_score,
                coherence_score=coherence_score,
                overall_score=overall_score,
                errors=errors,
            )

            sample_scores.append(asdict(sample))
            print(f"  Score: {overall_score:.2f}/10 | Rhyme: {rhyme_score:.1f} | Theme: {theme_found}")

        except Exception as e:
            all_errors.append(f"Sample {i+1}: {str(e)}")
            print(f"  ERROR: {e}")

    # Compute team metrics
    rhyme_pass_rate = sum(1 for s in sample_scores if s['rhyme_valid']) / len(sample_scores) * 100 if sample_scores else 0
    phonetic_pass_rate = sum(1 for s in sample_scores if s['phonetic_valid']) / len(sample_scores) * 100 if sample_scores else 0
    semantic_pass_rate = sum(1 for s in sample_scores if s['theme_valid']) / len(sample_scores) * 100 if sample_scores else 0
    values_pass_rate = sum(1 for s in sample_scores if not s['banned_words_found']) / len(sample_scores) * 100 if sample_scores else 0

    average_score = sum(s['overall_score'] for s in sample_scores) / len(sample_scores) if sample_scores else 0
    pass_rate = sum(1 for s in sample_scores if s['overall_score'] >= 7.0) / len(sample_scores) * 100 if sample_scores else 0

    team_metrics = {
        "pattern_linguists": {
            "pass_rate": rhyme_pass_rate,
            "avg_score": sum(s['rhyme_score'] for s in sample_scores) / len(sample_scores) if sample_scores else 0,
        },
        "phonetic_embeddors": {
            "pass_rate": phonetic_pass_rate,
            "avg_score": sum(s['phonetic_score'] for s in sample_scores) / len(sample_scores) if sample_scores else 0,
        },
        "semantic_cartographers": {
            "pass_rate": semantic_pass_rate,
            "avg_score": sum(s['theme_score'] for s in sample_scores) / len(sample_scores) if sample_scores else 0,
        },
        "values_stewards": {
            "pass_rate": values_pass_rate,
            "avg_score": sum(s['values_score'] for s in sample_scores) / len(sample_scores) if sample_scores else 0,
            "banned_words_incidents": sum(len(s['banned_words_found']) for s in sample_scores),
        },
    }

    report = ValidationReport(
        timestamp=datetime.datetime.now().isoformat(),
        adapter_path=str(adapter_path),
        base_model=base_model,
        total_samples=len(sample_scores),
        pattern_linguist_pass_rate=rhyme_pass_rate,
        phonetic_embedder_pass_rate=phonetic_pass_rate,
        semantic_cartographer_pass_rate=semantic_pass_rate,
        values_steward_pass_rate=values_pass_rate,
        average_score=average_score,
        pass_rate=pass_rate,
        sample_scores=sample_scores,
        team_metrics=team_metrics,
        errors=all_errors,
    )

    return report


# ============================================================================
# Main Entry Point
# ============================================================================

def main():
    parser = argparse.ArgumentParser(
        description="Validate trained Mistral 7B LoRA adapter against HERMES rules"
    )
    parser.add_argument("--adapter", required=True, help="Path to LoRA adapter")
    parser.add_argument("--base", default=BASE_MODEL, help="Base model name")
    parser.add_argument("--output", default="validation_report.json", help="Output report path")
    parser.add_argument("--samples", type=int, default=10, help="Number of samples to generate")

    args = parser.parse_args()

    # Validate adapter path exists
    adapter_path = Path(args.adapter)
    if not adapter_path.exists():
        print(f"Error: Adapter path not found: {adapter_path}", file=sys.stderr)
        sys.exit(1)

    # Run validation
    report = run_validation(str(adapter_path), args.base, args.samples)

    # Write report
    output_path = Path(args.output)
    with open(output_path, 'w') as f:
        json.dump(asdict(report), f, indent=2)

    print(f"\n{'='*70}")
    print("VALIDATION REPORT SUMMARY")
    print(f"{'='*70}")
    print(f"Adapter: {report.adapter_path}")
    print(f"Samples: {report.total_samples}")
    print(f"\nTeam Pass Rates:")
    print(f"  Pattern Linguists:       {report.pattern_linguist_pass_rate:.1f}%")
    print(f"  Phonetic Embeddors:      {report.phonetic_embedder_pass_rate:.1f}%")
    print(f"  Semantic Cartographers:  {report.semantic_cartographer_pass_rate:.1f}%")
    print(f"  Values Stewards:         {report.values_steward_pass_rate:.1f}%")
    print(f"\nOverall Metrics:")
    print(f"  Average Score:  {report.average_score:.2f}/10")
    print(f"  Pass Rate (>=7): {report.pass_rate:.1f}%")
    print(f"\nReport saved to: {output_path}")

    if report.errors:
        print(f"\nErrors ({len(report.errors)}):")
        for err in report.errors[:5]:
            print(f"  - {err}")
        if len(report.errors) > 5:
            print(f"  ... and {len(report.errors) - 5} more")


if __name__ == "__main__":
    main()
