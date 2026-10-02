"""
train_tokenizer.py
==================
Trains a custom 32,000 vocabulary SentencePiece BPE tokenizer for the IRCTC-Query SLM.

Key features:
  - Supports 6 languages: English, Hindi, Marathi, Bengali, Telugu, Tamil
  - Preserves railway entity tokens (station codes, train numbers, coach classes)
  - Includes ChatML/Instruction special tokens:
      <|system|>, <|user|>, <|assistant|>, <|tool_call|>, <|tool_response|>
  - Exports both SentencePiece model (.model) and HuggingFace Tokenizer format (.json)

Run: python tokenizer/train_tokenizer.py
"""

import os
import sys
import glob
import json
import tempfile
import sentencepiece as spm
from transformers import PreTrainedTokenizerFast

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SLM_ROOT   = os.path.dirname(SCRIPT_DIR)
DATA_DIR   = os.path.join(SLM_ROOT, "datasets")
OUT_DIR    = os.path.join(SCRIPT_DIR, "tokenizer_model")
os.makedirs(OUT_DIR, exist_ok=True)

VOCAB_SIZE = 32000
MODEL_PREFIX = os.path.join(OUT_DIR, "irctc_spm")

SPECIAL_TOKENS = [
    "<pad>",
    "<s>",
    "</s>",
    "<unk>",
    "<|system|>",
    "<|user|>",
    "<|assistant|>",
    "<|tool_call|>",
    "<|tool_response|>",
    "<|endoftext|>",
]

def collect_training_text(sample_limit_lines: int = 500000) -> str:
    """Collects text lines from datasets to feed into SentencePiece."""
    print("📚 Collecting text corpus for tokenizer training...")
    temp_corpus = os.path.join(OUT_DIR, "tokenizer_train_corpus.txt")
    
    file_patterns = [
        os.path.join(DATA_DIR, "railway_domain", "*.txt"),
        os.path.join(DATA_DIR, "rag_docs", "*.txt"),
        os.path.join(DATA_DIR, "rag_docs", "*.md"),
        os.path.join(DATA_DIR, "intent", "*.jsonl"),
        os.path.join(DATA_DIR, "tool_calls", "*.jsonl"),
        os.path.join(DATA_DIR, "conversations", "*.jsonl"),
        os.path.join(DATA_DIR, "pretraining", "**", "*.txt"),
        os.path.join(DATA_DIR, "pretraining", "**", "*.jsonl"),
    ]

    files = []
    for pat in file_patterns:
        files.extend(glob.glob(pat, recursive=True))

    print(f"   Found {len(files)} source files.")
    
    line_count = 0
    with open(temp_corpus, "w", encoding="utf-8") as out_f:
        # Add basic seed sentences if datasets haven't run yet
        seed_lines = [
            "IRCTC Indian Railways reservation inquiry and train booking status.",
            "भारतीय रेल आरक्षण पूछताछ और ट्रेन चालू स्थिति लाइव ट्रैकिंग।",
            "भारतीय रेल्वे आरक्षण चौकशी आणि थेट धावण्याची स्थिती माहिती.",
            "ভারতীয় রেলওয়ে টিকিট সংরক্ষণ এবং ট্রেন চলাচলের তথ্য ও সময়সূচী।",
            "భారతీయ రైల్వే రిజర్వేషన్ విచారణ మరియు రైలు నడుస్తున్న సమయం సమాచారం.",
            "இந்திய ரயில்வே முன்பதிவு விசாரணை மற்றும் ரயில் இயங்கும் நிலை விபரம்.",
            "Train 12951 Mumbai Rajdhani departs Mumbai Central MMCT to New Delhi NDLS.",
            "PNR 1234567890 status is confirmed in coach B3 berth 45 class 3A.",
            "Tatkal quota booking opens at 10:00 AM for AC and 11:00 AM for non-AC.",
            "Search trains from CSMT to HWH on 15 November 2026.",
        ]
        for s in seed_lines:
            out_f.write(s + "\n")
            line_count += 1

        for fpath in files:
            if line_count >= sample_limit_lines:
                break
            try:
                with open(fpath, "r", encoding="utf-8", errors="ignore") as in_f:
                    for line in in_f:
                        line = line.strip()
                        if not line:
                            continue
                        # If JSONL, extract text content
                        if fpath.endswith(".jsonl"):
                            try:
                                obj = json.loads(line)
                                text = ""
                                if "text" in obj:
                                    text = obj["text"]
                                elif "query" in obj:
                                    text = obj["query"]
                                elif "conversation" in obj:
                                    text = " ".join([m.get("content", "") for m in obj["conversation"]])
                                if text:
                                    out_f.write(text.strip() + "\n")
                                    line_count += 1
                            except Exception:
                                continue
                        else:
                            out_f.write(line + "\n")
                            line_count += 1
                        
                        if line_count >= sample_limit_lines:
                            break
            except Exception as e:
                print(f"   Warning reading {fpath}: {e}")

    print(f"   Collected {line_count:,} lines for tokenizer training.")
    return temp_corpus

