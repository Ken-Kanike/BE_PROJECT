"""
06_stream_indic_data.py
========================
Streams multilingual text data from HuggingFace — NO full download needed.
Uses streaming=True so data flows through memory without saving the full corpus.

This script:
  1. Streams IndicCorp v2 (Hindi, Marathi, Bengali, Telugu, Tamil)
  2. Streams Samanantar (EN-HI, EN-MR, EN-BN parallel pairs)
  3. Filters for quality (length, language confidence)
  4. Writes to pretraining JSONL files in chunks

DATA SOURCES (online, no download):
  - ai4bharat/IndicCorp    : HuggingFace dataset (streaming)
  - ai4bharat/samanantar   : HuggingFace dataset (streaming)

WHAT GETS SAVED:
  datasets/pretraining/hi_corpus.jsonl     (Hindi text)
  datasets/pretraining/mr_corpus.jsonl     (Marathi text)
  datasets/pretraining/bn_corpus.jsonl     (Bengali text)
  datasets/pretraining/te_corpus.jsonl     (Telugu text)
  datasets/pretraining/ta_corpus.jsonl     (Tamil text)
  datasets/pretraining/samanantar_en_hi.jsonl
  datasets/pretraining/samanantar_en_mr.jsonl
  datasets/pretraining/samanantar_en_bn.jsonl

TARGET PER LANGUAGE: 50,000 samples (configurable, increase for better pretraining)
For real pretraining you want 1M+, but 50K lets you test the pipeline quickly.

Run: python data_pipeline/06_stream_indic_data.py
  OR: python data_pipeline/06_stream_indic_data.py --samples 200000
"""

import json
import os
import sys
import argparse

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SLM_ROOT   = os.path.dirname(SCRIPT_DIR)
OUT_DIR    = os.path.join(SLM_ROOT, "datasets", "pretraining")
os.makedirs(OUT_DIR, exist_ok=True)

parser = argparse.ArgumentParser()
parser.add_argument("--samples", type=int, default=50000,
                    help="Samples per language to collect (default: 50K, use 500K for real pretraining)")
parser.add_argument("--skip_samanantar", action="store_true",
                    help="Skip Samanantar (faster, less data)")
args = parser.parse_args()

SAMPLES_PER_LANG = args.samples
print(f"Target: {SAMPLES_PER_LANG:,} samples per language")
print(f"Output: {OUT_DIR}\n")

try:
    from datasets import load_dataset
    from tqdm import tqdm
except ImportError:
    print("❌ Missing packages. Run: pip install datasets tqdm")
    sys.exit(1)

MIN_CHARS  = 50    # Minimum text length
MAX_CHARS  = 2000  # Maximum text length (filter very long docs)

def is_good_text(text: str, min_chars: int = MIN_CHARS) -> bool:
    """Basic quality filter."""
    if not isinstance(text, str):
        return False
    text = text.strip()
    if len(text) < min_chars or len(text) > MAX_CHARS:
        return False
    # Filter mostly-ASCII (likely not Indic)
    non_ascii = sum(1 for c in text if ord(c) > 127)
    if non_ascii < len(text) * 0.1:
        return False
    return True

def stream_indicorp(lang_code: str, hf_lang: str, max_samples: int) -> int:
    """
    Stream IndicCorp v2 for a language and save to JSONL.
    lang_code: our code (hi, mr, bn, te, ta)
    hf_lang:   HuggingFace config name (hin, mar, ben, tel, tam)
    """
    out_path = os.path.join(OUT_DIR, f"{lang_code}_corpus.jsonl")
    
    # Skip if already done
    if os.path.exists(out_path):
        with open(out_path) as f:
            existing = sum(1 for _ in f)
        if existing >= max_samples:
            print(f"  ✅ {lang_code}: Already have {existing:,} samples, skipping")
            return existing
    
    print(f"  Streaming IndicCorp [{hf_lang}] → {lang_code}_corpus.jsonl ...")
    
    try:
        dataset = load_dataset(
            "ai4bharat/IndicCorp",
            hf_lang,
            split="train",
            streaming=True,
            trust_remote_code=True,
        )
    except Exception as e:
        print(f"  ⚠️  IndicCorp [{hf_lang}] failed: {e}")
        print(f"      Trying alternative: IndicCorp-v2...")
        try:
            dataset = load_dataset(
                "ai4bharat/IndicCorp-v2",
                name=hf_lang,
                split="train",
                streaming=True,
                trust_remote_code=True,
            )
        except Exception as e2:
            print(f"  ❌ Both failed: {e2}")
            return 0
    
    count = 0
    with open(out_path, "w", encoding="utf-8") as f:
        pbar = tqdm(total=max_samples, desc=f"    {lang_code}", unit="samples")
        for item in dataset:
            text = item.get("text", item.get("sentence", ""))
            if not is_good_text(text):
                continue
            record = {"text": text.strip(), "language": lang_code, "source": "indiccorp"}
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
            count += 1
            pbar.update(1)
            if count >= max_samples:
                break
        pbar.close()
    
    print(f"    → Saved {count:,} samples")
    return count


