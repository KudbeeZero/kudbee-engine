"""House-style constants ported VERBATIM from the read-only kudbee-music-reference clone.

Sources (do not edit the clone; this is a copy for the training pipeline):
  - PATTERN_PACKS   <- brain/patternPacks.json  (7 packs)
  - BANNED_WORDS    <- lib/hermes/bannedWords.ts (DEFAULT_BANNED_WORDS)

If the reference ever changes, re-port here by hand — we never import across repos
and we never modify the clone.
"""

# --- brain/patternPacks.json (7 packs) --------------------------------------
# Each pack pins a song `structure` and a `rhymeScheme`. The distinct schemes in
# use are: AABB, ABAB, XAXA, AAAA, ABBA. Three packs share AABB (different
# structures) — that's intentional; we rotate across ALL 7 so the LoRA learns to
# follow the requested scheme rather than defaulting to one.
PATTERN_PACKS = [
    {"id": "hook-first-aabb",          "label": "Pop Hook-First — AABB Couplets",  "structure": "hook-first",   "rhymeScheme": "AABB"},
    {"id": "aaba-classic",             "label": "AABA / 32-Bar Classic",           "structure": "full-song",    "rhymeScheme": "AABB"},
    {"id": "verse-chorus-alternating", "label": "Verse-Chorus — Alternating (ABAB)","structure": "verse-first", "rhymeScheme": "ABAB"},
    {"id": "ballad-common-meter",      "label": "Ballad — Common Meter (XAXA)",     "structure": "verse-first",  "rhymeScheme": "XAXA"},
    {"id": "monorhyme-chant",          "label": "Monorhyme Chant (AAAA)",           "structure": "short-form",   "rhymeScheme": "AAAA"},
    {"id": "enclosed-radio",           "label": "Enclosed Rhyme (ABBA)",            "structure": "radio-edit",   "rhymeScheme": "ABBA"},
    {"id": "strophic-lean",            "label": "Strophic, Verse-Led (AABB)",       "structure": "verse-first",  "rhymeScheme": "AABB"},
]

# What section labels each `structure` implies. We generate exactly these sections
# per pack (each a 4-line block that must satisfy the pack's rhymeScheme), except
# the [Intro] which is a single free line (not rhyme-checked).
STRUCTURE_SECTIONS = {
    "hook-first":  ["Hook", "Verse 1", "Verse 2"],
    "full-song":   ["Verse 1", "Verse 2", "Hook"],
    "verse-first": ["Verse 1", "Verse 2", "Hook"],
    "short-form":  ["Verse 1", "Hook"],
    "radio-edit":  ["Hook", "Verse 1", "Verse 2"],
}

# Sections that are rhyme-checked (4-line blocks). Everything generated is one of
# these; there is no free-form section in the training rows.
RHYMED_SECTION_PREFIXES = ("Verse", "Hook", "Bridge")

# --- lib/hermes/bannedWords.ts : DEFAULT_BANNED_WORDS (verbatim) -------------
# NOTE: in HERMES this is WARN-only. Per the training spec we treat any hit as a
# HARD REJECT — training data must be cleaner than the app's warn threshold.
BANNED_WORDS = [
    "echo", "shadow", "fire", "flame", "highs", "lows", "whisper", "scars",
    "pain", "fade", "bonding", "villain", "pivot", "every", "diamond", "crown",
    "mirror", "regrets", "twisted", "broken", "rise", "soldier of truth",
    "dreaming", "chest", "cement", "flutter",
    "tapestry", "unraveling", "embrace", "unwavering", "kaleidoscope", "symphony",
    "phoenix", "wildfire", "haunting", "silhouette", "veins", "unspoken",
    "canvas", "labyrinth", "constellation", "shattered", "fractured", "empire",
]

# Themes to rotate through. Deliberately NOT the 5 themes in the starter dataset
# (paranoia, circles, dishonesty, being-misunderstood, exhaustion) — we want
# breadth so the LoRA generalizes across topics, not just the seed set.
THEMES = [
    "city pride and where you're from",
    "heartbreak and moving on",
    "the hustle and grinding for it",
    "friendship and who showed up",
    "resilience after a setback",
    "summer nights and being young",
    "money, work, and paying dues",
    "family and the people who raised you",
    "leaving a small town behind",
    "late nights in the studio chasing a sound",
    "loyalty and keeping your circle small",
    "proving the doubters wrong",
    "homesickness on the road",
    "starting over in a new place",
    "the cost of ambition",
    "gratitude for a second chance",
    "block parties and neighborhood memory",
    "long-distance and missing someone",
    "quitting a dead-end job to chase the dream",
    "growing up too fast",
]

# Human-readable description of each scheme, injected into the generation prompt.
SCHEME_RULES = {
    "AABB": "AABB couplets: line 1 rhymes with line 2, line 3 rhymes with line 4. Four different end words in two rhyming pairs.",
    "ABAB": "ABAB alternating: line 1 rhymes with line 3, line 2 rhymes with line 4. The rhymes interleave.",
    "XAXA": "XAXA ballad meter: ONLY line 2 and line 4 rhyme with each other. Lines 1 and 3 must NOT rhyme with anything (leave them free).",
    "AAAA": "AAAA monorhyme: all four lines end on rhyming words from the SAME rhyme family — but four DIFFERENT words, never repeat a word.",
    "ABBA": "ABBA enclosed: line 1 rhymes with line 4, and line 2 rhymes with line 3 (the middle pair is folded inside the outer pair).",
}
