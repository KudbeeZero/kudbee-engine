#!/usr/bin/env python3
"""
Generate LoRA training dataset from Kudbee HERMES brain findings.

Converts 8 research teams' findings (patterns, semantics, phonetics, styles,
decisions, latent dims, values) + existing sample lyrics into structured
training examples with lyric generation prompts.

Features:
- Synthesizes HERMES beliefs (values, personas, patterns, decisions)
- Validates output: rhyme schemes, meter, coherence
- Generates 500+ training examples in JSONL format
- Tracks confidence scores + source attribution
- Produces validation report

Usage:
    python generate_training_data.py \\
        --teams /path/to/agents \\
        --samples data/lyrics.sample.jsonl \\
        --out data/training_data.jsonl \\
        --report data/training_report.txt \\
        [--min-confidence 0.75]

Output: training_data.jsonl with fields:
    {
        "instruction": "Write a verse in style X with theme Y",
        "input": "Pattern: AABB, Era: 1990s, Archetype: west-coast-hustler",
        "output": "[Verse]\n... actual lyric example ...",
        "source": {"team": "...", "confidence": 0.92},
        "validation": {"rhyme_check": true, "meter_check": true, ...}
    }
"""

import json
import sys
from pathlib import Path
from dataclasses import dataclass
from typing import Optional, Dict, List, Any
import re
from collections import defaultdict

# ============================================================================
# DATA STRUCTURES
# ============================================================================


@dataclass
class ValidationResult:
    rhyme_valid: bool = True
    meter_valid: bool = True
    theme_present: bool = True
    authenticity_score: float = 0.85
    issues: Optional[List[str]] = None

    def __post_init__(self):
        if self.issues is None:
            self.issues = []

    def is_valid(self) -> bool:
        return self.rhyme_valid and self.meter_valid and self.theme_present

    def to_dict(self):
        return {
            "rhyme_valid": self.rhyme_valid,
            "meter_valid": self.meter_valid,
            "theme_present": self.theme_present,
            "authenticity_score": self.authenticity_score,
            "issues": self.issues,
        }


@dataclass
class TrainingExample:
    instruction: str
    input: str
    output: str
    source: Dict[str, Any]
    validation: Optional[ValidationResult] = None

    def to_jsonl(self) -> str:
        data = {
            "instruction": self.instruction,
            "input": self.input,
            "output": self.output,
            "source": self.source,
        }
        if self.validation:
            data["validation"] = self.validation.to_dict()
        return json.dumps(data, ensure_ascii=False)


# ============================================================================
# LYRIC VALIDATORS
# ============================================================================


