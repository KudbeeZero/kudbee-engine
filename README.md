<!-- badges -->
<div align="center">

![Kudbee](https://img.shields.io/badge/Kudbee-Lyric%20Server-blue)
![Python](https://img.shields.io/badge/Python-3.10%2B-brightgreen)
![GPU](https://img.shields.io/badge/GPU-RTX%20PRO%206000-orange)

</div>

# Kudbee Lyric Server

**A self-hosted LLM platform for fine-tuning and serving custom lyric-writing models.** Train Qwen2.5-14B to write lyrics in your personal style using LoRA adapters. Deploy on Lightning Studio or your own GPU.

---

## What You Can Do

- **Fine-tune a lyric model** → Teach Qwen2.5-14B your unique writing style (2–4 hours on RTX PRO 6000)
- **Run inference** → Generate lyrics via REST API or CLI
- **Swap profiles** → Hot-load different trained adapters without restarting the server
- **Train on Colab** → Use free T4 GPU (8–12 hours, requires QLoRA quantization)
- **Monitor & control** → TUI dashboard, streaming logs, VRAM meter

---

## Quick Start (5 minutes)

### 1. Clone & Setup
```bash
cd /teamspace/studios/this_studio
git clone <this-repo> hermes-lyric-server
cd hermes-lyric-server

# Install dependencies (already in Studio env)
pip install torch transformers peft trl datasets accelerate litserve
```

### 2. Train Your First Adapter
The easiest way is via the **Claude Code sub-agent**:

```bash
# In Claude Code IDE:
/agents kudbee-trainer

# Or just ask:
# "Train the lyric model on the sample dataset for 2 epochs"
```

**Or do it manually:**
```bash
cd training

# Validate the sample dataset
python prep_data.py --in data/lyrics.sample.jsonl --out data/lyrics.jsonl

# Train (full-precision LoRA, needs ~40GB free VRAM)
python train_lora.py --data data/lyrics.jsonl --epochs 3

# Or use QLoRA if the server is running (4-bit, ~15GB)
python train_lora.py --data data/lyrics.jsonl --epochs 3 --qlora

# Test the adapter
python infer_adapter.py --adapter adapters/kudbee-lyrics --prompt "Write a verse about midnight."
```

**Expected training time:** 2–4 hours on RTX PRO 6000

---

## 3. Start the Server
```bash
cd /teamspace/studios/this_studio/hermes-lyric-server

# Start the LitServe server (port 8000)
./run-server.sh

# Or use the Control Center TUI
./kudbee.py
```

### 4. Test the API
```bash
# Get health status (no auth required)
curl http://localhost:8000/health

# Generate lyrics (requires Bearer token from .token_env)
curl -X POST http://localhost:8000/predict \
  -H "Authorization: Bearer $(cat .token_env)" \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Write a hook about late-night city lights",
    "profile": "dom-shady",
    "max_tokens": 200
  }'
```

Response:
```json
{
  "output": "[Hook]\nCar lights blur into one long stream,\nCounting reflections of my dream...\n..."
}
```

---

## Architecture

### Server (`server.py`)
- **LitServe** (port 8000): handles `/predict`, `/predict_stream`, `/health`
- **Hot-swap profiles**: Load different LoRA adapters per request (no restart)
- **2 workers × 2 GPUs**: Each loads ~29GB of active model
- **Bearer token auth**: Stored in `.token_env` (not tracked)

### Data Pipeline
```
Your Raw Lyrics (JSONL)
         ↓
    prep_data.py (validate + normalize)
         ↓
    train_lora.py (LoRA fine-tune, 2–4 hrs)
         ↓
    adapters/kudbee-lyrics/ (trained LoRA weights)
         ↓
    infer_adapter.py (test)
         ↓
    kudbee.toml (integrate into server profile)
         ↓
    Server /predict endpoint (live inference)
```

### Key Files

| File | Purpose |
|------|---------|
| `server.py` | LitServe REST API + model manager |
| `kudbee.py` | Control Center TUI (status, profile picker, live console) |
| `kudbee.toml` | Profile definitions + generation params (hot-reloaded per request) |
| `training/train_lora.py` | SFTTrainer + PEFT LoRA fine-tuning script |
| `training/prep_data.py` | JSONL data validation & normalization |
| `training/infer_adapter.py` | Load adapter + generate samples for testing |
| `run-server.sh` | Supervisor: auto-restart on crash + port guard |
| `restart.sh` | Clean stop + start (use after code changes) |
| `watchdog.sh` | Monitor: health checks + VRAM alerts |

---

## Training Deep Dive

### Three Ways to Train

#### A. Google Colab (Free T4, 8–12 hours)
Open the starter notebook:
**[Kudbee Training on Colab](https://colab.research.google.com/drive/placeholder)**

Steps:
1. Install deps
2. Upload your JSONL dataset (or use sample)
3. Run `prep_data.py`
4. Train with `--qlora` (4-bit, required for T4)
5. Download the adapter

#### B. Local RTX PRO 6000 (2–4 hours, full-precision LoRA)
```bash
cd training

# If server is running, stop it first
cd .. && ./restart.sh && cd training

# Train (full-precision, uses ~40GB VRAM)
python train_lora.py --data data/lyrics.jsonl --epochs 3

# Test
python infer_adapter.py --adapter adapters/kudbee-lyrics --prompt "..."
```

#### C. Local RTX PRO 6000 with Running Server (6–8 hours, QLoRA)
```bash
cd training

# Server stays running; use QLoRA (4-bit, ~15GB)
python train_lora.py --data data/lyrics.jsonl --epochs 3 --qlora
```

### Training Hyperparameters

```bash
python train_lora.py \
  --data data/lyrics.jsonl \              # JSONL dataset (required)
  --epochs 3 \                            # Number of passes (2–5 typical)
  --lr 2e-4 \                             # Learning rate (1e-4 to 5e-4)
  --batch 1 \                             # Per-device batch size
  --grad-accum 8 \                        # Gradient accumulation steps
  --max-seq 2048 \                        # Max sequence length (tokens)
  --rank 16 \                             # LoRA rank (higher = more expressive)
  --alpha 32 \                            # LoRA scale factor
  --qlora                                 # 4-bit quantization (saves ~70% VRAM)
```

### Data Format (JSONL)

Each line is a JSON object:
```json
{
  "instruction": "Write a verse about summer nights in the Dom Shady style.",
  "input": "Theme: nostalgia, upbeat tempo",
  "output": "[Verse]\nWarm nights and city lights...\n..."
}
```

- **instruction** (required): Task description
- **input** (optional): Additional context
- **output** (required): Target lyric text with section tags (`[Verse]`, `[Hook]`, `[Bridge]`, etc.)

### Expected Training Times

| Hardware | Mode | Data Size | Time |
|----------|------|-----------|------|
| RTX PRO 6000 | Full LoRA | 100 examples | 2–4 hrs |
| RTX PRO 6000 | QLoRA | 100 examples | 6–8 hrs |
| RTX 4090 | QLoRA | 100 examples | 30 min–1 hr |
| Colab T4 | QLoRA | 50 examples | 8–12 hrs |
| Colab A100 | Full LoRA | 200 examples | 2–3 hrs |

---

## Validation & Testing

### 1. Inference (Test Trained Adapter)
```bash
cd training

python infer_adapter.py \
  --adapter adapters/kudbee-lyrics \
  --prompt "Write a hook about midnight pizza runs." \
  --max-new 300
```

### 2. Batch Validation (Multiple Prompts)
```bash
# Test multiple prompts to check consistency
cat > test_prompts.txt << 'EOF'
Write a verse about late nights in your style.
Write a hook with a "fading / trading" rhyme scheme.
Write a bridge that shifts from anger to acceptance.
EOF

while read prompt; do
  python infer_adapter.py \
    --adapter adapters/kudbee-lyrics \
    --prompt "$prompt"
done < test_prompts.txt
```

### 3. Quality Checklist

Review adapter output for:
- ✓ **Style consistency**: Matches target voice/cadence
- ✓ **Section tags**: Uses `[Verse]`, `[Hook]`, etc. correctly
- ✓ **Rhyme & flow**: Natural cadence and rhyme scheme
- ✓ **Coherence**: Thematically consistent and on-topic

### 4. Integration Testing (Live Server)
```bash
# Start server
./run-server.sh

# Test via API with your profile
curl -X POST http://localhost:8000/predict \
  -H "Authorization: Bearer $(cat .token_env)" \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Write a verse about mystery.",
    "profile": "dom-shady"
  }'
```

---

## Next Steps After Training

1. **Gather more data** — Collect 50–200 high-quality examples (5 examples will overfit)
2. **Validate quality** — Run inference on diverse test prompts
3. **Integrate** — Update `kudbee.toml` with your trained adapter
4. **A/B test** — Compare base model vs. fine-tuned side-by-side
5. **Iterate** — Collect user feedback, add more training examples, retrain

---

## Operations

### Start/Stop

```bash
# Start the server
./run-server.sh

# Stop gracefully
touch STOP

# Restart after code changes
./restart.sh
```

### Control Center TUI

```bash
./kudbee.py
```

Features:
- Real-time VRAM meter
- Active profile display
- Streaming generation console
- Profile switcher
- Settings live-edit

### CLI Chat

```bash
./lyric-chat.py --once "Write a verse about summer."

./lyric-chat.py --save output.txt  # Save all responses

./lyric-chat.py --public  # Share endpoint (ngrok tunnel)
```

### Monitoring

```bash
# Watch server logs
tail -f server.log

# Check GPU status
nvidia-smi -l 1

# Monitor watchdog
tail -f watchdog.log
```

---

## API Reference

### `POST /predict`
**Generate lyrics** (requires Bearer token)

Request:
```json
{
  "prompt": "Write a hook about late nights.",
  "profile": "dom-shady",
  "max_tokens": 250,
  "temperature": 0.8,
  "top_p": 0.95
}
```

Response:
```json
{
  "output": "[Hook]\nLate nights blur into morning light...\n..."
}
```

### `POST /predict_stream`
**Stream lyrics** (line-by-line newline-delimited JSON)

Same request format; response is streamed chunks:
```
{"chunk": "[Hook]\n"}
{"chunk": "Late nights blur into morning light...\n"}
{"chunk": "...\n"}
```

### `GET /health`
**Health check** (no auth required)

Response:
```json
{
  "status": "ok",
  "model": "Qwen/Qwen2.5-14B-Instruct",
  "profile": "dom-shady",
  "adapter": "training/adapters/kudbee-lyrics"
}
```

---

## Troubleshooting

### Training: Out of Memory (OOM)
**RTX PRO 6000 (full-precision LoRA):**
- Stop server: `./restart.sh` then wait 10s
- Reduce `--batch` from 1 to … 1 (already minimum)
- Use `--qlora` (4-bit quantization)

**Colab T4:**
- Always use `--qlora` (required)
- Reduce `--epochs` from 3 to 1
- Train on fewer examples

### Server Won't Start
```bash
# Check port 8000
lsof -i :8000

# Kill any lingering process
pkill -f "hermes-lyric-server/server.py"

# Wait 5 seconds (port release delay)
sleep 5

# Restart
./run-server.sh
```

### Model Output is Nonsensical
- **Too few examples** (< 20): Overfit expected. Gather more data.
- **Poor examples**: Review training data for quality & consistency.
- **Bad hyperparameters**: Reduce learning rate (2e-4 → 1e-4) or epochs (3 → 1.5)

### API Returns 401 Unauthorized
```bash
# Check token
cat .token_env

# Verify in request
curl -H "Authorization: Bearer $(cat .token_env)" http://localhost:8000/health
```

---

## VRAM Reference

| Component | VRAM |
|-----------|------|
| Qwen2.5-14B (bfloat16) | ~29GB per worker |
| 2 workers × 2 GPUs | ~58GB total |
| RTX PRO 6000 capacity | ~97GB |
| Free space during inference | ~40GB |
| Full LoRA training | ~35–45GB |
| QLoRA training (4-bit) | ~12–18GB |

---

## Installation & Environment

### Requirements
- **Python:** 3.10+
- **CUDA:** 11.8+ (or CPU fallback, slow)
- **GPU:** RTX PRO 6000 (97GB), RTX 4090 (24GB), or Colab T4 (16GB)
- **Storage:** ~100GB (base model weights + adapters)

### Dependencies
```
torch>=2.0
transformers>=4.36
peft>=0.7
trl>=0.7
datasets>=2.14
accelerate>=0.24
litserve>=0.2
bitsandbytes>=0.41  # For QLoRA
```

All are pre-installed in the Lightning Studio environment.

---

## Contributing

Found a bug? Have a training tip? Open an issue or PR.

---

## Resources

- **Qwen2.5-14B-Instruct:** https://huggingface.co/Qwen/Qwen2.5-14B-Instruct
- **PEFT (LoRA):** https://github.com/huggingface/peft
- **TRL (SFTTrainer):** https://github.com/huggingface/trl
- **LitServe:** https://github.com/Lightning-AI/litserve
- **Training Guide:** [training/README.md](training/README.md)
- **Colab Notebook:** [Starter template](https://colab.research.google.com/drive/placeholder)

---

## License

[Your License Here]

---

**Built for HERMES. Lyric-tuning made simple.**
