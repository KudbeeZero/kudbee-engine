"""Generate synthetic HERMES-style lyric examples with the Claude API.

Each call picks a random pattern pack (rotating across all 7) and a random theme,
prompts Claude for concrete/specific bars in the pack's rhyme scheme, and returns
a structured example with its TARGET scheme label attached. Nothing here trusts
the rhyming — validate.py verifies it afterward.

Key handling: ANTHROPIC_API_KEY is loaded from ../../.env.local (gitignored-style,
never a tracked file). The key is never printed. This folder isn't a git repo.

Usage (as a library): generate_batch(n) -> list of raw example dicts.
Usage (CLI smoke): python generate.py --n 3   # generates a few, prints them
"""
import argparse
import json
import os
import re
from pathlib import Path

from packs import (PATTERN_PACKS, STRUCTURE_SECTIONS, THEMES, SCHEME_RULES,
                   BANNED_WORDS)

HERE = Path(__file__).resolve().parent
ENV_LOCAL = HERE.parent.parent / ".env.local"   # hermes-lyric-server/.env.local
# Generation model + token cap are configurable. The rhyme/banned filter guarantees
# quality regardless of model, so the choice is a cost/quality dial:
#   haiku-4-5 = cheapest/fastest (needs strict prompting)
#   sonnet-5  = balanced (default)
#   fable-5   = strongest but slow + priciest (heavy reasoning)
# Override with env KUDBEE_DISTILL_MODEL / KUDBEE_DISTILL_MAX_TOKENS.
MODEL = os.environ.get("KUDBEE_DISTILL_MODEL", "claude-sonnet-5")
MAX_TOKENS = int(os.environ.get("KUDBEE_DISTILL_MAX_TOKENS", "3200"))

SYSTEM = (
    "You are a professional songwriter and lyricist writing ORIGINAL compositions. "
    "You write concrete, specific, grounded lyrics — real places, objects, actions, "
    "and images (a cracked curb, a porch light, a bus transfer, a paper stack), never "
    "vague sensory filler. You are a craftsman about rhyme: when asked for a scheme, "
    "you hit it exactly on every line. You never imitate or reference any living "
    "artist; every line is your own original writing."
)


def _load_key():
    # Prefer the environment if already exported; else read .env.local.
    key = os.environ.get("ANTHROPIC_API_KEY")
    if key:
        return key.strip()
    if ENV_LOCAL.exists():
        for line in ENV_LOCAL.read_text().splitlines():
            line = line.strip()
            if line.startswith("ANTHROPIC_API_KEY"):
                # supports  ANTHROPIC_API_KEY=... , export ANTHROPIC_API_KEY="..."
                val = line.split("=", 1)[1].strip().strip('"').strip("'")
                return val
    raise SystemExit(
        f"[generate] ANTHROPIC_API_KEY not found. Put it in {ENV_LOCAL} as:\n"
        f"    ANTHROPIC_API_KEY=sk-ant-...\n"
        f"(gitignored-style, never a tracked file; this folder is not a git repo.)"
    )


def _build_prompt(pack, theme):
    sections = STRUCTURE_SECTIONS[pack["structure"]]
    scheme = pack["rhymeScheme"]
    banned_str = ", ".join(BANNED_WORDS)
    section_specs = "\n".join(
        f"- [{s}] — exactly 4 lines, following the {scheme} scheme." for s in sections
    )
    return (
        f"Write original {scheme} song lyrics about: {theme}.\n\n"
        f"HARD REQUIREMENTS — every one is checked by an automated filter that REJECTS "
        f"the whole thing on any violation, so follow them exactly:\n\n"
        f"1. RHYME — {SCHEME_RULES[scheme]}\n"
        f"   The rhymes must be TRUE phonetic rhymes (checked against a pronunciation "
        f"dictionary), not near-rhymes and not the same word twice.\n"
        f"2. SECTIONS — produce these, in order, each EXACTLY 4 lines:\n{section_specs}\n"
        f"3. LINE ENDINGS — end every line on an ordinary English word (in the "
        f"dictionary). Never end a line on a number, symbol, or abbreviation (write "
        f"'eighty-nine', not \"'89\"; 'avenue', not 'ave').\n"
        f"4. BANNED WORDS — use NONE of these, not even once, not even in passing. "
        f"Some are common words you'd use by habit (like 'every', 'mirror', 'rise', "
        f"'fire') — consciously choose a different word:\n   {banned_str}\n"
        f"5. CONCRETE — real places, objects, actions, numbers (a cracked curb, Route "
        f"12, a paper stack). No vague sensory words or abstractions.\n"
        f"6. ORIGINAL — your own writing; do not imitate or name any living artist.\n\n"
        f"Output ONLY the lyrics in EXACTLY this format — no title, no commentary, no "
        f"explanation before or after:\n"
        f"[{sections[0]}]\n<line>\n<line>\n<line>\n<line>\n\n"
        f"[{sections[1]}]\n<line>\n<line>\n<line>\n<line>\n"
        + (f"\n[{sections[2]}]\n<line>\n<line>\n<line>\n<line>\n" if len(sections) > 2 else "")
    )