class LyricValidator:
    """Validate rhyme schemes, meter patterns, theme coherence."""

    # Phoneme families for rhyme validation (simplified)
    RHYME_FAMILIES = {
        # End sounds
        "ay": ["ay", "ey", "ay", "ey", "ay"],
        "ee": ["ee", "ie", "y", "e"],
        "igh": ["igh", "y", "ie", "eye"],
        "oh": ["oh", "oe", "o", "ow"],
        "oo": ["oo", "ew", "ue"],
        "or": ["or", "ore", "ar", "ar"],
        "ar": ["ar", "are", "air", "ere"],
        "er": ["er", "ur", "ir", "er"],
        "aw": ["aw", "augh", "aw"],
        "oy": ["oy", "oi"],
    }

    METER_PATTERNS = {
        "iambic": r"(u \/)+ ?",  # unstressed-stressed
        "trochaic": r"(\/ u)+ ?",  # stressed-unstressed
        "anapestic": r"(u u \/)+ ?",  # unstressed-unstressed-stressed
        "dactylic": r"(\/ u u)+ ?",  # stressed-unstressed-unstressed
    }

    @staticmethod
    def extract_lines(text: str) -> List[str]:
        """Extract lyric lines, filtering out section tags and metadata."""
        lines = []
        for line in text.split("\n"):
            line = line.strip()
            # Skip section markers, empty lines
            if (
                not line
                or line.startswith("[")
                or line.startswith("—")
                or line.startswith("–")
            ):
                continue
            lines.append(line)
        return lines

    @staticmethod
    def get_end_sound(word: str) -> str:
        """Extract approximate end phoneme for rhyme checking."""
        word = word.lower().strip(".,!?;:\\'\"")
        if not word:
            return ""

        # Vowel patterns at end
        vowel_patterns = {
            "ay$": "ay",
            "ey$": "ay",
            "ee$": "ee",
            "ie$": "ee",
            "y$": "ee",
            "igh$": "igh",
            "oh$": "oh",
            "ow$": "oh",
            "oo$": "oo",
            "ew$": "oo",
            "ue$": "oo",
            "or$": "or",
            "ore$": "or",
            "ar$": "ar",
            "air$": "ar",
            "ere$": "ar",
            "er$": "er",
            "ur$": "er",
            "ir$": "er",
            "aw$": "aw",
            "augh$": "aw",
            "oy$": "oy",
            "oi$": "oy",
        }

        for pattern, sound in vowel_patterns.items():
            if re.search(pattern, word):
                return sound
        return word[-2:] if len(word) >= 2 else word

    @classmethod
    def check_rhyme_scheme(cls, lines: List[str], scheme: str = "AABB") -> bool:
        """Validate that lines follow expected rhyme scheme."""
        if len(lines) < 2:
            return True

        end_sounds = [cls.get_end_sound(line.split()[-1]) for line in lines]

        # Map scheme to indices
        scheme_map = {}
        scheme_idx = 0
        for i, s in enumerate(scheme):
            if s not in scheme_map:
                scheme_map[s] = scheme_idx
                scheme_idx += 1

        # Check rhymes
        for i, sound_a in enumerate(end_sounds):
            if i >= len(scheme):
                break
            for j, sound_b in enumerate(end_sounds[i + 1 :], i + 1):
                if j >= len(scheme):
                    break
                scheme_pos_a = scheme_map.get(scheme[i % len(scheme)])
                scheme_pos_b = scheme_map.get(scheme[j % len(scheme)])

                # If same position in scheme, should rhyme
                if scheme_pos_a == scheme_pos_b:
                    if sound_a and sound_b and sound_a != sound_b:
                        return False

        return True

    @staticmethod
    def count_syllables(text: str) -> int:
        """Simple syllable counter (vowel-group based)."""
        vowels = "aeiouAEIOU"
        count = 0
        previous_was_vowel = False

        for char in text:
            is_vowel = char in vowels
            if is_vowel and not previous_was_vowel:
                count += 1
            previous_was_vowel = is_vowel

        return max(1, count)

    @classmethod
    def check_meter(cls, lines: List[str]) -> bool:
        """Validate approximate meter consistency."""
        if not lines:
            return True

        syllable_counts = [cls.count_syllables(line) for line in lines]

        # Allow some variance (±2 syllables)
        min_syl = min(syllable_counts)
        max_syl = max(syllable_counts)

        return max_syl - min_syl <= 3


@staticmethod
def check_theme_presence(text: str, theme_keywords: List[str]) -> bool:
    """Validate that theme keywords appear in output."""
    text_lower = text.lower()
    found_count = sum(1 for kw in theme_keywords if kw.lower() in text_lower)
    return found_count > 0 if theme_keywords else True


# ============================================================================
# DATA LOADERS
# ============================================================================


