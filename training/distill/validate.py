"""Rhyme + banned-word filter for distilled lyric examples.

The whole point: DON'T trust the model's claim that it rhymed. Verify every
generated section phonetically against its target scheme, and drop anything that
doesn't actually satisfy it. This is what makes the training data better than a
plain prompt — the Qwen server nails couplet 1 and fumbles couplet 2 when just
asked; the filter guarantees every kept example is correct on ALL its rhymes.

Phonetic method: CMU Pronouncing Dictionary via the `pronouncing` package. Two
end words rhyme iff their phoneme strings share a suffix starting from the LAST
STRESSED VOWEL (the standard "rhyme = from the final stressed vowel onward"
definition). Identical end words are NOT a rhyme (flagged as a fail), since a
song that ends two lines on the same word hasn't demonstrated rhyming skill.

A word absent from CMUdict (slang, names) can't be phonetically verified — we
treat an unverifiable REQUIRED rhyme as a fail (conservative: we'd rather drop a
good example than keep an unchecked one in training data).
"""
import re

import pronouncing

from packs import BANNED_WORDS

VOWELS = ("AA", "AE", "AH", "AO", "AW", "AY", "EH", "ER", "EY",
          "IH", "IY", "OW", "OY", "UH", "UW")

# Rhyme scheme -> list of groups; each group is the set of 1-based line indices
# that must rhyme together. Lines not in any group are free (X in XAXA).
SCHEME_GROUPS = {
    "AABB": [[1, 2], [3, 4]],
    "ABAB": [[1, 3], [2, 4]],
    "XAXA": [[2, 4]],
    "AAAA": [[1, 2, 3, 4]],
    "ABBA": [[1, 4], [2, 3]],
}
# Lines that must NOT rhyme with the rhyming group(s) — the free "X" positions.
SCHEME_FREE = {
    "XAXA": [1, 3],
}


def _last_word(line):
    """Final alphabetic word of a line, lowercased, punctuation stripped."""
    # keep internal apostrophes (don't -> dont handled by CMU via fallback), drop the rest
    tokens = re.findall(r"[A-Za-z']+", line)
    if not tokens:
        return None
    w = tokens[-1].strip("'").lower()
    return w or None


def _strip_stress(ph):
    """'EY1' -> 'EY', 'ER0' -> 'ER', 'T' -> 'T'."""
    return ph[:-1] if ph and ph[-1] in "012" else ph


def _rhyme_key(word):
    """Phoneme suffix from the last stressed vowel onward, STRESS DIGITS STRIPPED,
    e.g. 'road' -> 'OW D', 'decatur' & 'radiator' both -> 'EY T ER'.

    Stripping stress is essential: 'decatur' (EY1 T ER0) and 'radiator'
    (EY2 T ER0) rhyme, but differ only in the stress marker on the rhyming vowel.
    Comparing with the digit attached would falsely reject them — and that stress
    mismatch is extremely common between words of different syllable counts.

    Returns None if the word isn't in CMUdict (unverifiable). If a word has
    multiple pronunciations we return the set of all their keys so any match counts.
    """
    phones_list = pronouncing.phones_for_word(word)
    if not phones_list:
        return None
    keys = set()
    for phones in phones_list:
        parts = phones.split()
        # index of last vowel carrying primary(1) or secondary(2) stress;
        # fall back to the last vowel of any kind if nothing is marked stressed.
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


def _words_rhyme(w1, w2):
    """True iff w1 and w2 phonetically rhyme AND are different words.

    Returns (bool_rhymes, verifiable) — verifiable is False when either word is
    unknown to CMUdict, so the caller can decide how to treat an unverifiable pair.
    """
    if w1 == w2:
        return (False, True)  # same word: verifiable, and it's a non-rhyme by our rule
    k1, k2 = _rhyme_key(w1), _rhyme_key(w2)
    if k1 is None or k2 is None:
        return (False, False)  # unverifiable
    return (bool(k1 & k2), True)


