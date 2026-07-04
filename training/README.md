# Kudbee Training

LoRA / QLoRA fine-tuning of `Qwen/Qwen2.5-14B-Instruct` (the model the Kudbee server
serves) to write in your target lyric style. Runs on the Studio's RTX PRO 6000 (~97GB).

Driven by the **`kudbee-trainer`** Claude Code sub-agent — just say
"train the lyric model" or invoke it via `/agents`. You can also run the scripts by hand.

## Files
- `train_lora.py` — the trainer (TRL `SFTTrainer` + PEFT LoRA).
- `prep_data.py` — validate/normalize a raw dataset. **Run this first.**
- `infer_adapter.py` — load base + trained adapter and generate a sample.
- `data/` — datasets. `lyrics.sample.jsonl` is a tiny starter in the Dom Shady style.
- `adapters/` — training outputs (LoRA adapters).

## Data format (JSONL, one object per line)
```json
{"instruction": "Write a hook about summer nights.", "input": "Theme: nostalgia", "output": "[Hook]\n..."}
```
`input` is optional. `output` should use section tags (`[Verse]`, `[Hook]`, etc.).

## Quick start
```bash
cd /teamspace/studios/this_studio/hermes-lyric-server/training

# 1. validate your data
python prep_data.py --in data/lyrics.raw.jsonl --out data/lyrics.jsonl

# 2. train (full-precision LoRA — needs ~35-45GB free VRAM)
python train_lora.py --data data/lyrics.jsonl --epochs 3

#    or QLoRA (4-bit, ~12-18GB) if the server is running and holding VRAM
python train_lora.py --data data/lyrics.jsonl --epochs 3 --qlora

# 3. test the adapter
python infer_adapter.py --adapter adapters/kudbee-lyrics --prompt "Write a verse about ..."
```

## VRAM notes
The Kudbee server uses ~58GB when both endpoints are loaded, leaving ~40GB.
- **Full-precision LoRA** on 14B is tight alongside the server → use `--qlora`, or stop
  the server first (`../restart.sh` to stop/start).
- **QLoRA** fits comfortably next to the running server.

## More data
Five hand-written examples won't generalize — they'll overfit. To scale up: gather real
lyrics into the JSONL format, or distill a larger dataset by prompting the Claude API to
generate examples in your style (ask the trainer agent to help set that up).