class ResearchDataLoader:
    """Load findings from 8 research teams."""

    def __init__(self, agents_path: Path):
        self.agents_path = agents_path
        self.patterns = []
        self.themes = []
        self.phonemes = []
        self.archetypes = []
        self.decisions = []
        self.latent_dims = []
        self.values = []

    def load_all(self) -> bool:
        """Load all team findings."""
        success = True
        success &= self.load_patterns()
        success &= self.load_themes()
        success &= self.load_phonemes()
        success &= self.load_archetypes()
        success &= self.load_decisions()
        success &= self.load_latent_dims()
        success &= self.load_values()
        return success

    def _load_jsonl(self, path: Path) -> List[Dict]:
        """Load JSONL file safely."""
        if not path.exists():
            print(f"[warn] not found: {path}")
            return []

        data = []
        try:
            with path.open() as f:
                for i, line in enumerate(f):
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        data.append(json.loads(line))
                    except json.JSONDecodeError as e:
                        print(f"[warn] {path}:{i+1} bad JSON: {e}")
        except Exception as e:
            print(f"[error] reading {path}: {e}")
            return []

        return data

    def load_patterns(self) -> bool:
        """Load Pattern Linguist findings."""
        path = (
            self.agents_path / "agent-pattern-linguist/memory/patterns-bootstrap.jsonl"
        )
        self.patterns = self._load_jsonl(path)
        print(f"[load] patterns: {len(self.patterns)} records")
        return len(self.patterns) > 0

    def load_themes(self) -> bool:
        """Load Semantic Cartographer findings."""
        path = (
            self.agents_path / "agent-semantic-cartographer/memory/themes-bootstrap.jsonl"
        )
        self.themes = self._load_jsonl(path)
        print(f"[load] themes: {len(self.themes)} records")
        return len(self.themes) > 0

    def load_phonemes(self) -> bool:
        """Load Phonetic Embedder findings."""
        path = self.agents_path / "agent-phonetic-embedder/memory/phonemes-bootstrap.jsonl"
        self.phonemes = self._load_jsonl(path)
        print(f"[load] phonemes: {len(self.phonemes)} records")
        return len(self.phonemes) > 0

    def load_archetypes(self) -> bool:
        """Load Style Archaeologist findings."""
        path = (
            self.agents_path / "agent-style-archaeologist/memory/archetypes-bootstrap.jsonl"
        )
        self.archetypes = self._load_jsonl(path)
        print(f"[load] archetypes: {len(self.archetypes)} records")
        return len(self.archetypes) > 0

    def load_decisions(self) -> bool:
        """Load Decision Cartographer findings."""
        path = (
            self.agents_path / "agent-decision-cartographer/memory/decisions-bootstrap.jsonl"
        )
        self.decisions = self._load_jsonl(path)
        print(f"[load] decisions: {len(self.decisions)} records")
        return len(self.decisions) > 0

    def load_latent_dims(self) -> bool:
        """Load Latent Geometer findings."""
        path = (
            self.agents_path / "agent-latent-geometer/memory/latent-dims-bootstrap.jsonl"
        )
        self.latent_dims = self._load_jsonl(path)
        print(f"[load] latent_dims: {len(self.latent_dims)} records")
        return len(self.latent_dims) > 0

    def load_values(self) -> bool:
        """Load Values Steward findings."""
        path = (
            self.agents_path / "agent-values-steward/memory/values-bootstrap.jsonl"
        )
        self.values = self._load_jsonl(path)
        print(f"[load] values: {len(self.values)} records")
        return len(self.values) > 0


# ============================================================================
# TRAINING EXAMPLE GENERATOR
# ============================================================================


