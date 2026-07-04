#!/usr/bin/env python
"""Validate + normalize a lyric dataset before training.

Checks each JSONL row has the required fields, non-empty output, and reports
token-length stats so you can pick --max-seq. Writes a cleaned copy.

Usage:
    python prep_data.py --in data/lyrics.raw.jsonl --out data/lyrics.jsonl
"""
import argparse, json, sys
from pathlib import Path

REQUIRED = ("instruction", "output")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="inp", required=True)
    ap.add_argument("--out", dest="out", required=True)
    args = ap.parse_args()

    src = Path(args.inp)
    if not src.exists():
        sys.exit(f"[prep] not found: {src}")

    kept, dropped = [], 0
    for i, line in enumerate(src.open(), 1):
        line = line.strip()
        if not line:
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as e:
            print(f"[prep] line {i}: bad JSON ({e}) — dropped")
            dropped += 1
            continue
        if not all(row.get(k, "").strip() for k in REQUIRED):
            print(f"[prep] line {i}: missing {REQUIRED} — dropped")
            dropped += 1
            continue
        kept.append({
            "instruction": row["instruction"].strip(),
            "input": row.get("input", "").strip(),
            "output": row["output"].strip(),
        })

    if not kept:
        sys.exit("[prep] nothing valid to write")

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w") as f:
        for r in kept:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    lens = [len(r["instruction"]) + len(r["input"]) + len(r["output"]) for r in kept]
    print(f"[prep] kept {len(kept)}, dropped {dropped} -> {out}")
    print(f"[prep] char length: min={min(lens)} max={max(lens)} avg={sum(lens)//len(lens)}")
    print(f"[prep] (rough token estimate = chars/4; pick --max-seq above max/4)")


if __name__ == "__main__":
    main()
