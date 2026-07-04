"""Pilot batch: generate N candidates, run the rhyme+banned filter, report.

STREAMS to disk: every generated candidate is written to raw_pilot.jsonl the
instant it returns, and accepted ones to accepted.jsonl as they pass the filter.
This means a killed run loses NOTHING already generated, you can watch progress
live (`wc -l raw_pilot.jsonl`), and a crash still tells you how much was spent.

Reports: acceptance rate, per-scheme breakdown, rejection reasons, sample
accepted + rejected examples, and approximate Claude API cost. Does NOT touch the
training dataset or train anything — that's a separate, post-approval step.

Usage:
    python run_pilot.py --n 180
    python run_pilot.py --n 180 --progress-every 10
"""
import argparse
import json
from collections import Counter
from pathlib import Path

from generate import generate_one, make_client
from validate import validate_example
from packs import PATTERN_PACKS

HERE = Path(__file__).resolve().parent

# Claude API pricing (per million tokens), keyed by model. Used only for a cost
# ESTIMATE in the report — update if rates change.
PRICING = {
    "claude-haiku-4-5-20251001": (1.00, 5.00),
    "claude-sonnet-5":           (3.00, 15.00),
    "claude-fable-5":            (5.00, 25.00),
}
_DEFAULT_PRICE = (3.00, 15.00)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=180)
    ap.add_argument("--accepted-out", default=str(HERE / "accepted.jsonl"))
    ap.add_argument("--raw-out", default=str(HERE / "raw_pilot.jsonl"))
    ap.add_argument("--progress-every", type=int, default=10)
    args = ap.parse_args()

    import generate
    model = generate.MODEL
    price_in, price_out = PRICING.get(model, _DEFAULT_PRICE)
    print(f"[pilot] generating {args.n} candidates across {len(PATTERN_PACKS)} packs "
          f"with model={model} …", flush=True)
    client = make_client()

    accepted, rejected = [], []
    in_tok = out_tok = gen_errors = 0
    per_scheme_total = Counter()
    per_scheme_ok = Counter()

    # Open both output files and stream to them as we go (line-buffered + flush).
    with open(args.raw_out, "w") as rawf, open(args.accepted_out, "w") as accf:
        for i in range(args.n):
            ex = generate_one(i, client)
            rawf.write(json.dumps(ex, ensure_ascii=False) + "\n")
            rawf.flush()

            if "error" in ex:
                gen_errors += 1
            else:
                in_tok += ex["usage"]["input_tokens"]
                out_tok += ex["usage"]["output_tokens"]
                per_scheme_total[ex["scheme"]] += 1
                ok, reason = validate_example(ex)
                if ok:
                    per_scheme_ok[ex["scheme"]] += 1
                    accepted.append(ex)
                    accf.write(json.dumps({
                        "instruction": ex["instruction"],
                        "input": f"Rhyme scheme: {ex['scheme']}. Theme: {ex['theme']}.",
                        "output": ex["output"],
                    }, ensure_ascii=False) + "\n")
                    accf.flush()
                else:
                    rejected.append((ex, reason))

            done = i + 1
            if done % args.progress_every == 0 or done == args.n:
                cost = in_tok / 1e6 * price_in + out_tok / 1e6 * price_out
                print(f"[pilot] {done}/{args.n}  accepted={len(accepted)}  "
                      f"errors={gen_errors}  ~${cost:.2f}", flush=True)

    total_scored = args.n - gen_errors
    rate = (len(accepted) / total_scored * 100) if total_scored else 0.0
    cost = in_tok / 1e6 * price_in + out_tok / 1e6 * price_out

    print("\n" + "=" * 64)
    print("PILOT REPORT")
    print("=" * 64)
    print(f"generated:        {args.n}  (gen errors: {gen_errors})")
    print(f"scored:           {total_scored}")
    print(f"accepted:         {len(accepted)}")
    print(f"rejected:         {len(rejected)}")
    print(f"acceptance rate:  {rate:.1f}%")

    if gen_errors:
        # Surface the first error so a systemic failure (bad key, model name) is obvious.
        print(f"\n!! {gen_errors} generation error(s). First one:")
        with open(args.raw_out) as f:
            for line in f:
                r = json.loads(line)
                if "error" in r:
                    print("   ", r["error"][:180]); break

    print("\nper-scheme acceptance:")
    for sch in sorted(per_scheme_total):
        t, k = per_scheme_total[sch], per_scheme_ok[sch]
        print(f"  {sch:5s}  {k:3d}/{t:<3d}  ({(k/t*100 if t else 0):.0f}%)")

    print("\nrejection reasons (top):")
    reason_kinds = Counter()
    for _, reason in rejected:
        kind = reason.split("(")[0].split(":")[0].strip()
        reason_kinds[kind] += 1
    for kind, c in reason_kinds.most_common(8):
        print(f"  {c:3d}  {kind}")

    print(f"\ntokens: in={in_tok:,}  out={out_tok:,}")
    print(f"approx Claude API cost for this pilot: ${cost:.2f}")
    print(f"  (model={model}, est. rates ${price_in}/Mtok in, ${price_out}/Mtok out — token counts are exact, $ is an estimate)")

    print("\n" + "-" * 64)
    print("SAMPLE ACCEPTED (up to 4):")
    for ex in accepted[:4]:
        print(f"\n### {ex['pack_id']}  [{ex['scheme']}]  — {ex['theme']}")
        print(ex["output"])

    print("\n" + "-" * 64)
    print("SAMPLE REJECTED (up to 4, with reason):")
    for ex, reason in rejected[:4]:
        print(f"\n### {ex['pack_id']}  [{ex['scheme']}]  REJECT: {reason}")
        print(ex["output"][:300])

    print("\n" + "=" * 64)
    print(f"accepted examples written to: {args.accepted_out}")
    print(f"all raw generations written to: {args.raw_out}")
    print("NEXT: review the samples above; if good, tell me to assemble + train.")


if __name__ == "__main__":
    main()
