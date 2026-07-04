#!/usr/bin/env python
"""Kudbee LoRA fine-tune — teach Qwen2.5-14B-Instruct the Kudbee lyric style.

Reads a JSONL dataset of {instruction, input, output} rows, formats each into the
Qwen chat template (same template the server serves with), and trains a LoRA adapter.
The base weights are never modified — output is a small adapter you merge or load.

Usage:
    python train_lora.py --data data/lyrics.sample.jsonl --epochs 3
    python train_lora.py --data data/lyrics.jsonl --epochs 3 --qlora   # 4-bit, less VRAM

Defaults are tuned for the RTX PRO 6000 (~97GB): full-precision LoRA, no quantization.
Use --qlora only if you're also serving models and need to spare VRAM.
"""
import argparse, json, os, sys
from pathlib import Path

BASE_MODEL = "Qwen/Qwen2.5-14B-Instruct"
HERE = Path(__file__).resolve().parent
DEFAULT_OUT = HERE / "adapters" / "kudbee-lyrics"

SYSTEM_PROMPT = (
    "You are Kudbee, a lyric-writing engine. You write vivid, rhythmic song "
    "lyrics with clear section tags like [Verse], [Hook], [Pre-Hook], [Bridge]. "
    "Match the requested style, cadence, and theme."
)


def build_example(row, tokenizer):
    """Turn one {instruction,input,output} row into a chat-templated training string."""
    user = row["instruction"].strip()
    if row.get("input"):
        user += "\n\n" + row["input"].strip()
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user},
        {"role": "assistant", "content": row["output"].strip()},
    ]
    text = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=False)
    return {"text": text}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True, help="JSONL with instruction/input/output rows")
    ap.add_argument("--base", default=BASE_MODEL)
    ap.add_argument("--out", default=str(DEFAULT_OUT))
    ap.add_argument("--epochs", type=float, default=3.0)
    ap.add_argument("--lr", type=float, default=2e-4)
    ap.add_argument("--batch", type=int, default=1)
    ap.add_argument("--grad-accum", type=int, default=8)
    ap.add_argument("--max-seq", type=int, default=2048)
    ap.add_argument("--rank", type=int, default=16)
    ap.add_argument("--alpha", type=int, default=32)
    ap.add_argument("--qlora", action="store_true", help="4-bit quantized base (saves VRAM)")
    args = ap.parse_args()

    data_path = Path(args.data)
    if not data_path.exists():
        sys.exit(f"[train] dataset not found: {data_path}")
    n_rows = sum(1 for _ in data_path.open())
    if n_rows == 0:
        sys.exit(f"[train] dataset is empty: {data_path}")
    print(f"[train] {n_rows} examples from {data_path}")

    import torch
    from datasets import load_dataset
    from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
    from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
    from trl import SFTConfig, SFTTrainer

    print(f"[train] loading tokenizer + base model: {args.base}  (qlora={args.qlora})")
    tokenizer = AutoTokenizer.from_pretrained(args.base)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    model_kwargs = dict(torch_dtype=torch.bfloat16, device_map="auto")
    if args.qlora:
        model_kwargs["quantization_config"] = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_compute_dtype=torch.bfloat16,
            bnb_4bit_use_double_quant=True,
        )
    model = AutoModelForCausalLM.from_pretrained(args.base, **model_kwargs)
    model.config.use_cache = False
    if args.qlora:
        model = prepare_model_for_kbit_training(model)

    lora = LoraConfig(
        r=args.rank, lora_alpha=args.alpha, lora_dropout=0.05, bias="none",
        task_type="CAUSAL_LM",
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj",
                        "gate_proj", "up_proj", "down_proj"],
    )
    model = get_peft_model(model, lora)
    model.print_trainable_parameters()

    raw = load_dataset("json", data_files=str(data_path), split="train")
    ds = raw.map(lambda r: build_example(r, tokenizer), remove_columns=raw.column_names)

    cfg = SFTConfig(
        output_dir=args.out,
        num_train_epochs=args.epochs,
        per_device_train_batch_size=args.batch,
        gradient_accumulation_steps=args.grad_accum,
        learning_rate=args.lr,
        max_length=args.max_seq,
        lr_scheduler_type="cosine",
        warmup_ratio=0.03,
        logging_steps=1,
        save_strategy="epoch",
        bf16=True,
        report_to="none",
        packing=False,
    )
    trainer = SFTTrainer(model=model, args=cfg, train_dataset=ds, processing_class=tokenizer)

    print("[train] starting …")
    trainer.train()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    trainer.save_model(str(out))
    tokenizer.save_pretrained(str(out))
    print(f"[train] done. adapter saved to {out}")
    print("[train] test it:  python training/infer_adapter.py --adapter", out)


if __name__ == "__main__":
    main()