_SECTION_RE = re.compile(r"^\[([^\]]+)\]\s*$")


def _parse_sections(text):
    """Parse '[Label]\\nline\\nline...' blocks into [{label, lines}]."""
    sections, cur = [], None
    for raw in text.splitlines():
        line = raw.rstrip()
        m = _SECTION_RE.match(line.strip())
        if m:
            cur = {"label": m.group(1).strip(), "lines": []}
            sections.append(cur)
        elif line.strip() and cur is not None:
            cur["lines"].append(line.strip())
    return sections


def _to_instruction(pack, theme):
    scheme = pack["rhymeScheme"]
    secs = STRUCTURE_SECTIONS[pack["structure"]]
    return (
        f"Write original song lyrics about {theme} in the {scheme} rhyme scheme. "
        f"Include these sections: {', '.join('[' + s + ']' for s in secs)}. "
        f"Keep the imagery concrete and specific."
    )


def make_client():
    import anthropic
    return anthropic.Anthropic(api_key=_load_key())


def generate_one(i, client, rng_seed_offset=0):
    """Generate a single example (one API call). Returns a dict with either the
    example fields (pack_id/scheme/theme/instruction/sections/output/usage) or an
    'error' field. Never raises — a failed call is captured, not thrown, so the
    caller can log it and keep going."""
    # deterministic-ish rotation without Math.random: index by position
    pack = PATTERN_PACKS[(i + rng_seed_offset) % len(PATTERN_PACKS)]
    theme = THEMES[(i * 7 + rng_seed_offset * 3) % len(THEMES)]
    prompt = _build_prompt(pack, theme)
    try:
        resp = client.messages.create(
            model=MODEL,
            # These are reasoning models — they emit thinking blocks. If the cap is
            # too low, thinking eats it and the lyrics truncate/empty. A strict,
            # prescriptive prompt keeps thinking short so a modest cap holds.
            max_tokens=MAX_TOKENS,
            temperature=1.0,
            system=SYSTEM,
            messages=[{"role": "user", "content": prompt}],
        )
    except Exception as e:
        return {"pack_id": pack["id"], "scheme": pack["rhymeScheme"],
                "theme": theme, "error": str(e)[:200]}
    text = "".join(b.text for b in resp.content if getattr(b, "type", "") == "text")
    return {
        "pack_id": pack["id"],
        "scheme": pack["rhymeScheme"],
        "theme": theme,
        "instruction": _to_instruction(pack, theme),
        "sections": _parse_sections(text),
        "output": text.strip(),
        "usage": {"input_tokens": resp.usage.input_tokens,
                  "output_tokens": resp.usage.output_tokens},
    }


def generate_batch(n, client=None, rng_seed_offset=0):
    """Generate n raw examples as a list (in-memory). Prefer iterating
    generate_one() directly when you want to stream results to disk."""
    if client is None:
        client = make_client()
    return [generate_one(i, client, rng_seed_offset) for i in range(n)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=3)
    args = ap.parse_args()
    batch = generate_batch(args.n)
    for ex in batch:
        print("=" * 60)
        print(f"pack={ex['pack_id']} scheme={ex['scheme']} theme={ex['theme']}")
        if "error" in ex:
            print("ERROR:", ex["error"]); continue
        print(ex["output"])
        print("usage:", ex["usage"])


if __name__ == "__main__":
    main()
