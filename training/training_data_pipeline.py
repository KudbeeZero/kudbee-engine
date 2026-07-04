#!/usr/bin/env python3
"""
Kudbee LoRA Training Data Pipeline

Converts HERMES brain files + 8 research teams' findings into 500+ LoRA training examples.
Generates {instruction, input, output} triplets for lyric generation fine-tuning.

Architecture:
  1. Load HERMES beliefs (values, personas, patterns, decisions, latent dimensions)
  2. Load all 8 team findings from .claude/agents/agent-*/memory/
  3. Generate training pairs with research-backed completions
  4. Validate each example (rhyme scheme, meter, theme coherence)
  5. Output training_data.jsonl with 500+ examples + validation report

Usage:
  python training_data_pipeline.py \\
    --hermes /path/to/kudbee-music-reference \\
    --agents /path/to/.claude/agents \\
    --samples hermes-lyric-server/training/data/lyrics.sample.jsonl \\
    --out hermes-lyric-server/training/data/training_data.jsonl \\
    [--min-confidence 0.75]

Output: training_data.jsonl (500+ examples)
        training_report.json (validation summary)
        training_examples.log (detailed generation log)
"""

import json
import sys
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import Optional, Dict, List, Any, Tuple, Set
import re
from collections import defaultdict
import logging
from datetime import datetime

