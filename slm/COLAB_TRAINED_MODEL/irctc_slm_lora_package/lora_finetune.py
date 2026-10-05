"""
lora_finetune.py  (FIXED VERSION)
=================================
QLoRA fine-tuning of a small base model (default: TinyLlama-1.1B-Chat) on the
IRCTC-Query datasets: tool calls + intent/entities + multi-turn conversations.

What changed vs. the original script
  * No dependency on `trl` (its SFTTrainer arguments change between versions
    and crash on new releases) -> plain transformers Trainer + peft.
  * Loss only on the assistant answer (the prompt is masked with -100).
  * Uses a configurable sample budget so training finishes on a free Colab T4.
  * Wall-clock limit (--max_minutes): stops cleanly and still saves the adapter.
  * Works on CPU too (no 4-bit) so the script can be smoke-tested anywhere.

Interrupted? Just run the same command again: it resumes from the newest checkpoint in --ckpt_dir.

Run (Colab T4):
  python training/lora_finetune.py --epochs 1 --n_tool 14000 --n_intent 5000 --n_conv 3000
"""

import os
import sys
import json
import time
import math
import random
import argparse
import dataclasses

import torch
import transformers
from transformers import (
    AutoTokenizer,
    AutoModelForCausalLM,
    TrainingArguments,
    Trainer,
    TrainerCallback,
    BitsAndBytesConfig,
)
from transformers.trainer_utils import get_last_checkpoint
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SLM_ROOT = os.path.dirname(SCRIPT_DIR)
DATA_DIR = os.path.join(SLM_ROOT, "datasets")

# One single prompt format used for training AND evaluation / inference.
PROMPT = "<|user|>\n{q}\n<|assistant|>\n"


def dtype_kwarg(dt):
    """`torch_dtype` was renamed to `dtype` in transformers 4.56."""
    major, minor = [int(x) for x in transformers.__version__.split(".")[:2]]
    return {"dtype": dt} if (major, minor) >= (4, 56) else {"torch_dtype": dt}


# --------------------------------------------------------------------------- #
# Data
# --------------------------------------------------------------------------- #
def read_jsonl(path):
    if not os.path.exists(path):
        raise FileNotFoundError(f"Dataset file not found: {path}")
    rows = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return rows


def as_tool_example(o):
    q, tc = o.get("query"), o.get("tool_call")
    if not q or not isinstance(tc, dict):
        return None
    return PROMPT.format(q=q), "<|tool_call|>" + json.dumps(tc, ensure_ascii=False)


def as_intent_example(o):
    q, intent = o.get("text"), o.get("intent")
    if not q or not intent:
        return None
    ents = json.dumps(o.get("entities", {}), ensure_ascii=False)
    return PROMPT.format(q=q), f"Intent: {intent} Entities: {ents}"


def as_conv_example(o):
    turns = o.get("conversation")
    if not isinstance(turns, list) or not turns:
        return None
    text = "\n".join(f"<|{t.get('role', 'user')}|>\n{t.get('content', '')}" for t in turns)
    return "", text  # empty prompt -> train on the whole conversation


def sample_examples(path, builder, n, seed):
    rows = read_jsonl(path)
    random.Random(seed).shuffle(rows)
    out = []
    for o in rows:
        ex = builder(o)
        if ex is not None:
            out.append(ex)
        if len(out) >= n:
            break
    return out


def encode(tok, prompt, response, max_len):
    """Returns {'input_ids','labels'} or None if the example is unusable."""
    if prompt:
        p = tok(prompt, add_special_tokens=True)["input_ids"]
        r = tok(response, add_special_tokens=False)["input_ids"] + [tok.eos_token_id]
        ids, labels = p + r, [-100] * len(p) + r
        if len(ids) > max_len:  # never train on a truncated answer
            return None
    else:
        ids = tok(response, add_special_tokens=True)["input_ids"] + [tok.eos_token_id]
        labels = list(ids)
        ids, labels = ids[:max_len], labels[:max_len]
    if all(x == -100 for x in labels):
        return None
    return {"input_ids": ids, "labels": labels}


class ListDataset(torch.utils.data.Dataset):
    def __init__(self, rows):
        self.rows = rows

    def __len__(self):
        return len(self.rows)

    def __getitem__(self, i):
        return self.rows[i]


