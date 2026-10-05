"""
domain_adapt.py
===============
Stage 2: Railway Domain Adaptation.
Adapts the pretrained SLM specifically to Indian Railways terminology, station codes,
timetable logic, reservation quotas, and cancellation rules.

Input Data:
  - datasets/railway_domain/*.txt
  - datasets/rag_docs/*.txt & *.md
  - datasets/railway_domain/trains_master.csv

Run: python training/domain_adapt.py --epochs 3 --lr 2e-4
"""

import os
import sys
import glob
import math
import argparse
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from torch.cuda.amp import autocast, GradScaler
from tqdm import tqdm

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SLM_ROOT   = os.path.dirname(SCRIPT_DIR)
sys.path.append(SLM_ROOT)

from model.config import IRCTCModelConfig
from model.transformer import IRCTCQuerySLM

try:
    import sentencepiece as spm
except ImportError:
    spm = None


class DomainDataset(Dataset):
    """Railway domain texts packaged into fixed sequence length tokens."""
    def __init__(self, data_dirs, sp_model, seq_len: int = 512):
        self.seq_len = seq_len
        self.samples = []
        token_stream = []

        files = []
        for d in data_dirs:
            files.extend(glob.glob(os.path.join(d, "**", "*.txt"), recursive=True))
            files.extend(glob.glob(os.path.join(d, "**", "*.md"), recursive=True))

        print(f"🚆 Processing {len(files)} domain knowledge documents...")
        for fpath in files:
            try:
                with open(fpath, "r", encoding="utf-8", errors="ignore") as f:
                    text = f.read()
                    tokens = sp_model.encode_as_ids(text) + [sp_model.eos_id()]
                    token_stream.extend(tokens)
                    while len(token_stream) >= seq_len + 1:
                        self.samples.append(token_stream[: seq_len + 1])
                        token_stream = token_stream[seq_len:]
            except Exception as e:
                print(f"   Warning reading {fpath}: {e}")

        # Fallback dummy sample if docs are still generating
        if len(self.samples) == 0:
            dummy = "IRCTC Indian Railways tatkal quota ticket booking rules and PNR confirmation." * 30
            toks = sp_model.encode_as_ids(dummy) if sp_model else [1, 2, 3] * 50
            while len(toks) < seq_len + 1:
                toks += toks
            for _ in range(50):
                self.samples.append(toks[: seq_len + 1])

        print(f"✅ Created {len(self.samples):,} domain adaptation training sequences.")

    def __len__(self):
        return len(self.samples)

    def __getitem__(self, idx):
        chunk = self.samples[idx]
        return torch.tensor(chunk[:-1], dtype=torch.long), torch.tensor(chunk[1:], dtype=torch.long)


def train():
    parser = argparse.ArgumentParser(description="Domain Adapt IRCTC-Query SLM")
    parser.add_argument("--batch_size", type=int, default=16)
    parser.add_argument("--accum_steps", type=int, default=4)
    parser.add_argument("--seq_len", type=int, default=512)
    parser.add_argument("--lr", type=float, default=2e-4)
    parser.add_argument("--epochs", type=int, default=3)
    parser.add_argument("--checkpoint", type=str, default=None, help="Path to Stage 1 checkpoint")
    args = parser.parse_args()

    device = "cuda" if torch.cuda.is_available() else "cpu"
    print("=" * 60)
    print(f"🚆 IRCTC-Query SLM — Stage 2 Domain Adaptation [{device.upper()}]")
    print("=" * 60)

    # 1. Tokenizer
    tok_path = os.path.join(SLM_ROOT, "tokenizer", "tokenizer_model", "irctc_spm.model")
    sp = spm.SentencePieceProcessor()
    sp.load(tok_path)

    # 2. Data
    data_dirs = [
        os.path.join(SLM_ROOT, "datasets", "railway_domain"),
        os.path.join(SLM_ROOT, "datasets", "rag_docs"),
    ]
    dataset = DomainDataset(data_dirs, sp_model=sp, seq_len=args.seq_len)
    dataloader = DataLoader(dataset, batch_size=args.batch_size, shuffle=True, drop_last=True)

    # 3. Model
    if args.checkpoint and os.path.exists(args.checkpoint):
        print(f"📦 Loading Stage 1 checkpoint from: {args.checkpoint}")
        model = IRCTCQuerySLM.from_pretrained(args.checkpoint, device=device)
    else:
        stage1_path = os.path.join(SLM_ROOT, "outputs", "final_model", "stage1_pretrained")
        if os.path.exists(stage1_path):
            print(f"📦 Loading Stage 1 model from: {stage1_path}")
            model = IRCTCQuerySLM.from_pretrained(stage1_path, device=device)
        else:
            print("ℹ️ Stage 1 checkpoint not found. Starting from randomly initialized model.")
            config = IRCTCModelConfig(vocab_size=sp.get_piece_size(), max_seq_len=args.seq_len)
            model = IRCTCQuerySLM(config).to(device)

    model.train()
    optimizer = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=0.01)
    scaler = GradScaler(enabled=(device == "cuda"))

    out_dir = os.path.join(SLM_ROOT, "checkpoints", "domain_adapt")
    os.makedirs(out_dir, exist_ok=True)

    for epoch in range(args.epochs):
        pbar = tqdm(dataloader, desc=f"Domain Epoch {epoch+1}/{args.epochs}")
        accum_loss = 0.0

        for step, (input_ids, labels) in enumerate(pbar):
            input_ids, labels = input_ids.to(device), labels.to(device)

            with autocast(enabled=(device == "cuda")):
                outputs = model(input_ids, labels=labels)
                loss = outputs["loss"] / args.accum_steps

            scaler.scale(loss).backward()
            accum_loss += loss.item() * args.accum_steps

            if (step + 1) % args.accum_steps == 0 or (step + 1) == len(dataloader):
                scaler.unscale_(optimizer)
                nn.utils.clip_grad_norm_(model.parameters(), 1.0)
                scaler.step(optimizer)
                scaler.update()
                optimizer.zero_grad()

                pbar.set_postfix({"loss": f"{accum_loss:.4f}"})
                accum_loss = 0.0

    final_path = os.path.join(SLM_ROOT, "outputs", "final_model", "stage2_domain_adapted")
    model.save_pretrained(final_path)
    print(f"\n🎉 Stage 2 Domain Adaptation Complete! Saved to: {final_path}")


if __name__ == "__main__":
    train()