def check_section(lines, scheme):
    """Return (ok, reason). lines = list of 4 line strings; scheme in SCHEME_GROUPS."""
    if scheme not in SCHEME_GROUPS:
        return (False, f"unknown scheme {scheme}")
    if len(lines) != 4:
        return (False, f"expected 4 lines, got {len(lines)}")

    ends = [_last_word(ln) for ln in lines]
    if any(e is None for e in ends):
        return (False, "a line had no end word")

    # Every required group must all-pairs rhyme.
    for group in SCHEME_GROUPS[scheme]:
        gws = [ends[i - 1] for i in group]
        # all distinct words (repeating a word is not rhyming)
        if len(set(gws)) != len(gws):
            return (False, f"lines {group} repeat an end word ({gws})")
        for a in range(len(gws)):
            for b in range(a + 1, len(gws)):
                rhymes, verifiable = _words_rhyme(gws[a], gws[b])
                if not verifiable:
                    return (False, f"lines {group} unverifiable rhyme ({gws[a]}/{gws[b]})")
                if not rhymes:
                    return (False, f"lines {group} don't rhyme ({gws[a]}/{gws[b]})")

    # Free lines (X) should NOT rhyme with the A-group — enforce for XAXA so we
    # don't accidentally keep an AAAA that we labeled XAXA.
    for free_idx in SCHEME_FREE.get(scheme, []):
        fw = ends[free_idx - 1]
        for group in SCHEME_GROUPS[scheme]:
            for gi in group:
                rhymes, verifiable = _words_rhyme(fw, ends[gi - 1])
                if verifiable and rhymes:
                    return (False, f"free line {free_idx} rhymes with A-line {gi} ({fw}/{ends[gi-1]})")

    return (True, "ok")


def find_banned(text):
    """Return the list of banned words/phrases present in text (whole-word match)."""
    low = text.lower()
    hits = []
    for bw in BANNED_WORDS:
        if " " in bw:  # multi-word phrase e.g. "soldier of truth"
            if bw in low:
                hits.append(bw)
        else:
            if re.search(rf"\b{re.escape(bw)}\b", low):
                hits.append(bw)
    return hits


def validate_example(ex):
    """ex = {"scheme", "sections": [{"label","lines"}...], "output": str, ...}

    Returns (accepted: bool, reason: str). Accepted iff EVERY rhymed section
    satisfies the target scheme AND no banned word appears anywhere in output.
    """
    banned = find_banned(ex.get("output", ""))
    if banned:
        return (False, f"banned word(s): {sorted(set(banned))}")

    scheme = ex["scheme"]
    checked_any = False
    for sec in ex["sections"]:
        label = sec["label"]
        # only 4-line rhymed blocks are checked; skip a 1-line intro if present
        if not label.startswith(("Verse", "Hook", "Bridge")):
            continue
        lines = [l for l in sec["lines"] if l.strip()]
        if len(lines) != 4:
            return (False, f"section '{label}' has {len(lines)} lines (need 4)")
        ok, reason = check_section(lines, scheme)
        if not ok:
            return (False, f"section '{label}': {reason}")
        checked_any = True

    if not checked_any:
        return (False, "no rhymed sections found")
    return (True, "ok")


if __name__ == "__main__":
    # Quick self-test against hand-built cases.
    good_aabb = {
        "scheme": "AABB",
        "output": "",
        "sections": [{"label": "Verse 1", "lines": [
            "I count the blocks on the walk back home",
            "Same cracked curb where I used to roam",
            "Momma kept the porch light on past nine",
            "Told me hold the line and I'd be fine",
        ]}],
    }
    bad_second_couplet = {
        "scheme": "AABB",
        "output": "",
        "sections": [{"label": "Verse 1", "lines": [
            "I count the blocks on the walk back home",
            "Same cracked curb where I used to roam",
            "Momma kept the porch light on past nine",
            "Told me hold on tight and I'd be safe",   # nine/safe don't rhyme
        ]}],
    }
    same_word = {
        "scheme": "AABB",
        "output": "",
        "sections": [{"label": "Verse 1", "lines": [
            "I walk back home", "I walk back home",   # identical -> fail
            "past nine", "hold the line",
        ]}],
    }
    banned_ex = {
        "scheme": "AABB",
        "output": "the fire in me",
        "sections": [{"label": "Verse 1", "lines": [
            "home", "roam", "nine", "line",
        ]}],
    }
    for name, ex in [("good_aabb", good_aabb), ("bad_second_couplet", bad_second_couplet),
                     ("same_word", same_word), ("banned", banned_ex)]:
        print(name, "->", validate_example(ex))
