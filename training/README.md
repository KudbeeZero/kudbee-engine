# Kudbee Training — Complete Guide

Fine-tune **Qwen2.5-14B-Instruct** to write lyrics in your personal style using LoRA/QLoRA adapters. This guide covers T4 GPU setups (Google Colab), local RTX PRO 6000 training, inference, validation, and model integration.

**Expected training time:** 2–4 hours (depending on data size and hardware)

---

## Quick Overview

**What you're doing:** Training a small LoRA adapter (~100MB) that teaches the base Kudbee model to write lyrics in *your* style. The base weights stay frozen; the adapter layers capture your voice. After training, you test the adapter, then merge it into the server.

**Three paths:**
1. **Google Colab (free T4)** — Cloud training, limited VRAM, 8–12 hours
2. **Local RTX PRO 6000** — Studio training, ~97GB VRAM, 2–4 hours
3. **Manual scripts** — Full control, both platforms

---

## 1. Google Colab (Free T4 GPU Setup)

### a. Open the Notebook

Click here to open the starter Colab notebook:
**[Kudbee Lyric Training on Colab](https://colab.research.google.com/drive/placeholder-colab-id)**

*(If the link doesn't work, you can create a new notebook and copy the cells below.)*

### b. Notebook Cells (Step-by-Step)

**Cell 1: Install dependencies**
```python
!pip install torch transformers peft trl datasets bitsandbytes accelerate -q
```

**Cell 2: Authenticate & download training scripts**
```python
import subprocess
subprocess.run(
    "git clone https://github.com/your-org/hermes-lyric-server.git",
    shell=True, check=True
)
%cd hermes-lyric-server/training
!ls -la
```

**Cell 3: Prepare your data**
If you're using the sample dataset:
```python
!python prep_data.py --in data/lyrics.sample.jsonl --out data/lyrics.jsonl
```

Or upload your own JSONL file to Colab and prep it:
```python
from google.colab import files
uploaded = files.upload()
dataset_file = list(uploaded.keys())[0]
!python prep_data.py --in {dataset_file} --out data/lyrics.jsonl
```

**Cell 4: Train on T4 (QLoRA, 4-bit quantized)**
T4 GPUs have ~15GB VRAM. Use QLoRA (4-bit quantization) to fit training:
```python
!python train_lora.py \
  --data data/lyrics.jsonl \
  --epochs 2 \
  --batch 1 \
  --grad-accum 4 \
  --qlora
```

Expected output:
```
[train] 5 examples from data/lyrics.jsonl
[train] loading tokenizer + base model: Qwen/Qwen2.5-14B-Instruct  (qlora=True)
[train] starting …
... (training progress, ~6-12 hours on T4)
[train] done. adapter saved to adapters/kudbee-lyrics
```

**Cell 5: Validate the trained model**
```python
!python infer_adapter.py \
  --adapter adapters/kudbee-lyrics \
  --prompt "Write a verse about late-night city lights in your unique style."
```

**Cell 6: Download the adapter**
```python
import shutil
shutil.make_archive('kudbee-lyrics-adapter', 'zip', 'adapters')
files.download('kudbee-lyrics-adapter.zip')
```

---

## 2. Local Training (RTX PRO 6000, Lightning Studio)

### a. Prepare Your Data

First, validate and normalize your lyric dataset (JSONL format):

```bash
cd /teamspace/studios/this_studio/hermes-lyric-server/training

# Check the sample format first
cat data/lyrics.sample.jsonl | head -1 | python -m json.tool

# If you have raw lyrics, run:
python prep_data.py --in data/lyrics.raw.jsonl --out data/lyrics.jsonl

# Expected output:
# [prep] kept 100, dropped 3 -> data/lyrics.jsonl
# [prep] char length: min=245 max=1247 avg=650
# [prep] (rough token estimate = chars/4; pick --max-seq above max/4)
```

**Data Format (JSONL — one JSON object per line):**
```json
{
  "instruction": "Write a hook about summer nights.",
  "input": "Theme: nostalgia, upbeat",
  "output": "[Hook]\nWarm nights, memories ignite,\nDancing under city lights…"
}
```

- `instruction` (required) — the task for the model (e.g., "Write a verse about …")
- `input` (optional) — additional context (e.g., "Theme: X", "Mood: Y")
- `output` (required) — the target lyric text (use section tags: `[Verse]`, `[Hook]`, `[Bridge]`, etc.)

**Token length note:** The rough estimate is `chars / 4`. If your max char length is 2000, use `--max-seq 1024` (2000/4 + buffer).

### b. Choose a Training Mode

**Mode 1: Full-Precision LoRA (faster, ~35–45GB VRAM)**

Stop the running Kudbee server to free VRAM:
```bash
cd /teamspace/studios/this_studio/hermes-lyric-server
./restart.sh  # Stop the server gracefully
```

Then train:
```bash
cd training
python train_lora.py \
  --data data/lyrics.jsonl \
  --epochs 3 \
  --lr 2e-4 \
  --batch 1 \
  --grad-accum 8 \
  --rank 16
```

**Mode 2: QLoRA (4-bit, ~12–18GB VRAM, runs alongside the server)**

Keep the server running:
```bash
cd /teamspace/studios/this_studio/hermes-lyric-server/training
python train_lora.py \
  --data data/lyrics.jsonl \
  --epochs 3 \
  --qlora
```

### c. Training Parameters Explained

| Parameter | Default | Explanation |
|-----------|---------|-------------|
| `--data` | required | Path to JSONL training dataset |
| `--epochs` | 3.0 | Number of passes over the data (2–5 recommended; more data = fewer epochs) |
| `--lr` | 2e-4 | Learning rate (2e-4 works well for 14B models) |
| `--batch` | 1 | Batch size per device (increase if you have VRAM; 1 is safe) |
| `--grad-accum` | 8 | Gradient accumulation steps (higher = larger effective batch) |
| `--max-seq` | 2048 | Max sequence length (must fit full examples in tokens) |
| `--rank` | 16 | LoRA rank (higher = more expressive, more VRAM; 16 is standard) |
| `--alpha` | 32 | LoRA scaling (alpha/rank = scale factor; 32/16 = 2.0) |
| `--qlora` | off | 4-bit quantization (saves ~70% VRAM; use if training alongside server) |

### d. Monitor Training

While training runs:
```bash
# In a separate terminal, watch the loss curve
tail -f server.log

# Or stream the training output
watch -n 2 'tail -20 training_output.txt'
```

Training takes **2–4 hours** on RTX PRO 6000 (RTX 4090: 30 min–1 hr, T4: 8–12 hrs).

---

## 3. Inference & Validation

### a. Test the Trained Adapter

After training completes, test your new adapter:

```bash
cd /teamspace/studios/this_studio/hermes-lyric-server/training

python infer_adapter.py \
  --adapter adapters/kudbee-lyrics \
  --prompt "Write a hook about midnight pizza runs in your signature style."
```

**Output example:**
```
=== Kudbee (fine-tuned) ===

[Hook]
Midnight runs, heartburn's second thought,
Greasy box of memories I've bought.
Cold slice never tastes the same,
When you're alone playing your own game.
```

### b. Batch Validation (Multiple Prompts)

Validate against 5–10 test prompts to check consistency:

```bash
cat > test_prompts.txt << 'EOF'
Write a verse about late nights in your style.
Write a hook that rhymes "fading" with "trading".
Write a bridge that shifts mood from anger to acceptance.
EOF

while read prompt; do
  echo "=== $prompt ==="
  python infer_adapter.py \
    --adapter adapters/kudbee-lyrics \
    --prompt "$prompt" \
    --max-new 200
done < test_prompts.txt
```

### c. Quality Checklist

After inference, review the output for:

- **Style consistency:** Does it match your target voice/cadence?
- **Section tags:** Are `[Verse]`, `[Hook]`, `[Bridge]` used correctly?
- **Rhyme/flow:** Do the lines rhyme and flow naturally?
- **Coherence:** Is the lyric thematically coherent?

If quality is poor, consider:
- **More training data** (5 examples often overfit)
- **Fewer epochs** (reduce from 3 to 1.5 if output feels repetitive)
- **Lower learning rate** (try 1e-4 instead of 2e-4)

---

## 4. Integration into Kudbee Server

Once you're satisfied with the adapter quality, integrate it into the live server.

### a. Copy Adapter to Server Profiles

Adapters are loaded per profile in `kudbee.toml`. Add your trained adapter:

```bash
# Backup the original
cp /teamspace/studios/this_studio/hermes-lyric-server/kudbee.toml kudbee.toml.bak

# Edit kudbee.toml to add/update your profile
# (example below)
```

Edit `kudbee.toml`:
```toml
[profiles.dom-shady]
model = "Qwen/Qwen2.5-14B-Instruct"
adapter = "training/adapters/kudbee-lyrics"  # Point to your trained adapter
system_prompt = "You are Kudbee, writing in the Dom Shady style: dark, witty, paranoid humor with clear section tags."
max_tokens = 300
temperature = 0.8

[server]
active_profile = "dom-shady"
```

### b. Restart the Server

```bash
cd /teamspace/studios/this_studio/hermes-lyric-server
./restart.sh
```

### c. Test the Live Server

```bash
curl -X POST http://localhost:8000/predict \
  -H "Authorization: Bearer $(cat .token_env)" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Write a verse about mystery.", "profile": "dom-shady"}'
```

Expected response:
```json
{
  "output": "[Verse]\nLights flicker in the hallway down the stairs...\n..."
}
```

---

## 5. Files & Directory Structure

```
hermes-lyric-server/training/
├── README.md                    # This file
├── train_lora.py               # Main trainer script (SFTTrainer + PEFT LoRA)
├── prep_data.py                # Data validation & normalization
├── infer_adapter.py            # Inference script (test trained adapters)
├── data/
│   ├── lyrics.sample.jsonl     # 5 example Dom Shady lyrics (starter dataset)
│   └── lyrics.raw.jsonl        # (Your raw data — run prep_data.py on this)
├── adapters/
│   ├── kudbee-lyrics/          # Default output location for trained adapter
│   │   ├── adapter_config.json
│   │   ├── adapter_model.bin
│   │   ├── tokenizer_config.json
│   │   ├── tokenizer.json
│   │   └── tokenizer.model
│   └── (other trained adapters)
└── distill/                    # (Optional knowledge distillation helpers)
```

---

## 6. Troubleshooting

### "Out of Memory (OOM)" Error

**On RTX PRO 6000 with full-precision LoRA:**
- Stop the server: `../restart.sh` then wait 10s
- Reduce batch size: `--batch 1` (already default)
- Reduce gradient accumulation: `--grad-accum 4` (from 8)
- Use QLoRA: `--qlora` (4-bit quantization)

**On Colab T4:**
- Always use `--qlora` (4-bit, required for T4)
- Reduce batch further: `--batch 1` (already default)
- Reduce epochs: `--epochs 1` (train on less data for now)

### Training Stalls or Hangs

- Check VRAM: `nvidia-smi` (should be near max during training)
- Check if data is valid: `python prep_data.py --in data/lyrics.jsonl --out data/test.jsonl`
- Increase logging frequency: add `--logging-steps 1` (already default in train_lora.py)

### Model Output is Nonsensical or Repetitive

- **Overfitting:** Reduce epochs (3 → 1.5 or 1)
- **Underfitting:** Increase data (need 50+ examples for robust generalization; 5 examples is toy scale)
- **Bad learning rate:** Lower from 2e-4 to 1e-4 if output degrades
- **Poor examples:** Review your training data for quality

### Adapter Doesn't Load into Server

- Verify adapter path exists: `ls -la training/adapters/kudbee-lyrics/adapter_model.bin`
- Check `kudbee.toml` syntax: `python -c "import tomllib; tomllib.load(open('kudbee.toml'))"`
- Ensure base model matches in kudbee.toml: `model = "Qwen/Qwen2.5-14B-Instruct"`

---

## 7. Next Steps After Training

1. **Validate quality** — Run inference on 5–10 test prompts (§3)
2. **Gather more data** — Move beyond 5 examples; aim for 50–200 high-quality examples
3. **Integrate into server** — Update `kudbee.toml` and restart (§4)
4. **A/B test** — Compare base model vs. fine-tuned adapter side-by-side
5. **Iterate** — Collect user feedback, add more training examples, retrain

---

## Automated Training (Claude Code Sub-Agent)

If you're using Claude Code, you can delegate training to the `kudbee-trainer` sub-agent:

```bash
# In Claude Code IDE, type:
/agents kudbee-trainer

# Or describe your training task:
# "Train the lyric model on my custom dataset. I have 50 examples in data/my-lyrics.jsonl"
```

The agent will:
- Prepare your data
- Choose optimal hyperparameters
- Monitor VRAM and GPU
- Test the adapter
- Integrate it into the server

---

## Resources

- **Qwen2.5-14B-Instruct:** https://huggingface.co/Qwen/Qwen2.5-14B-Instruct
- **PEFT (LoRA):** https://github.com/huggingface/peft
- **TRL (SFTTrainer):** https://github.com/huggingface/trl
- **Colab Notebook:** [Starter template](https://colab.research.google.com/drive/placeholder)
- **HERMES Docs:** `/teamspace/studios/this_studio/hermes-lyric-server/docs/`

---

## VRAM Quick Reference

| Setup | Total VRAM | Base Model | Training Space | Mode |
|-------|-----------|-----------|-----------------|------|
| RTX PRO 6000 | 97GB | ~29GB × 2 workers | ~40GB | Full LoRA or QLoRA |
| RTX 4090 | 24GB | ~12GB | ~12GB | QLoRA only |
| Colab T4 | 16GB (8GB free) | ~14GB | ~2GB | QLoRA only |
| Colab A100 | 40GB (20GB free) | ~14GB | ~26GB | Full LoRA |

---

## Common Parameters for Different Data Sizes

| # Training Examples | Recommended Epochs | Batch | Learning Rate | Notes |
|---------------------|------------------|-------|----------------|-------|
| 5–20 | 1.0 | 1 | 1e-4 | Toy scale; expect overfitting |
| 20–100 | 2.0 | 1 | 2e-4 | Small; monitor for overfitting |
| 100–500 | 3.0 | 2 | 2e-4 | Sweet spot; balanced training |
| 500+ | 1.0–2.0 | 2–4 | 1e-4 | Large; reduce epochs to avoid memorization |

---

**Questions?** Check the main CLAUDE.md or ask the kudbee-trainer agent.