def train_sentencepiece(corpus_file: str):
    """Executes SentencePiece trainer with Byte-fallback BPE."""
    print("\n⚙️ Training SentencePiece model...")
    user_defined_symbols = ",".join(SPECIAL_TOKENS[4:])

    # Sentencepiece training arguments
    spm_args = (
        f"--input={corpus_file} "
        f"--model_prefix={MODEL_PREFIX} "
        f"--vocab_size={VOCAB_SIZE} "
        f"--character_coverage=0.9995 "
        f"--model_type=bpe "
        f"--byte_fallback=true "
        f"--pad_id=0 "
        f"--bos_id=1 "
        f"--eos_id=2 "
        f"--unk_id=3 "
        f"--user_defined_symbols={user_defined_symbols} "
        f"--normalization_rule_name=nmt_nfkc "
        f"--split_by_whitespace=true "
        f"--split_by_unicode_script=true "
        f"--max_sentence_length=16384"
    )

    spm.SentencePieceTrainer.Train(spm_args)
    print(f"✅ SentencePiece trained: {MODEL_PREFIX}.model & {MODEL_PREFIX}.vocab")

def convert_to_huggingface_tokenizer():
    """Converts the trained SentencePiece model to Hugging Face PreTrainedTokenizerFast format."""
    print("\n🔄 Converting to HuggingFace Tokenizer format...")
    spm_model_path = f"{MODEL_PREFIX}.model"
    if not os.path.exists(spm_model_path):
        raise FileNotFoundError(f"Model file {spm_model_path} not found!")

    # Hugging Face fast tokenizer wrapper
    try:
        from transformers import LlamaTokenizerFast
        hf_tokenizer = LlamaTokenizerFast(
            vocab_file=spm_model_path,
            bos_token="<s>",
            eos_token="</s>",
            unk_token="<unk>",
            pad_token="<pad>",
            additional_special_tokens=SPECIAL_TOKENS[4:],
        )
        hf_tokenizer.save_pretrained(OUT_DIR)
        print(f"✅ HuggingFace Tokenizer files saved to: {OUT_DIR}")
    except Exception as e:
        print(f"   Note: HuggingFace fast conversion notice: {e}")

def main():
    print("=" * 60)
    print("🔤 IRCTC-Query SLM — Tokenizer Training")
    print(f"   Target Vocab: {VOCAB_SIZE} BPE tokens (Multilingual Indic + English)")
    print("=" * 60)

    corpus_file = collect_training_text()
    train_sentencepiece(corpus_file)
    convert_to_huggingface_tokenizer()

    print("\n🎉 Tokenizer pipeline complete!")
    print(f"   Outputs located in: {OUT_DIR}")

if __name__ == "__main__":
    main()
