"""
lora_finetune.py
================
Alternative / Fast Option: LoRA / QLoRA Parameter-Efficient Fine-Tuning.

Ideal for:
  - Google Colab Free Tier (T4 GPU) or Consumer Laptops (GTX 1650/1660/RTX 3050)
  - Finetuning an existing compact foundation model (e.g. TinyLlama-1.1B-Chat, Qwen2.5-0.5B, or Gemma-2B)
  - Trains in under 45 minutes on Colab T4
  - Uses 4-bit NormalFloat quantization (bitsandbytes) + PEFT LoRA (r=16, alpha=32)

Run: python training/lora_finetune.py --base_model "TinyLlama/TinyLlama-1.1B-Chat-v1.0"
"""

import os
import sys

if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

import json
import argparse
import torch
from datasets import Dataset as HFDataset
from transformers import (
    AutoTokenizer,
    AutoModelForCausalLM,
    TrainingArguments,
    BitsAndBytesConfig,
)
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
from trl import SFTTrainer

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SLM_ROOT   = os.path.dirname(SCRIPT_DIR)
OUT_DIR    = os.path.join(SLM_ROOT, "outputs", "lora_model")

def load_sft_data():
    """Loads all instruction, intent, and tool call pairs into HuggingFace dataset."""
    records = []
    files = [
        os.path.join(SLM_ROOT, "datasets", "intent", "train.jsonl"),
        os.path.join(SLM_ROOT, "datasets", "tool_calls", "tool_calls_train.jsonl"),
        os.path.join(SLM_ROOT, "datasets", "conversations", "conversations_train.jsonl"),
    ]

    for fpath in files:
        if not os.path.exists(fpath):
            continue
        with open(fpath, "r", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                try:
                    obj = json.loads(line)
                    query_val = obj.get("query") or obj.get("text")
                    # Tool call format
                    if query_val and "tool_call" in obj:
                        text = f"<|user|>\n{query_val}</s>\n<|assistant|>\n<|tool_call|>{json.dumps(obj['tool_call'], ensure_ascii=False)}</s>"
                        records.append({"text": text})
                    # Intent format
                    elif query_val and "intent" in obj:
                        text = f"<|user|>\n{query_val}</s>\n<|assistant|>\nIntent: {obj['intent']} Entities: {json.dumps(obj.get('entities', {}), ensure_ascii=False)}</s>"
                        records.append({"text": text})
                    # Conversation format
                    elif "conversation" in obj:
                        conv = obj["conversation"]
                        text = ""
                        for turn in conv:
                            role = turn.get("role", "user")
                            content = turn.get("content", "")
                            text += f"<|{role}|>\n{content}</s>\n"
                        records.append({"text": text.strip()})
                except Exception:
                    continue

    if len(records) == 0:
        print("⚠️ No dataset files found. Generating sample records for LoRA run.")
        records = [
            {"text": "<|user|>\nCheck train 12951 status</s>\n<|assistant|>\n<|tool_call|>{\"tool\": \"get_running_status\", \"train_number\": \"12951\"}</s>"},
            {"text": "<|user|>\nTrains from Mumbai to Delhi tomorrow</s>\n<|assistant|>\n<|tool_call|>{\"tool\": \"search_trains\", \"source\": \"MMCT\", \"destination\": \"NDLS\"}</s>"},
            {"text": "<|user|>\nहावड़ा से दिल्ली ट्रेन की जानकारी दें</s>\n<|assistant|>\n<|tool_call|>{\"tool\": \"search_trains\", \"source\": \"HWH\", \"destination\": \"NDLS\"}</s>"},
        ] * 20

    print(f"✅ Loaded {len(records):,} training samples for LoRA fine-tuning.")
    return HFDataset.from_list(records)


def train():
    parser = argparse.ArgumentParser(description="LoRA Finetuning for IRCTC-Query SLM")
    parser.add_argument("--base_model", type=str, default="TinyLlama/TinyLlama-1.1B-Chat-v1.0")
    parser.add_argument("--epochs", type=int, default=2)
    parser.add_argument("--batch_size", type=int, default=4)
    parser.add_argument("--accum_steps", type=int, default=4)
    parser.add_argument("--lr", type=float, default=2e-4)
    parser.add_argument("--max_seq_len", type=int, default=512)
    args = parser.parse_args()

    print("=" * 60)
    print(f"⚡ IRCTC-Query — Fast LoRA / QLoRA Fine-Tuning")
    print(f"   Base Model: {args.base_model}")
    print(f"   Epochs:     {args.epochs} | Batch Size: {args.batch_size} (accum {args.accum_steps})")
    print("=" * 60)

    # 1. 4-bit Quantization Config (saves 75% GPU VRAM)
    use_cuda = torch.cuda.is_available()
    bnb_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=torch.float16 if use_cuda else torch.float32,
        bnb_4bit_use_double_quant=True,
    ) if use_cuda else None

    # 2. Tokenizer
    print("📥 Loading Base Tokenizer...")
    tokenizer = AutoTokenizer.from_pretrained(args.base_model, trust_remote_code=True)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    # 3. Model
    print("📥 Loading Base Model (4-bit)...")
    model = AutoModelForCausalLM.from_pretrained(
        args.base_model,
        quantization_config=bnb_config if use_cuda else None,
        device_map="auto" if use_cuda else None,
        trust_remote_code=True,
        torch_dtype=torch.float16 if use_cuda else torch.float32,
    )

    if use_cuda:
        model = prepare_model_for_kbit_training(model)

    # 4. LoRA Configuration
    lora_config = LoraConfig(
        r=16,
        lora_alpha=32,
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
        lora_dropout=0.05,
        bias="none",
        task_type="CAUSAL_LM",
    )
    model = get_peft_model(model, lora_config)
    model.print_trainable_parameters()

    # 5. Dataset
    dataset = load_sft_data()

    # 6. Training Arguments
    training_args = TrainingArguments(
        output_dir=OUT_DIR,
        num_train_epochs=args.epochs,
        per_device_train_batch_size=args.batch_size,
        gradient_accumulation_steps=args.accum_steps,
        learning_rate=args.lr,
        logging_steps=10,
        save_strategy="epoch",
        fp16=use_cuda,
        optim="paged_adamw_8bit" if use_cuda else "adamw_torch",
        report_to="none",
    )

    # 7. SFT Trainer
    trainer = SFTTrainer(
        model=model,
        train_dataset=dataset,
        dataset_text_field="text",
        max_seq_length=args.max_seq_len,
        tokenizer=tokenizer,
        args=training_args,
    )

    print("\n🚀 Starting LoRA training...")
    trainer.train()

    # 8. Save LoRA Adapter
    trainer.model.save_pretrained(OUT_DIR)
    tokenizer.save_pretrained(OUT_DIR)
    print(f"\n🎉 LoRA Fine-Tuning Complete! Weights saved to: {OUT_DIR}")


if __name__ == "__main__":
    train()