def make_collator(pad_id):
    def collate(batch):
        m = max(len(b["input_ids"]) for b in batch)
        ids = torch.full((len(batch), m), pad_id, dtype=torch.long)
        lab = torch.full((len(batch), m), -100, dtype=torch.long)
        att = torch.zeros((len(batch), m), dtype=torch.long)
        for i, b in enumerate(batch):
            n = len(b["input_ids"])
            ids[i, :n] = torch.tensor(b["input_ids"], dtype=torch.long)
            lab[i, :n] = torch.tensor(b["labels"], dtype=torch.long)
            att[i, :n] = 1
        return {"input_ids": ids, "attention_mask": att, "labels": lab}

    return collate


class TimeLimit(TrainerCallback):
    def __init__(self, minutes):
        self.deadline = time.time() + minutes * 60 if minutes and minutes > 0 else None

    def on_step_end(self, args, state, control, **kwargs):
        if self.deadline and time.time() > self.deadline:
            print(f"\n⏱️  Time limit reached at step {state.global_step} -> stopping and saving.")
            control.should_training_stop = True
        return control


# --------------------------------------------------------------------------- #
# Main
# --------------------------------------------------------------------------- #
def main():
    ap = argparse.ArgumentParser(description="QLoRA fine-tuning for IRCTC-Query")
    ap.add_argument("--base_model", default="TinyLlama/TinyLlama-1.1B-Chat-v1.0")
    ap.add_argument("--epochs", type=float, default=1.0)
    ap.add_argument("--batch_size", type=int, default=4)
    ap.add_argument("--accum_steps", type=int, default=4)
    ap.add_argument("--lr", type=float, default=2e-4)
    ap.add_argument("--max_len", type=int, default=512)
    ap.add_argument("--n_tool", type=int, default=14000)
    ap.add_argument("--n_intent", type=int, default=5000)
    ap.add_argument("--n_conv", type=int, default=3000)
    ap.add_argument("--max_minutes", type=float, default=90.0, help="0 = no limit")
    ap.add_argument("--lora_r", type=int, default=16)
    ap.add_argument("--out_dir", default=os.path.join(SLM_ROOT, "outputs", "lora_model"))
    ap.add_argument("--ckpt_dir", default=os.path.join(SLM_ROOT, "outputs", "checkpoints"))
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--save_steps", type=int, default=100, help="checkpoint every N optimizer steps")
    ap.add_argument("--no_resume", action="store_true", help="ignore existing checkpoints and start from scratch")
    args = ap.parse_args()

    random.seed(args.seed)
    torch.manual_seed(args.seed)
    use_cuda = torch.cuda.is_available()

    print("=" * 64)
    print("⚡ IRCTC-Query — QLoRA fine-tuning")
    print(f"   Base model : {args.base_model}")
    print(f"   Device     : {torch.cuda.get_device_name(0) if use_cuda else 'CPU (smoke-test mode, no 4-bit)'}")
    print(f"   transformers {transformers.__version__} | torch {torch.__version__}")
    print("=" * 64)

    # 1) tokenizer
    tok = AutoTokenizer.from_pretrained(args.base_model)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    tok.padding_side = "right"

    # 2) data
    print("📂 Loading datasets ...")
    raw = []
    raw += sample_examples(os.path.join(DATA_DIR, "tool_calls", "tool_calls_train.jsonl"), as_tool_example, args.n_tool, args.seed)
    raw += sample_examples(os.path.join(DATA_DIR, "intent", "train.jsonl"), as_intent_example, args.n_intent, args.seed)
    raw += sample_examples(os.path.join(DATA_DIR, "conversations", "conversations_train.jsonl"), as_conv_example, args.n_conv, args.seed)
    random.Random(args.seed).shuffle(raw)

    rows, dropped = [], 0
    for prompt, response in raw:
        enc = encode(tok, prompt, response, args.max_len)
        if enc is None:
            dropped += 1
        else:
            rows.append(enc)
    if not rows:
        sys.exit("❌ No training examples could be built. Check the datasets folder.")
    lens = sorted(len(r["input_ids"]) for r in rows)
    print(f"✅ {len(rows):,} training examples ({dropped} dropped as too long) | "
          f"tokens/example: median {lens[len(lens)//2]}, p95 {lens[int(len(lens)*0.95)]}, max {lens[-1]}")
    print("   Example (prompt masked, answer trained):")
    ex = rows[0]
    print("   >>", repr(tok.decode([t for t, l in zip(ex['input_ids'], ex['labels']) if l != -100])[:200]))
    dataset = ListDataset(rows)

    # 3) model
    print("📥 Loading base model ...")
    if use_cuda:
        bnb = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_compute_dtype=torch.float16,
            bnb_4bit_use_double_quant=True,
        )
        model = AutoModelForCausalLM.from_pretrained(
            args.base_model, quantization_config=bnb, device_map={"": 0}, **dtype_kwarg(torch.float16)
        )
        model = prepare_model_for_kbit_training(
            model, use_gradient_checkpointing=True, gradient_checkpointing_kwargs={"use_reentrant": False}
        )
    else:
        model = AutoModelForCausalLM.from_pretrained(args.base_model, **dtype_kwarg(torch.float32))
    model.config.use_cache = False

    lora = LoraConfig(
        r=args.lora_r,
        lora_alpha=2 * args.lora_r,
        lora_dropout=0.05,
        bias="none",
        task_type="CAUSAL_LM",
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
    )
    model = get_peft_model(model, lora)
    model.print_trainable_parameters()

    # 4) trainer
    steps_per_epoch = max(1, math.ceil(len(dataset) / (args.batch_size * args.accum_steps)))
    total_steps = max(1, int(steps_per_epoch * args.epochs))
    wanted = dict(
        output_dir=args.ckpt_dir,
        num_train_epochs=args.epochs,
        per_device_train_batch_size=args.batch_size,
        gradient_accumulation_steps=args.accum_steps,
        learning_rate=args.lr,
        lr_scheduler_type="cosine",
        warmup_steps=max(1, int(0.03 * total_steps)),
        max_grad_norm=0.3,
        logging_steps=20,
        save_strategy="steps",
        save_steps=args.save_steps,
        save_total_limit=2,
        fp16=use_cuda,
        optim="adamw_torch",
        report_to="none",
        remove_unused_columns=False,
        gradient_checkpointing=use_cuda,
        gradient_checkpointing_kwargs={"use_reentrant": False},
        group_by_length=True,
        dataloader_num_workers=0,
        seed=args.seed,
    )
    valid = {f.name for f in dataclasses.fields(TrainingArguments)}
    skipped = [k for k in wanted if k not in valid]
    if skipped:
        print(f"ℹ️  This transformers version has no TrainingArguments {skipped} -> skipped.")
    targs = TrainingArguments(**{k: v for k, v in wanted.items() if k in valid})

    trainer = Trainer(
        model=model,
        args=targs,
        train_dataset=dataset,
        data_collator=make_collator(tok.pad_token_id),
        callbacks=[TimeLimit(args.max_minutes)],
    )

    print(f"\n🚀 Training: ~{total_steps} optimizer steps "
          f"(effective batch {args.batch_size * args.accum_steps}), time limit {args.max_minutes} min\n")
    last_ckpt = None
    if not args.no_resume and os.path.isdir(args.ckpt_dir):
        last_ckpt = get_last_checkpoint(args.ckpt_dir)
    if last_ckpt:
        print(f"🔁 Found checkpoint -> RESUMING from: {last_ckpt}")
        print("   (use the same --n_tool/--n_intent/--n_conv/--seed as the interrupted run; "
              "pass --no_resume to start over)\n")
    t0 = time.time()
    trainer.train(resume_from_checkpoint=last_ckpt)
    minutes = (time.time() - t0) / 60

    # 5) save adapter + tokenizer
    os.makedirs(args.out_dir, exist_ok=True)
    trainer.model.save_pretrained(args.out_dir)
    tok.save_pretrained(args.out_dir)
    with open(os.path.join(args.out_dir, "train_info.json"), "w", encoding="utf-8") as f:
        json.dump(
            {
                "base_model": args.base_model,
                "examples": len(rows),
                "epochs_requested": args.epochs,
                "optimizer_steps_done": trainer.state.global_step,
                "train_minutes": round(minutes, 1),
                "final_logged_loss": next(
                    (h["loss"] for h in reversed(trainer.state.log_history) if "loss" in h), None
                ),
                "prompt_format": PROMPT,
            },
            f,
            indent=2,
        )
    print(f"\n🎉 Done in {minutes:.1f} min. LoRA adapter saved to: {args.out_dir}")


if __name__ == "__main__":
    main()