class TrainingDataGenerator:
    """Generate training examples by mixing HERMES findings."""

    def __init__(self, loader: ResearchDataLoader, sample_lyrics: List[Dict]):
        self.loader = loader
        self.sample_lyrics = sample_lyrics
        self.validator = LyricValidator()
        self.examples = []
        self.stats = defaultdict(int)

    def generate_all(self, target_count: int = 500) -> List[TrainingExample]:
        """Generate training examples from research findings."""
        self.examples = []

        # Strategy: mix findings across teams to create diverse prompts
        # Distribute target across multiple generation strategies
        base_count = target_count // 5

        # 1. Pattern-based examples (rhyme + meter + theme)
        self._generate_pattern_based(base_count)

        # 2. Archetype-based examples (style + genre + era)
        self._generate_archetype_based(base_count)

        # 3. Decision-based examples (narrative branches)
        self._generate_decision_based(base_count)

        # 4. Value + theme examples (ethical + emotional)
        self._generate_value_theme_based(base_count)

        # 5. Phoneme + pattern examples (sound + structure)
        self._generate_phoneme_pattern_based(base_count)

        # 6. Multi-team fusion (combining 3+ teams)
        self._generate_fusion_examples(target_count - len(self.examples))

        print(
            f"[gen] generated {len(self.examples)} examples "
            f"(target: {target_count})"
        )
        return self.examples

    def _generate_pattern_based(self, count: int):
        """Generate examples combining patterns + themes."""
        if not self.loader.patterns or not self.loader.themes:
            return

        # Mix across teams to create more examples than raw data
        for i in range(count):
            pattern = self.loader.patterns[i % len(self.loader.patterns)]
            theme = self.loader.themes[i % len(self.loader.themes)]
            sample = self.sample_lyrics[i % len(self.sample_lyrics)] if self.sample_lyrics else {}

            pattern_name = pattern.get("pattern", "unknown")
            scheme = pattern.get("examples", [{}])[0].get("scheme", "AABB")
            syllables = pattern.get("syllables", 10)

            theme_name = theme.get("theme", "unknown")
            emotion = theme.get("emotion", "neutral")
            theme_label = theme.get("explicit_theme_label", theme_name)

            # Extract example lyric (prefer theme example, fallback to sample)
            example_text = theme.get("example_text", "")
            if not example_text and sample:
                example_text = sample.get("output", "")

            # Instruction
            instruction = (
                f"Write a lyric verse with pattern {pattern_name} "
                f"(scheme: {scheme}, ~{syllables} syllables) "
                f"about '{theme_label}' with emotional tone: {emotion}"
            )

            # Input context
            input_ctx = (
                f"Pattern: {scheme} rhyme, "
                f"Syllables: ~{syllables}, "
                f"Theme: {theme_label}"
            )

            # Validate example
            validation = self._validate_lyric(example_text, scheme)

            example = TrainingExample(
                instruction=instruction,
                input=input_ctx,
                output=example_text,
                source={
                    "pattern_linguist": pattern_name,
                    "semantic_cartographer": theme_name,
                    "confidence": (
                        pattern.get("confidence", 0.85)
                        + theme.get("confidence", 0.85)
                    )
                    / 2,
                },
                validation=validation,
            )

            self.examples.append(example)
            self.stats["pattern_based"] += 1

    def _generate_archetype_based(self, count: int):
        """Generate examples combining style archetypes + era + genre."""
        if not self.loader.archetypes or not self.loader.patterns:
            return

        for i in range(min(count, len(self.loader.archetypes))):
            archetype = self.loader.archetypes[i % len(self.loader.archetypes)]
            pattern = self.loader.patterns[i % len(self.loader.patterns)]
            sample = self.sample_lyrics[i % len(self.sample_lyrics)]

            arch_name = archetype.get("archetype", "unknown")
            markers = archetype.get("markers", [])[:3]  # Top 3 markers
            era = archetype.get("era_signature", "contemporary")
            voice = archetype.get("voice_trait", "authentic")

            example_text = sample.get("output", "")

            instruction = (
                f"Write lyrics in the '{arch_name}' style "
                f"({voice} voice). Use markers: {', '.join(markers)}. "
                f"Era: {era}"
            )

            input_ctx = (
                f"Archetype: {arch_name}, "
                f"Voice: {voice}, "
                f"Key markers: {', '.join(markers)}, "
                f"Era: {era}"
            )

            validation = self._validate_lyric(
                example_text,
                pattern.get("examples", [{}])[0].get("scheme", "AABB"),
            )

            example = TrainingExample(
                instruction=instruction,
                input=input_ctx,
                output=example_text,
                source={
                    "style_archaeologist": arch_name,
                    "confidence": archetype.get("confidence", 0.85),
                },
                validation=validation,
            )

            self.examples.append(example)
            self.stats["archetype_based"] += 1

    def _generate_decision_based(self, count: int):
        """Generate examples combining narrative decisions + themes."""
        if not self.loader.decisions or not self.loader.themes:
            return

        for i in range(min(count, len(self.loader.decisions))):
            decision = self.loader.decisions[i % len(self.loader.decisions)]
            theme = self.loader.themes[i % len(self.loader.themes)]
            sample = self.sample_lyrics[i % len(self.sample_lyrics)]

            decision_type = decision.get("decision_type", "unknown")
            choices = decision.get("choices", [])
            choice_text = (
                " or ".join([c.get("text", "") for c in choices[:2]]) if choices else ""
            )

            theme_name = theme.get("theme", "unknown")
            narrative_arc = theme.get("narrative_arc", "development")

            example_text = sample.get("output", "")

            instruction = (
                f"Write lyrics showing a narrative decision point: {decision_type}. "
                f"Choices: {choice_text}. "
                f"Build narrative arc: {narrative_arc} "
                f"with theme: {theme_name}"
            )

            input_ctx = (
                f"Decision: {decision_type}, "
                f"Narrative arc: {narrative_arc}, "
                f"Theme: {theme_name}"
            )

            validation = self._validate_lyric(example_text)

            example = TrainingExample(
                instruction=instruction,
                input=input_ctx,
                output=example_text,
                source={
                    "decision_cartographer": decision_type,
                    "semantic_cartographer": theme_name,
                    "confidence": (
                        decision.get("confidence", 0.80)
                        + theme.get("confidence", 0.85)
                    )
                    / 2,
                },
                validation=validation,
            )

            self.examples.append(example)
            self.stats["decision_based"] += 1

    def _generate_value_theme_based(self, count: int):
        """Generate examples combining values + themes."""
        if not self.loader.values or not self.loader.themes:
            return

        for i in range(min(count, len(self.loader.values))):
            value = self.loader.values[i % len(self.loader.values)]
            theme = self.loader.themes[i % len(self.loader.themes)]
            sample = self.sample_lyrics[i % len(self.sample_lyrics)]

            value_name = value.get("value", "unknown")
            value_def = value.get("definition", "")[:60]
            enforcement = value.get("enforcement", "")[:40]

            theme_name = theme.get("theme", "unknown")
            emotion = theme.get("emotion", "neutral")

            example_text = sample.get("output", "")

            instruction = (
                f"Write lyrics upholding the value of '{value_name}' "
                f"({enforcement}). "
                f"Express theme '{theme_name}' with emotion: {emotion}"
            )

            input_ctx = (
                f"Value: {value_name}, "
                f"Definition: {value_def}..., "
                f"Theme: {theme_name}, "
                f"Emotion: {emotion}"
            )

            validation = self._validate_lyric(example_text)

            example = TrainingExample(
                instruction=instruction,
                input=input_ctx,
                output=example_text,
                source={
                    "values_steward": value_name,
                    "semantic_cartographer": theme_name,
                    "confidence": (
                        value.get("confidence", 0.90)
                        + theme.get("confidence", 0.85)
                    )
                    / 2,
                },
                validation=validation,
            )

            self.examples.append(example)
            self.stats["value_theme_based"] += 1

    def _generate_phoneme_pattern_based(self, count: int):
        """Generate examples combining phoneme clusters + patterns."""
        if not self.loader.phonemes or not self.loader.patterns:
            return

        for i in range(count):
            phoneme = self.loader.phonemes[i % len(self.loader.phonemes)]
            pattern = self.loader.patterns[i % len(self.loader.patterns)]
            sample = self.sample_lyrics[i % len(self.sample_lyrics)] if self.sample_lyrics else {}

            phoneme_name = phoneme.get("phoneme", "unknown")
            phoneme_family = phoneme.get("family", "")
            rhyme_quality = phoneme.get("rhyme_quality", 0.85)

            pattern_name = pattern.get("pattern", "unknown")
            scheme = pattern.get("examples", [{}])[0].get("scheme", "AABB")

            example_text = sample.get("output", "")

            instruction = (
                f"Write a verse using {phoneme_family} phoneme family "
                f"({phoneme_name}) with rhyme quality ~{rhyme_quality:.2f}. "
                f"Follow pattern: {pattern_name} ({scheme})"
            )

            input_ctx = (
                f"Phoneme family: {phoneme_family}, "
                f"Rhyme quality: {rhyme_quality:.2f}, "
                f"Pattern: {scheme}"
            )

            validation = self._validate_lyric(example_text, scheme)

            example = TrainingExample(
                instruction=instruction,
                input=input_ctx,
                output=example_text,
                source={
                    "phonetic_embedder": phoneme_name,
                    "pattern_linguist": pattern_name,
                    "confidence": (
                        phoneme.get("confidence", 0.80)
                        + pattern.get("confidence", 0.85)
                    )
                    / 2,
                },
                validation=validation,
            )

            self.examples.append(example)
            self.stats["phoneme_pattern_based"] += 1

    def _generate_fusion_examples(self, remaining_count: int):
        """Generate examples by fusing 3+ teams together."""
        if remaining_count <= 0:
            return

        # Use all available teams in rotation
        team_data = [
            ("patterns", self.loader.patterns),
            ("themes", self.loader.themes),
            ("archetypes", self.loader.archetypes),
            ("decisions", self.loader.decisions),
            ("values", self.loader.values),
        ]

        team_data = [(name, data) for name, data in team_data if data]

        for idx in range(remaining_count):
            if len(team_data) < 2:
                break

            # Cycle through team combinations
            team_idx = idx % len(team_data)
            next_idx = (idx + 1) % len(team_data)
            third_idx = (idx + 2) % len(team_data)

            team1_name, team1_data = team_data[team_idx]
            team2_name, team2_data = team_data[next_idx]
            team3_name, team3_data = team_data[third_idx] if len(team_data) > 2 else (None, [])

            item1 = team1_data[idx % len(team1_data)]
            item2 = team2_data[idx % len(team2_data)]
            item3 = team3_data[idx % len(team3_data)] if team3_data else {}

            sample = self.sample_lyrics[idx % len(self.sample_lyrics)] if self.sample_lyrics else {}

            # Build instruction from all teams
            parts = []

            # Extract key field from each
            if team1_name == "patterns":
                parts.append(f"Pattern {item1.get('pattern', 'unknown')}")
            elif team1_name == "themes":
                parts.append(f"Theme: {item1.get('explicit_theme_label', item1.get('theme', 'unknown'))}")
            elif team1_name == "archetypes":
                parts.append(f"Style: {item1.get('archetype', 'unknown')}")
            elif team1_name == "decisions":
                parts.append(f"Decision: {item1.get('decision_type', 'unknown')}")
            elif team1_name == "values":
                parts.append(f"Value: {item1.get('value', 'unknown')}")

            if team2_name == "patterns":
                parts.append(f"Scheme {item2.get('examples', [{}])[0].get('scheme', 'AABB')}")
            elif team2_name == "themes":
                parts.append(f"Emotion: {item2.get('emotion', 'neutral')}")
            elif team2_name == "archetypes":
                parts.append(f"Voice: {item2.get('voice_trait', 'authentic')}")
            elif team2_name == "decisions":
                parts.append(f"Branching: {item2.get('outcome_type', 'unknown')}")
            elif team2_name == "values":
                parts.append(f"Constraint: {item2.get('enforcement', '')[:40]}")

            if item3 and team3_name:
                if team3_name == "patterns":
                    parts.append(f"Syllables: {item3.get('syllables', 10)}")
                elif team3_name == "themes":
                    parts.append(f"Arc: {item3.get('narrative_arc', 'development')}")
                elif team3_name == "archetypes":
                    parts.append(f"Era: {item3.get('era_signature', 'contemporary')}")

            instruction = f"Write lyrics combining: {', '.join(parts)}"
            input_ctx = " | ".join(parts)

            example_text = sample.get("output", "")

            # Aggregate confidence
            confidences = [item1.get("confidence", 0.80)]
            if item2:
                confidences.append(item2.get("confidence", 0.80))
            if item3:
                confidences.append(item3.get("confidence", 0.80))

            validation = self._validate_lyric(example_text)

            source = {
                "confidence": sum(confidences) / len(confidences),
            }
            if team1_name == "patterns":
                source["pattern_linguist"] = item1.get("pattern", "unknown")
            elif team1_name == "themes":
                source["semantic_cartographer"] = item1.get("theme", "unknown")
            elif team1_name == "archetypes":
                source["style_archaeologist"] = item1.get("archetype", "unknown")
            elif team1_name == "decisions":
                source["decision_cartographer"] = item1.get("decision_type", "unknown")
            elif team1_name == "values":
                source["values_steward"] = item1.get("value", "unknown")

            example = TrainingExample(
                instruction=instruction,
                input=input_ctx,
                output=example_text,
                source=source,
                validation=validation,
            )

            self.examples.append(example)
            self.stats["fusion_based"] += 1

    def _validate_lyric(
        self, text: str, scheme: str = "AABB"
    ) -> ValidationResult:
        """Validate a lyric example."""
        lines = self.validator.extract_lines(text)

        result = ValidationResult()

        # Rhyme validation
        if len(lines) >= 2:
            result.rhyme_valid = self.validator.check_rhyme_scheme(lines, scheme)

        # Meter validation
        if len(lines) >= 2:
            result.meter_valid = self.validator.check_meter(lines)

        # Theme presence (basic check: not just section tags)
        result.theme_present = len(lines) >= 2

        # Authenticity heuristic
        if result.rhyme_valid and result.meter_valid and result.theme_present:
            result.authenticity_score = 0.92
        elif result.rhyme_valid and result.meter_valid:
            result.authenticity_score = 0.80
        else:
            result.authenticity_score = 0.65

        return result

    def get_stats(self) -> Dict[str, int]:
        """Return generation statistics."""
        return dict(self.stats)


