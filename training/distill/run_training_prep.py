#!/usr/bin/env python3
"""Generate training data at scale, FAST + CHEAP.

Goal: Get 500+ validated lyric examples in <2 hours on GPU credits.
Strategy: Use Haiku (cheapest), generate in batches, validate, assemble training JSONL.
"""

import json
import os
from pathlib import Path
import sys
from collections import Counter

from generate import generate_one, make_client, MODEL
from validate import validate_example
from packs import PATTERN_PACKS

HERE = Path(__file__).resolve().parent
ACCEPTED = HERE / "training_data.jsonl"
RAW = HERE / "raw_training_data.jsonl"

# PRICING (per million tokens)
PRICING = {
    "claude-haiku-4-5-20251001": (1.00, 5.00),
    "claude-sonnet-5": (3.00, 15.00),
}

def run_large_pilot(n_targets=500, batch_size=50):
    """Generate n_targets validated examples using Haiku."""
    print(f"[training] Generating {n_targets} validated examples (target)")
    print(f"[training] Model: {MODEL}")
    print(f"[training] Batch size: {batch_size}")

    client = make_client()
    price_in, price_out = PRICING.get(MODEL, (1.00, 5.00))

    accepted = []
    in_tok = out_tok = 0
    per_scheme = Counter()
    per_scheme_ok = Counter()

    i = 0
    with open(RAW, "w") as rawf, open(ACCEPTED, "w") as accf:
        while len(accepted) < n_targets:
            ex = generate_one(i, client)
            rawf.write(json.dumps(ex, ensure_ascii=False) + "\n")
            rawf.flush()

            if "error" not in ex:
                in_tok += ex["usage"]["input_tokens"]
                out_tok += ex["usage"]["output_tokens"]
                per_scheme[ex["scheme"]] += 1

                ok, reason = validate_example(ex)
                if ok:
                    per_scheme_ok[ex["scheme"]] += 1
                    accepted.append(ex)
                    accf.write(json.dumps({
                        "instruction": ex["instruction"],
                        "input": f"Rhyme: {ex['scheme']}, Theme: {ex['theme']}",
                        "output": ex["output"],
                    }, ensure_ascii=False) + "\n")
                    accf.flush()
                    if len(accepted) % 10 == 0:
                        cost = in_tok / 1e6 * price_in + out_tok / 1e6 * price_out
                        print(f"[training] {len(accepted)}/{n_targets} accepted  ~${cost:.2f}")

            i += 1
            if i > n_targets * 10:  # Safety: don't generate forever
                print(f"[training] Gave up after {i} tries, got {len(accepted)} accepted")
                break

    cost = in_tok / 1e6 * price_in + out_tok / 1e6 * price_out
    print("\n" + "=" * 60)
    print(f"TRAINING DATA READY")
    print("=" * 60)
    print(f"Generated: {i}")
    print(f"Accepted: {len(accepted)}")
    print(f"Acceptance rate: {(len(accepted) / i * 100):.1f}%")
    print(f"Cost: ${cost:.2f}")
    print(f"\nPer-scheme breakdown:")
    for scheme in sorted(per_scheme):
        ok = per_scheme_ok[scheme]
        total = per_scheme[scheme]
        print(f"  {scheme:5s} {ok:3d}/{total:<3d} ({(ok/total*100 if total else 0):.0f}%)")

    print(f"\nTraining files:")
    print(f"  Raw: {RAW} ({i} lines)")
    print(f"  Accepted: {ACCEPTED} ({len(accepted)} lines)")
    print("\nREADY FOR LORA TRAINING")
    return len(accepted)

if __name__ == "__main__":
    # Target: 500 examples (or use CLI arg)
    target = int(sys.argv[1]) if len(sys.argv) > 1 else 500
    count = run_large_pilot(n_targets=target)
    sys.exit(0 if count > 100 else 1)
