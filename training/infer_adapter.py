#!/usr/bin/env python
"""Load the base Qwen model + a trained LoRA adapter and generate a sample.

Usage:
    python infer_adapter.py --adapter adapters/kudbee-lyrics \
        --prompt "Write a hook about summer nights in the Kudbee style."
"""
import argparse
from pathlib import Path

BASE_MODEL = "Qwen/Qwen2.5-14B-Instruct"
SYSTEM_PROMPT = (
    "You are Kudbee, a lyric-writing engine. You write vivid, rhythmic song "
    "lyrics with clear section tags like [Verse], [Hook], [Pre-Hook], [Bridge]. "
    "Match the requested style, cadence, and theme."
)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--adapter", required=True)
    ap.add_argument("--base", default=BASE_MODEL)
    ap.add_argument("--prompt", default="Write a short verse about late-night city lights in the Kudbee style.")
    ap.add_argument("--max-new", type=int, default=300)
    args = ap.parse_args()

    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    from peft import PeftModel

    tok = AutoTokenizer.from_pretrained(args.base)
    model = AutoModelForCausalLM.from_pretrained(args.base, torch_dtype=torch.bfloat16, device_map="auto")
    model = PeftModel.from_pretrained(model, args.adapter)
    model.eval()

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": args.prompt},
    ]
    text = tok.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    inputs = tok(text, return_tensors="pt").to(model.device)
    with torch.no_grad():
        out = model.generate(**inputs, max_new_tokens=args.max_new, do_sample=True,
                             temperature=0.9, top_p=0.95)
    gen = tok.decode(out[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True)
    print("\n=== Kudbee (fine-tuned) ===\n")
    print(gen.strip())


if __name__ == "__main__":
    main()