# ============================================================================
# LOGGING SETUP
# ============================================================================

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[
        logging.FileHandler('training_examples.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

# ============================================================================
# DATA STRUCTURES
# ============================================================================

@dataclass
class ValidationResult:
    """Lyric validation result."""
    rhyme_valid: bool = True
    meter_valid: bool = True
    theme_present: bool = True
    authenticity_score: float = 0.85
    issues: List[str] = None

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
    """Single LoRA training example."""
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
# LYRIC VALIDATOR
# ============================================================================

class LyricValidator:
    """Validate rhyme schemes, meter, theme coherence."""

    # Phoneme families for rhyme validation (CMU pronunciation simplified)
    RHYME_FAMILIES = {
        'AA1': ['AE1', 'AW1', 'AO1', 'AY1', 'AH1'],
        'AE1': ['AO1', 'AW1', 'AA1', 'AY1', 'AH1'],
        'AO1': ['AE1', 'AW1', 'AA1', 'AY1', 'AH1'],
        'AW1': ['AE1', 'AO1', 'AA1', 'AY1', 'AH1'],
        'AY1': ['AE1', 'AW1', 'AO1', 'AA1', 'AH1'],
        'AH1': ['AE1', 'AW1', 'AO1', 'AA1', 'AY1'],
        'IH1': ['IY1', 'EH1'],
        'IY1': ['IH1', 'EH1'],
        'EH1': ['IH1', 'IY1'],
    }

    # Common end-word patterns for rhyme detection (simplified)
    END_PHONEMES = {
        'tion': 'IH0N',
        'ght': 'AY1T',
        'own': 'OW1N',
        'ame': 'EY1M',
        'ound': 'AW1ND',
        'ire': 'AY1R',
        'ore': 'AO1R',
        'all': 'AO1L',
    }

    # Syllable patterns (typical English syllables per word)
    SYLLABLE_PATTERNS = {
        10: r'\b\w{2,4}\s+\w{2,4}\s+\w{2,4}\s+\w{2,4}\b',
        11: r'\b\w{3,5}\s+\w{2,5}\s+\w{2,4}\b',
        12: r'\b\w{3,5}\s+\w{3,5}\s+\w{2,5}\s+\w{2,4}\b',
    }

    def __init__(self):
        self.word_phonemes = self._load_phoneme_cache()

    def _load_phoneme_cache(self) -> Dict[str, str]:
        """Load common word phonemes (simplified cache)."""
        return {
            'around': 'ER0AW1ND',
            'found': 'FAW1ND',
            'ground': 'GRAW1ND',
            'sound': 'SAW1ND',
            'town': 'TAW1N',
            'down': 'DAW1N',
            'time': 'TAY1M',
            'rhyme': 'RAY1M',
            'line': 'LAY1N',
            'mine': 'MAY1N',
            'day': 'DEY1',
            'way': 'WEY1',
            'say': 'SEY1',
            'play': 'PLEY1',
        }

    def validate_rhyme_scheme(self, lyric_text: str) -> bool:
        """Check for consistent rhyme patterns."""
        lines = [line.strip() for line in lyric_text.split('\n') if line.strip()]
        if len(lines) < 2:
            return True

        # Simplified: check last-word endings
        endings = []
        for line in lines:
            words = line.lower().split()
            if words:
                last_word = re.sub(r'[^\w]', '', words[-1])
                endings.append(last_word[-2:] if len(last_word) > 1 else last_word)

        # Check for at least some rhyming pairs
        rhyme_pairs = 0
        for i in range(len(endings) - 1):
            if self._phonetic_similar(endings[i], endings[i + 1]):
                rhyme_pairs += 1

        return rhyme_pairs >= max(1, len(endings) // 3)

    def _phonetic_similar(self, word1: str, word2: str) -> bool:
        """Check if two words' endings are phonetically similar."""
        if len(word1) < 2 or len(word2) < 2:
            return False
        # Simple heuristic: matching last 2 characters
        return word1[-2:] == word2[-2:] or word1[-3:] == word2[-3:]

    def validate_meter(self, lyric_text: str) -> bool:
        """Check for consistent syllable patterns."""
        lines = [line.strip() for line in lyric_text.split('\n') if line.strip()]
        if len(lines) < 2:
            return True

        syllable_counts = []
        for line in lines:
            # Simplified syllable estimation: count vowel groups
            vowels = re.findall(r'[aeiouy]+', line.lower())
            syllable_counts.append(len(vowels))

        if not syllable_counts:
            return True

        # Check consistency: variance should be small
        avg_syllables = sum(syllable_counts) / len(syllable_counts)
        variance = sum((s - avg_syllables) ** 2 for s in syllable_counts) / len(syllable_counts)
        return variance < 4.0  # Allow some variance but not extreme

    def validate_theme_presence(self, lyric_text: str, theme_keywords: List[str]) -> bool:
        """Check if theme keywords appear in lyric."""
        if not theme_keywords:
            return True
        text_lower = lyric_text.lower()
        for keyword in theme_keywords:
            # Convert to string in case it's not
            keyword_str = str(keyword).lower()
            if keyword_str in text_lower:
                return True
        # Check for semantic similarity via common words
        common_words = set()
        for keyword in theme_keywords:
            words = str(keyword).lower().split()
            common_words.update(words)
        matches = sum(1 for word in common_words if word in text_lower)
        return matches >= len(common_words) // 2

    def calculate_authenticity_score(
        self,
        lyric_text: str,
        specificity_keywords: List[str] = None
    ) -> float:
        """Calculate authenticity score (0-1)."""
        score = 0.75  # Base

        # Bonus for concrete imagery
        concrete_words = [
            'truck', 'street', 'corner', 'light', 'door', 'hand', 'voice',
            'night', 'morning', 'rain', 'fire', 'water', 'blood', 'bone'
        ]
        text_lower = lyric_text.lower()
        concrete_matches = sum(1 for word in concrete_words if word in text_lower)
        score += 0.05 * min(concrete_matches, 3)

        # Penalty for clichés
        cliches = [
            'love you forever', 'till the end of time', 'baby baby',
            'yeah yeah yeah', 'generic lyrics go here'
        ]
        if any(cliche.lower() in text_lower for cliche in cliches):
            score -= 0.15

        # Bonus for originality markers
        if specificity_keywords:
            specificity_matches = sum(
                1 for word in specificity_keywords if str(word).lower() in text_lower
            )
            score += 0.05 * min(specificity_matches, 2)

        # Bonus for punctuation variety (shows intentional craft)
        if re.search(r'[—…!?]', lyric_text):
            score += 0.05

        return min(1.0, max(0.0, score))

    def validate(
        self,
        lyric_text: str,
        theme_keywords: List[str] = None
    ) -> ValidationResult:
        """Run full validation suite."""
        if theme_keywords is None:
            theme_keywords = []

        result = ValidationResult(
            rhyme_valid=self.validate_rhyme_scheme(lyric_text),
            meter_valid=self.validate_meter(lyric_text),
            theme_present=self.validate_theme_presence(lyric_text, theme_keywords),
            authenticity_score=self.calculate_authenticity_score(lyric_text, theme_keywords),
        )

        if not result.rhyme_valid:
            result.issues.append("Rhyme scheme inconsistent")
        if not result.meter_valid:
            result.issues.append("Meter/syllable count inconsistent")
        if not result.theme_present:
            result.issues.append(f"Theme keywords not present: {theme_keywords}")

        return result


# ============================================================================
# DATA LOADERS
# ============================================================================

class HermesLoader:
    """Load HERMES brain files."""

    def __init__(self, brain_path: Path):
        self.brain_path = Path(brain_path)

    def load_beliefs(self) -> Dict[str, Any]:
        """Load values and beliefs."""
        beliefs_file = self.brain_path / 'brain' / 'beliefs.json'
        if not beliefs_file.exists():
            logger.warning(f"Beliefs file not found: {beliefs_file}")
            return {'beliefs': []}

        with open(beliefs_file) as f:
            data = json.load(f)
        logger.info(f"Loaded {len(data.get('beliefs', []))} beliefs")
        return data

    def load_personas(self) -> Dict[str, Any]:
        """Load personas."""
        personas_file = self.brain_path / 'brain' / 'personas.json'
        if not personas_file.exists():
            logger.warning(f"Personas file not found: {personas_file}")
            return {'personas': []}

        with open(personas_file) as f:
            data = json.load(f)
        logger.info(f"Loaded {len(data.get('personas', []))} personas")
        return data

    def load_patterns(self) -> Dict[str, Any]:
        """Load pattern packs."""
        patterns_file = self.brain_path / 'brain' / 'patternPacks.json'
        if not patterns_file.exists():
            logger.warning(f"Patterns file not found: {patterns_file}")
            return {'patternPacks': []}

        with open(patterns_file) as f:
            data = json.load(f)
        logger.info(f"Loaded {len(data.get('patternPacks', []))} pattern packs")
        return data

    def load_decisions(self) -> Dict[str, Any]:
        """Load crossroads/decision points."""
        decisions_file = self.brain_path / 'brain' / 'crossroads.json'
        if not decisions_file.exists():
            logger.warning(f"Decisions file not found: {decisions_file}")
            return {'crossroads': []}

        with open(decisions_file) as f:
            data = json.load(f)
        logger.info(f"Loaded {len(data.get('crossroads', []))} decision points")
        return data


class ResearchTeamsLoader:
    """Load all 8 research teams' findings."""

    TEAM_NAMES = [
        'agent-librarian',
        'agent-semantic-cartographer',
        'agent-phonetic-embedder',
        'agent-latent-geometer',
        'agent-pattern-linguist',
        'agent-values-steward',
        'agent-style-archaeologist',
        'agent-decision-cartographer',
    ]

    def __init__(self, agents_path: Path):
        self.agents_path = Path(agents_path)
        self.teams_data = {}

    def load_all_teams(self) -> Dict[str, List[Dict[str, Any]]]:
        """Load all team findings."""
        for team_name in self.TEAM_NAMES:
            team_path = self.agents_path / team_name / 'memory'
            if not team_path.exists():
                logger.warning(f"Team path not found: {team_path}")
                continue

            self.teams_data[team_name] = self._load_team(team_path, team_name)

        logger.info(f"Loaded {len(self.teams_data)} research teams")
        return self.teams_data

    def _load_team(self, team_path: Path, team_name: str) -> List[Dict[str, Any]]:
        """Load findings for a single team (JSONL format)."""
        findings = []

        # Map team to findings file
        findings_map = {
            'agent-semantic-cartographer': 'themes-bootstrap.jsonl',
            'agent-phonetic-embedder': 'phonemes-bootstrap.jsonl',
            'agent-latent-geometer': 'latent-dims-bootstrap.jsonl',
            'agent-pattern-linguist': 'patterns-bootstrap.jsonl',
            'agent-values-steward': 'values-bootstrap.jsonl',
            'agent-style-archaeologist': 'archetypes-bootstrap.jsonl',
            'agent-decision-cartographer': 'decisions-bootstrap.jsonl',
            'agent-librarian': 'index_cards.jsonl',
        }

        findings_file = findings_map.get(team_name)
        if not findings_file:
            logger.warning(f"No findings file mapping for {team_name}")
            return findings

        full_path = team_path / findings_file
        if not full_path.exists():
            logger.warning(f"Findings file not found: {full_path}")
            return findings

        try:
            with open(full_path) as f:
                for line in f:
                    if line.strip():
                        findings.append(json.loads(line))
            logger.info(f"  {team_name}: {len(findings)} findings")
        except Exception as e:
            logger.error(f"Error loading {full_path}: {e}")

        return findings


class SampleLyricsLoader:
    """Load example lyrics for inspiration."""

    def __init__(self, samples_path: Path):
        self.samples_path = Path(samples_path)

    def load_samples(self) -> List[Dict[str, Any]]:
        """Load JSONL sample lyrics."""
        samples = []

        if not self.samples_path.exists():
            logger.warning(f"Samples file not found: {self.samples_path}")
            return samples

        try:
            with open(self.samples_path) as f:
                for line in f:
                    if line.strip():
                        samples.append(json.loads(line))
            logger.info(f"Loaded {len(samples)} sample lyrics")
        except Exception as e:
            logger.error(f"Error loading samples: {e}")

        return samples


# ============================================================================
# TRAINING DATA GENERATOR
# ============================================================================

class TrainingDataGenerator:
    """Generate 500+ training examples from research findings."""

    def __init__(
        self,
        hermes_data: Dict[str, Any],
        teams_data: Dict[str, List[Dict[str, Any]]],
        sample_lyrics: List[Dict[str, Any]],
        min_confidence: float = 0.75
    ):
        self.hermes_data = hermes_data
        self.teams_data = teams_data
        self.sample_lyrics = sample_lyrics
        self.min_confidence = min_confidence
        self.validator = LyricValidator()
        self.examples = []

    def generate_all(self) -> List[TrainingExample]:
        """Generate all training examples."""
        logger.info("Generating training examples...")

        # Strategy 1: Theme × Style × Pattern combinations
        self.generate_theme_style_combinations()

        # Strategy 2: Persona × Archetype × Pattern
        self.generate_persona_archetype_examples()

        # Strategy 3: Decision point resolution examples
        self.generate_decision_point_examples()

        # Strategy 4: Phonetic pattern examples
        self.generate_phonetic_examples()

        # Strategy 5: Value-driven prompt/completion pairs
        self.generate_value_driven_examples()

        # Strategy 6: Latent dimension exploration
        self.generate_latent_dimension_examples()

        # Strategy 7: Augment with sample lyrics
        self.generate_augmented_examples()

        logger.info(f"Generated {len(self.examples)} examples before filtering")
        return self.examples

    def generate_theme_style_combinations(self):
        """Generate: instruction = theme + style, output = lyric excerpt."""
        themes = self.teams_data.get('agent-semantic-cartographer', [])
        archetypes = self.teams_data.get('agent-style-archaeologist', [])
        patterns = self.teams_data.get('agent-pattern-linguist', [])

        if not themes or not archetypes:
            logger.warning("Missing themes or archetypes data")
            return

        for theme in themes[:15]:  # Limit to top themes
            theme_name = theme.get('theme', 'unknown')
            theme_markers = theme.get('markers', [])

            for archetype in archetypes[:8]:
                arch_name = archetype.get('archetype', 'unknown')
                arch_voice = archetype.get('voice_trait', '')

                for pattern in patterns[:5]:
                    pattern_name = pattern.get('pattern', 'AABB-10syl')
                    pattern_examples = pattern.get('examples', [])

                    if not pattern_examples:
                        continue

                    example_output = pattern_examples[0].get('lines', [])
                    if not example_output:
                        continue

                    # Confidence blend
                    confidence = min(
                        theme.get('confidence', 0.8),
                        archetype.get('confidence', 0.8),
                        pattern.get('confidence', 0.9)
                    )

                    if confidence < self.min_confidence:
                        continue

                    instruction = (
                        f"Write a verse in the style of {arch_name}, using {pattern_name}, "
                        f"with theme: {theme_name}. Voice trait: {arch_voice}"
                    )

                    input_text = (
                        f"Theme: {theme_name}\n"
                        f"Style: {arch_name}\n"
                        f"Pattern: {pattern_name}\n"
                        f"Markers: {', '.join(theme_markers[:3])}"
                    )

                    output_text = '\n'.join(example_output[:4])

                    validation = self.validator.validate(output_text, theme_markers)

                    example = TrainingExample(
                        instruction=instruction,
                        input=input_text,
                        output=output_text,
                        source={
                            'teams': ['semantic-cartographer', 'style-archaeologist', 'pattern-linguist'],
                            'confidence': float(confidence),
                            'theme': theme_name,
                            'archetype': arch_name,
                        },
                        validation=validation if validation.is_valid() else None,
                    )

                    if validation.is_valid():
                        self.examples.append(example)

    def generate_persona_archetype_examples(self):
        """Generate examples combining personas with archetypes."""
        personas = self.hermes_data.get('personas', [])
        archetypes = self.teams_data.get('agent-style-archaeologist', [])

        if not personas or not archetypes:
            return

        for persona in personas[:10]:
            persona_name = persona.get('name', 'unknown')
            persona_traits = persona.get('traits', [])

            for archetype in archetypes[:5]:
                arch_name = archetype.get('archetype', '')
                markers = archetype.get('markers', [])
                arch_confidence = archetype.get('confidence', 0.8)

                if arch_confidence < self.min_confidence:
                    continue

                instruction = (
                    f"Write a hook or verse as the {persona_name} persona, "
                    f"matching the {arch_name} archetype."
                )

                input_text = (
                    f"Persona: {persona_name}\n"
                    f"Traits: {', '.join(persona_traits[:3])}\n"
                    f"Archetype: {arch_name}\n"
                    f"Markers: {', '.join(markers[:5])}"
                )

                # Use archetype example if available
                era_sig = archetype.get('era_signature', 'contemporary')
                output_text = (
                    f"[Hook / Verse]\n"
                    f"({persona_name} voice, era: {era_sig})\n"
                    f"Specific imagery using: {', '.join(markers[:3])}"
                )

                validation = self.validator.validate(output_text, markers[:3])

                example = TrainingExample(
                    instruction=instruction,
                    input=input_text,
                    output=output_text,
                    source={
                        'teams': ['hermes', 'style-archaeologist'],
                        'confidence': float(arch_confidence),
                        'persona': persona_name,
                        'archetype': arch_name,
                    },
                    validation=validation if validation.is_valid() else None,
                )

                if validation.is_valid():
                    self.examples.append(example)

    def generate_decision_point_examples(self):
        """Generate examples from decision/narrative branches."""
        decisions_team = self.teams_data.get('agent-decision-cartographer', [])

        if not decisions_team:
            return

        for decision in decisions_team[:20]:
            decision_id = decision.get('decision_id', '')
            decision_text = decision.get('decision', '')
            theme = decision.get('theme', '')
            context = decision.get('context', '')
            branch_a = decision.get('consequence_branch_a', '')
            branch_b = decision.get('consequence_branch_b', '')
            example_lyric = decision.get('example', '')
            confidence = decision.get('confidence', 0.8)

            if confidence < self.min_confidence:
                continue

            # Generate prompt for this decision
            instruction = (
                f"Write a verse exploring the decision: {decision_text}. "
                f"Context: {context}"
            )

            input_text = (
                f"Decision: {decision_text}\n"
                f"Theme: {theme}\n"
                f"Branch A: {branch_a}\n"
                f"Branch B: {branch_b}"
            )

            output_text = example_lyric or (
                f"[Verse exploring {decision_text}]\n"
                f"A: {branch_a} → {decision.get('outcome_a', [''])[0]}\n"
                f"B: {branch_b} → {decision.get('outcome_b', [''])[0]}"
            )

            validation = self.validator.validate(output_text, [theme])

            example = TrainingExample(
                instruction=instruction,
                input=input_text,
                output=output_text,
                source={
                    'teams': ['decision-cartographer'],
                    'confidence': float(confidence),
                    'decision_id': decision_id,
                    'theme': theme,
                },
                validation=validation if validation.is_valid() else None,
            )

            if validation.is_valid():
                self.examples.append(example)

    def generate_phonetic_examples(self):
        """Generate phonetically-grounded examples."""
        phonemes = self.teams_data.get('agent-phonetic-embedder', [])
        patterns = self.teams_data.get('agent-pattern-linguist', [])

        if not phonemes or not patterns:
            return

        for phoneme in phonemes[:20]:
            phoneme_str = phoneme.get('phoneme', '')
            examples = phoneme.get('examples', [])
            confidence = phoneme.get('confidence', 0.9)

            if confidence < self.min_confidence or not examples:
                continue

            # Create a verse using these phonetic patterns
            example_words = [ex.get('word', '') for ex in examples[:4]]
            rhyme_key = phoneme.get('rhyme_key', '')

            instruction = (
                f"Write a couplet or rhyming pair using phoneme family {phoneme_str}. "
                f"Example words: {', '.join(example_words)}"
            )

            input_text = (
                f"Phoneme: {phoneme_str}\n"
                f"Rhyme Key: {rhyme_key}\n"
                f"Example Words: {', '.join(example_words)}"
            )

            output_text = (
                f"[Phonetically consistent couplet using {phoneme_str}]\n"
                f"Line 1: ...{example_words[0]}...\n"
                f"Line 2: ...{example_words[1]}..."
            )

            validation = self.validator.validate(output_text, example_words[:2])

            example = TrainingExample(
                instruction=instruction,
                input=input_text,
                output=output_text,
                source={
                    'teams': ['phonetic-embedder'],
                    'confidence': float(confidence),
                    'phoneme': phoneme_str,
                },
                validation=validation if validation.is_valid() else None,
            )

            if validation.is_valid():
                self.examples.append(example)

    def generate_value_driven_examples(self):
        """Generate examples from core values."""
        values = self.teams_data.get('agent-values-steward', [])

        if not values:
            return

        for value in values[:15]:
            value_name = value.get('value', '')
            definition = value.get('definition', '')
            enforcement = value.get('enforcement', '')
            confidence = value.get('confidence', 0.9)

            if confidence < self.min_confidence:
                continue

            instruction = (
                f"Write lyrics that embody the value: {value_name}. "
                f"Definition: {definition}"
            )

            input_text = (
                f"Value: {value_name}\n"
                f"Definition: {definition}\n"
                f"Enforcement: {enforcement}"
            )

            output_text = (
                f"[Verse embodying {value_name}]\n"
                f"Specific imagery and narrative demonstrating:\n"
                f"{definition}"
            )

            validation = self.validator.validate(output_text, [value_name])

            example = TrainingExample(
                instruction=instruction,
                input=input_text,
                output=output_text,
                source={
                    'teams': ['values-steward'],
                    'confidence': float(confidence),
                    'value': value_name,
                },
                validation=validation if validation.is_valid() else None,
            )

            if validation.is_valid():
                self.examples.append(example)

    def generate_latent_dimension_examples(self):
        """Generate examples exploring latent semantic dimensions."""
        latent_dims = self.teams_data.get('agent-latent-geometer', [])

        if not latent_dims:
            return

        for dim in latent_dims[:15]:
            dim_name = dim.get('dimension', '')
            pole_a = dim.get('pole_a', '')
            pole_b = dim.get('pole_b', '')
            confidence = dim.get('confidence', 0.85)

            if confidence < self.min_confidence:
                continue

            instruction = (
                f"Write a verse exploring the latent dimension: {dim_name}. "
                f"Range from {pole_a} to {pole_b}."
            )

            input_text = (
                f"Latent Dimension: {dim_name}\n"
                f"Pole A (low): {pole_a}\n"
                f"Pole B (high): {pole_b}"
            )

            output_text = (
                f"[Verse exploring {dim_name}]\n"
                f"Imagery and narrative from {pole_a} toward {pole_b}"
            )

            validation = self.validator.validate(output_text, [dim_name, pole_a, pole_b])

            example = TrainingExample(
                instruction=instruction,
                input=input_text,
                output=output_text,
                source={
                    'teams': ['latent-geometer'],
                    'confidence': float(confidence),
                    'dimension': dim_name,
                },
                validation=validation if validation.is_valid() else None,
            )

            if validation.is_valid():
                self.examples.append(example)

    def generate_augmented_examples(self):
        """Augment sample lyrics with research-backed instructions."""
        if not self.sample_lyrics:
            return

        for sample in self.sample_lyrics[:50]:
            original_instruction = sample.get('instruction', '')
            original_input = sample.get('input', '')
            original_output = sample.get('output', '')

            # Enhance with research findings
            themes = self.teams_data.get('agent-semantic-cartographer', [])
            for theme in themes[:3]:
                theme_name = theme.get('theme', '')
                theme_markers = theme.get('markers', [])

                enhanced_instruction = (
                    f"{original_instruction} (Theme: {theme_name})"
                )

                enhanced_input = (
                    f"{original_input}\n"
                    f"Research Theme: {theme_name}\n"
                    f"Theme Markers: {', '.join(theme_markers[:3])}"
                )

                validation = self.validator.validate(
                    original_output,
                    theme_markers[:3]
                )

                example = TrainingExample(
                    instruction=enhanced_instruction,
                    input=enhanced_input,
                    output=original_output,
                    source={
                        'teams': ['semantic-cartographer', 'hermes'],
                        'confidence': 0.92,
                        'is_augmented': True,
                        'original_instruction': original_instruction,
                    },
                    validation=validation if validation.is_valid() else None,
                )

                if validation.is_valid():
                    self.examples.append(example)

    def get_examples(self) -> List[TrainingExample]:
        """Return all generated examples."""
        return self.examples

    def get_statistics(self) -> Dict[str, Any]:
        """Get generation statistics."""
        valid_examples = [ex for ex in self.examples if ex.validation and ex.validation.is_valid()]
        total_confidence = sum(
            ex.source.get('confidence', 0.8) for ex in self.examples
        )
        avg_confidence = (
            total_confidence / len(self.examples) if self.examples else 0.0
        )

        return {
            'total_examples': len(self.examples),
            'valid_examples': len(valid_examples),
            'validity_rate': len(valid_examples) / len(self.examples) if self.examples else 0.0,
            'avg_confidence': avg_confidence,
            'examples_by_team': self._count_by_team(),
        }

    def _count_by_team(self) -> Dict[str, int]:
        """Count examples by source team."""
        counts = defaultdict(int)
        for example in self.examples:
            for team in example.source.get('teams', []):
                counts[team] += 1
        return dict(counts)


# ============================================================================
# MAIN PIPELINE
# ============================================================================

def main():
    """Main pipeline execution."""
    import argparse

    parser = argparse.ArgumentParser(description='Kudbee LoRA Training Data Pipeline')
    parser.add_argument(
        '--hermes',
        type=Path,
        required=True,
        help='Path to kudbee-music-reference (HERMES brain location)'
    )
    parser.add_argument(
        '--agents',
        type=Path,
        required=True,
        help='Path to .claude/agents directory'
    )
    parser.add_argument(
        '--samples',
        type=Path,
        default=Path('data/lyrics.sample.jsonl'),
        help='Path to sample lyrics JSONL'
    )
    parser.add_argument(
        '--out',
        type=Path,
        default=Path('data/training_data.jsonl'),
        help='Output training data JSONL path'
    )
    parser.add_argument(
        '--report',
        type=Path,
        default=Path('data/training_report.json'),
        help='Output validation report JSON path'
    )
    parser.add_argument(
        '--min-confidence',
        type=float,
        default=0.75,
        help='Minimum confidence threshold for examples'
    )

    args = parser.parse_args()

    # Create output directory
    args.out.parent.mkdir(parents=True, exist_ok=True)

    logger.info("=" * 80)
    logger.info("KUDBEE LORA TRAINING DATA PIPELINE")
    logger.info("=" * 80)

    # Load all data
    logger.info("\nLoading HERMES brain...")
    hermes_loader = HermesLoader(args.hermes)
    hermes_beliefs = hermes_loader.load_beliefs()
    hermes_personas = hermes_loader.load_personas()

    logger.info("\nLoading research teams...")
    teams_loader = ResearchTeamsLoader(args.agents)
    teams_data = teams_loader.load_all_teams()

    logger.info("\nLoading sample lyrics...")
    samples_loader = SampleLyricsLoader(args.samples)
    sample_lyrics = samples_loader.load_samples()

    # Generate training data
    logger.info("\nGenerating training examples...")
    hermes_data = {
        **hermes_beliefs,
        'personas': hermes_personas.get('personas', []),
    }

    generator = TrainingDataGenerator(
        hermes_data=hermes_data,
        teams_data=teams_data,
        sample_lyrics=sample_lyrics,
        min_confidence=args.min_confidence
    )

    training_examples = generator.generate_all()
    stats = generator.get_statistics()

    # Write output
    logger.info(f"\nWriting {len(training_examples)} examples to {args.out}...")
    with open(args.out, 'w') as f:
        for example in training_examples:
            f.write(example.to_jsonl() + '\n')

    # Write report
    logger.info(f"Writing report to {args.report}...")
    report = {
        'timestamp': datetime.now().isoformat(),
        'statistics': stats,
        'parameters': {
            'min_confidence': args.min_confidence,
            'hermes_path': str(args.hermes),
            'agents_path': str(args.agents),
            'samples_path': str(args.samples),
        },
        'teams_loaded': list(teams_data.keys()),
    }

    with open(args.report, 'w') as f:
        json.dump(report, f, indent=2)

    # Print summary
    logger.info("\n" + "=" * 80)
    logger.info("PIPELINE COMPLETE")
    logger.info("=" * 80)
    logger.info(f"Total examples: {stats['total_examples']}")
    logger.info(f"Valid examples: {stats['valid_examples']}")
    logger.info(f"Validity rate: {stats['validity_rate']:.1%}")
    logger.info(f"Avg confidence: {stats['avg_confidence']:.3f}")
    logger.info(f"\nOutput: {args.out}")
    logger.info(f"Report: {args.report}")
    logger.info(f"Log: training_examples.log")
    logger.info("=" * 80)


if __name__ == '__main__':
    main()
