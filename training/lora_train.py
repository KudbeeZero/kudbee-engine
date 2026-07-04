#!/usr/bin/env python3
"""LoRA fine-tuning for Qwen2.5-14B on lyric training data.

Fast path: Use existing generated/distilled training data. Train immediately.
Target: <4 hours training on RTX PRO 6000 → save checkpoint.
"""

import json
import torch
from pathlib import Path
from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
from datasets import Dataset
from transformers import TrainingArguments, Trainer, DataCollatorForLanguageModeling

HERE = Path(__file__).resolve().parent
TRAINING_DATA = HERE / "distill" / "training_data.jsonl"
OUTPUT_DIR = HERE / "adapters" / "lora_v1"

def load_training_data():
    """Load JSONL training data."""
    examples = []
    with open(TRAINING_DATA) as f:
        for line in f:
            if line.strip():
                ex = json.loads(line)
                # Format: instruction + input + output as single text
                text = f"{ex['instruction']}\n{ex['input']}\n{ex['output']}"
                examples.append({"text": text})
    return examples

def tokenize_function(examples, tokenizer):
    """Tokenize examples."""
    return tokenizer(
        examples["text"],
        truncation=True,
        max_length=512,
        padding="max_length",
        return_tensors="pt"
    )

def train():
    """Train LoRA adapter on RTX PRO 6000."""
    print("[lora] Loading model + tokenizer...")

    model_name = "Qwen/Qwen2.5-14B-Instruct"
    tokenizer = AutoTokenizer.from_pretrained(model_name, trust_remote_code=True)
    tokenizer.pad_token = tokenizer.eos_token

    # Load with 4-bit quantization (fit on VRAM)
    bnb_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_use_double_quant=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=torch.bfloat16
    )

    model = AutoModelForCausalLM.from_pretrained(
        model_name,
        quantization_config=bnb_config,
        device_map="auto",
        trust_remote_code=True,
        attn_implementation="flash_attention_2"
    )
    model = prepare_model_for_kbit_training(model)

    # LoRA config
    lora_config = LoraConfig(
        r=8,
        lora_alpha=32,
        target_modules=["q_proj", "v_proj"],
        lora_dropout=0.05,
        bias="none",
        task_type="CAUSAL_LM"
    )
    model = get_peft_model(model, lora_config)
    print("[lora] Model ready")

    # Load training data
    print("[lora] Loading training data...")
    examples = load_training_data()
    print(f"[lora] {len(examples)} examples loaded")

    dataset = Dataset.from_dict({
        "text": [ex["text"] for ex in examples]
    })

    # Tokenize
    tokenized = dataset.map(
        lambda ex: tokenize_function(ex, tokenizer),
        batched=True,
        remove_columns=["text"]
    )

    # Training
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    training_args = TrainingArguments(
        output_dir=str(OUTPUT_DIR),
        num_train_epochs=3,
        per_device_train_batch_size=4,
        gradient_accumulation_steps=4,
        learning_rate=3e-4,
        lr_scheduler_type="cosine",
        num_warmup_steps=10,
        logging_steps=10,
        save_steps=50,
        bf16=True,
        remove_unused_columns=False,
    )

    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=tokenized,
        data_collator=DataCollatorForLanguageModeling(tokenizer, mlm=False),
    )

    print("[lora] Training starting...")
    trainer.train()

    print(f"[lora] Saving checkpoint to {OUTPUT_DIR}...")
    model.save_pretrained(str(OUTPUT_DIR))
    tokenizer.save_pretrained(str(OUTPUT_DIR))

    print("[lora] ✅ Training complete!")
    print(f"[lora] Checkpoint saved to {OUTPUT_DIR}")

    return OUTPUT_DIR

if __name__ == "__main__":
    train()