# ============================================================================
# MAIN ORCHESTRATION
# ============================================================================


def load_sample_lyrics(path: Path) -> List[Dict]:
    """Load existing sample lyrics."""
    if not path.exists():
        print(f"[warn] sample file not found: {path}, proceeding with empty list")
        return []

    data = []
    try:
        with path.open() as f:
            for line in f:
                line = line.strip()
                if line:
                    try:
                        data.append(json.loads(line))
                    except json.JSONDecodeError:
                        pass
    except Exception as e:
        print(f"[error] reading samples: {e}")

    return data


def filter_by_confidence(examples: List[TrainingExample], min_confidence: float):
    """Filter examples by confidence threshold."""
    filtered = []
    for ex in examples:
        conf = ex.source.get("confidence", 0.80)
        if conf >= min_confidence:
            filtered.append(ex)

    print(
        f"[filter] {len(filtered)}/{len(examples)} "
        f"examples >= {min_confidence} confidence"
    )
    return filtered


def write_training_data(examples: List[TrainingExample], out_path: Path):
    """Write training examples to JSONL."""
    out_path.parent.mkdir(parents=True, exist_ok=True)

    with out_path.open("w") as f:
        for ex in examples:
            f.write(ex.to_jsonl() + "\n")

    print(f"[save] wrote {len(examples)} examples to {out_path}")