def stream_samanantar(lang_pair: str, src_lang: str, tgt_lang: str, max_samples: int) -> int:
    """
    Stream Samanantar parallel corpus (English - Indic pairs).
    lang_pair: e.g. "en_hi"
    """
    out_path = os.path.join(OUT_DIR, f"samanantar_{lang_pair}.jsonl")
    
    if os.path.exists(out_path):
        with open(out_path) as f:
            existing = sum(1 for _ in f)
        if existing >= max_samples:
            print(f"  ✅ Samanantar {lang_pair}: Already have {existing:,}, skipping")
            return existing
    
    print(f"  Streaming Samanantar [{lang_pair}] ...")
    
    try:
        dataset = load_dataset(
            "ai4bharat/samanantar",
            lang_pair,
            split="train",
            streaming=True,
            trust_remote_code=True,
        )
    except Exception as e:
        print(f"  ⚠️  Samanantar [{lang_pair}] failed: {e}")
        return 0
    
    count = 0
    with open(out_path, "w", encoding="utf-8") as f:
        pbar = tqdm(total=max_samples, desc=f"    {lang_pair}", unit="pairs")
        for item in dataset:
            src = item.get("src", "")
            tgt = item.get("tgt", "")
            if not src or not tgt or len(src) < 10 or len(tgt) < 10:
                continue
            # Save both the pair AND individual sentences
            record = {
                "src_text": src.strip(),
                "tgt_text": tgt.strip(),
                "src_lang": src_lang,
                "tgt_lang": tgt_lang,
                # Combined text for pretraining (bilingual format)
                "text": f"{src.strip()} | {tgt.strip()}",
                "source": "samanantar",
            }
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
            count += 1
            pbar.update(1)
            if count >= max_samples:
                break
        pbar.close()
    
    print(f"    → Saved {count:,} pairs")
    return count


# ─── Run ─────────────────────────────────────────────────────
print("=" * 60)
print("STEP 1: IndicCorp (Monolingual Indic text)")
print("=" * 60)

# HuggingFace language config names for IndicCorp
INDICORP_LANGS = [
    ("hi", "hin"),   # Hindi
    ("mr", "mar"),   # Marathi
    ("bn", "ben"),   # Bengali
    ("te", "tel"),   # Telugu
    ("ta", "tam"),   # Tamil
]

total_indicorp = 0
for lang_code, hf_lang in INDICORP_LANGS:
    count = stream_indicorp(lang_code, hf_lang, SAMPLES_PER_LANG)
    total_indicorp += count

print(f"\nIndicCorp total: {total_indicorp:,} samples")

if not args.skip_samanantar:
    print("\n" + "=" * 60)
    print("STEP 2: Samanantar (English-Indic parallel pairs)")
    print("=" * 60)
    
    SAMANANTAR_PAIRS = [
        ("en_hi", "en", "hi"),
        ("en_mr", "en", "mr"),
        ("en_bn", "en", "bn"),
        ("en_te", "en", "te"),
        ("en_ta", "en", "ta"),
    ]
    
    total_samanantar = 0
    for lang_pair, src, tgt in SAMANANTAR_PAIRS:
        count = stream_samanantar(lang_pair, src, tgt, SAMPLES_PER_LANG // 2)
        total_samanantar += count
    
    print(f"\nSamanantar total: {total_samanantar:,} pairs")

# ─── Summary ─────────────────────────────────────────────────
print("\n" + "=" * 60)
print("📊 PRETRAINING DATA SUMMARY")
print("=" * 60)

total_tokens_est = 0
for fname in os.listdir(OUT_DIR):
    if fname.endswith(".jsonl"):
        path = os.path.join(OUT_DIR, fname)
        size_mb = os.path.getsize(path) / 1e6
        with open(path) as f:
            lines = sum(1 for _ in f)
        # Rough estimate: 50 chars/token for Indic
        tok_est = size_mb * 1e6 / 50
        total_tokens_est += tok_est
        print(f"  {fname:<40} {lines:>8,} samples  {size_mb:>6.1f} MB  ~{tok_est/1e6:.1f}M tokens")

print(f"\n  Estimated total tokens: ~{total_tokens_est/1e6:.0f}M")
print(f"  (For real pretraining, aim for 300M+ tokens)")
print(f"  (Rerun with --samples 500000 for more data)")
print(f"\n✅ Indic data streaming complete!")
print("\nNext: Run 07_generate_conversations.py")