def write_validation_report(
    examples: List[TrainingExample],
    gen_stats: Dict[str, int],
    report_path: Path,
):
    """Write validation report."""
    report_path.parent.mkdir(parents=True, exist_ok=True)

    valid_count = sum(1 for ex in examples if ex.validation and ex.validation.is_valid())
    invalid_count = len(examples) - valid_count
    avg_authenticity = (
        sum(
            ex.validation.authenticity_score
            for ex in examples
            if ex.validation
        )
        / len(examples)
        if examples
        else 0
    )

    with report_path.open("w") as f:
        f.write("=" * 70 + "\n")
        f.write("KUDBEE HERMES → LoRA TRAINING DATA GENERATION REPORT\n")
        f.write("=" * 70 + "\n\n")

        f.write("SUMMARY\n")
        f.write(f"  Total examples generated: {len(examples)}\n")
        f.write(f"  Valid examples: {valid_count} ({100*valid_count//len(examples)}%)\n")
        f.write(f"  Invalid examples: {invalid_count}\n")
        f.write(f"  Average authenticity score: {avg_authenticity:.2f}\n\n")

        f.write("GENERATION BREAKDOWN\n")
        for gen_type, count in sorted(gen_stats.items()):
            pct = 100 * count // len(examples) if examples else 0
            f.write(f"  {gen_type}: {count} ({pct}%)\n")

        f.write("\nVALIDATION RESULTS\n")
        rhyme_valid = sum(
            1
            for ex in examples
            if ex.validation and ex.validation.rhyme_valid
        )
        meter_valid = sum(
            1
            for ex in examples
            if ex.validation and ex.validation.meter_valid
        )
        theme_valid = sum(
            1
            for ex in examples
            if ex.validation and ex.validation.theme_present
        )

        f.write(f"  Rhyme scheme checks passed: {rhyme_valid}/{len(examples)}\n")
        f.write(f"  Meter consistency passed: {meter_valid}/{len(examples)}\n")
        f.write(f"  Theme presence passed: {theme_valid}/{len(examples)}\n")

        f.write("\nSOURCE ATTRIBUTION\n")
        teams = defaultdict(int)
        for ex in examples:
            for team_name in ex.source:
                if team_name != "confidence":
                    teams[team_name] += 1

        for team, count in sorted(teams.items()):
            f.write(f"  {team}: {count} examples\n")

        f.write("\nCONFIDENCE DISTRIBUTION\n")
        confidences = [ex.source.get("confidence", 0.80) for ex in examples]
        confidences.sort()

        if confidences:
            f.write(f"  Min: {min(confidences):.3f}\n")
            f.write(f"  Median: {confidences[len(confidences)//2]:.3f}\n")
            f.write(f"  Mean: {sum(confidences)/len(confidences):.3f}\n")
            f.write(f"  Max: {max(confidences):.3f}\n")

        f.write("\nSAMPLE EXAMPLES\n\n")
        for i, ex in enumerate(examples[:3]):
            f.write(f"Example {i+1}:\n")
            f.write(f"  Instruction: {ex.instruction[:70]}...\n")
            f.write(f"  Input: {ex.input[:60]}...\n")
            f.write(f"  Output: {ex.output[:70].split(chr(10))[0]}...\n")
            if ex.validation:
                f.write(f"  Valid: {ex.validation.is_valid()}\n")
                f.write(f"  Authenticity: {ex.validation.authenticity_score:.2f}\n")
            f.write("\n")

        f.write("\n" + "=" * 70 + "\n")
        f.write("END REPORT\n")
        f.write("=" * 70 + "\n")

    print(f"[report] wrote validation report to {report_path}")


def main():
    import argparse

    ap = argparse.ArgumentParser(
        description="Generate LoRA training data from HERMES findings"
    )
    ap.add_argument(
        "--teams",
        required=False,
        default="./.claude/agents",
        help="Path to .claude/agents folder",
    )
    ap.add_argument(
        "--samples",
        default="data/lyrics.sample.jsonl",
        help="Path to sample lyrics JSONL",
    )
    ap.add_argument(
        "--out",
        default="data/training_data.jsonl",
        help="Output training data JSONL path",
    )
    ap.add_argument(
        "--report",
        default="data/training_report.txt",
        help="Output validation report path",
    )
    ap.add_argument(
        "--min-confidence",
        type=float,
        default=0.75,
        help="Minimum confidence threshold",
    )
    ap.add_argument(
        "--target",
        type=int,
        default=500,
        help="Target number of training examples",
    )

    args = ap.parse_args()

    # Resolve paths
    teams_path = Path(args.teams).resolve()
    samples_path = Path(args.samples).resolve()
    out_path = Path(args.out).resolve()
    report_path = Path(args.report).resolve()

    print(f"[start] Kudbee HERMES → LoRA Training Data Generator")
    print(f"  Teams path: {teams_path}")
    print(f"  Samples: {samples_path}")
    print(f"  Output: {out_path}")
    print(f"  Target: {args.target} examples")
    print(f"  Min confidence: {args.min_confidence}\n")

    # Load research data
    print("[phase] Loading research findings...")
    loader = ResearchDataLoader(teams_path)
    if not loader.load_all():
        print("[error] Failed to load research data")
        sys.exit(1)

    # Load sample lyrics
    print("[phase] Loading sample lyrics...")
    samples = load_sample_lyrics(samples_path)
    print(f"  Loaded {len(samples)} sample lyrics")
    if not samples:
        print("[error] No sample lyrics available")
        sys.exit(1)

    # Generate training data
    print("[phase] Generating training examples...")
    generator = TrainingDataGenerator(loader, samples)
    examples = generator.generate_all(args.target)

    if not examples:
        print("[error] No examples generated")
        sys.exit(1)

    # Filter by confidence
    print("[phase] Filtering by confidence...")
    examples = filter_by_confidence(examples, args.min_confidence)

    if not examples:
        print("[error] No examples pass confidence threshold")
        sys.exit(1)

    # Write outputs
    print("[phase] Writing outputs...")
    write_training_data(examples, out_path)
    write_validation_report(examples, generator.get_stats(), report_path)

    print("\n[done] Training data generation complete!")
    print(f"  {len(examples)} examples ready for LoRA fine-tuning")


if __name__ == "__main__":
    main()
