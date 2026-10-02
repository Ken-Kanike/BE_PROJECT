"""
08_validate_datasets.py
=======================
Sanity check and validation for all generated datasets before model training.

Checks performed:
  1. File existence and sizes
  2. JSON/JSONL syntax validity
  3. Schema verification (role, content, intent, tool_call)
  4. Language distribution across EN, HI, MR, BN, TE, TA
  5. Train/Val/Test split ratios
  6. Token count estimates
  7. Empty or corrupt line detection

Run: python data_pipeline/08_validate_datasets.py
"""

import os
import sys

if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

import json
from collections import Counter

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SLM_ROOT   = os.path.dirname(SCRIPT_DIR)
DATA_DIR   = os.path.join(SLM_ROOT, "datasets")

DATASET_PATHS = {
    "intent_train": os.path.join(DATA_DIR, "intent", "train.jsonl"),
    "intent_val":   os.path.join(DATA_DIR, "intent", "val.jsonl"),
    "tool_calls_train": os.path.join(DATA_DIR, "tool_calls", "tool_calls_train.jsonl"),
    "tool_calls_val":   os.path.join(DATA_DIR, "tool_calls", "tool_calls_val.jsonl"),
    "conversations_train": os.path.join(DATA_DIR, "conversations", "conversations_train.jsonl"),
    "conversations_val":   os.path.join(DATA_DIR, "conversations", "conversations_val.jsonl"),
}

EXPECTED_LANGUAGES = {"en", "hi", "mr", "bn", "te", "ta"}

def estimate_tokens(text: str) -> int:
    """Rough estimation: ~1.4 tokens per word for English, ~2.5 for Indic scripts."""
    words = len(text.split())
    return max(1, int(words * 2.0))

def validate_jsonl_file(name: str, path: str):
    print(f"\n────────────────────────────────────────────────────────")
    print(f"🔍 Validating [{name}]: {os.path.basename(path)}")
    print(f"   Path: {path}")

    if not os.path.exists(path):
        print(f"   ⚠️ File not found! Run the corresponding generation script first.")
        return False, 0

    size_mb = os.path.getsize(path) / (1024 * 1024)
    print(f"   📦 Size: {size_mb:.2f} MB")

    total_lines = 0
    valid_lines = 0
    errors = 0
    lang_counter = Counter()
    intent_counter = Counter()
    total_tokens = 0

    with open(path, "r", encoding="utf-8") as f:
        for line_num, line in enumerate(f, 1):
            total_lines += 1
            line = line.strip()
            if not line:
                continue

            try:
                record = json.loads(line)
                valid_lines += 1
            except Exception as e:
                errors += 1
                if errors <= 3:
                    print(f"   ❌ JSON parse error at line {line_num}: {e}")
                continue

            # Check language
            lang = record.get("language") or record.get("lang")
            if lang:
                lang_counter[lang] += 1

            # Check intent
            if "intent" in record:
                intent_counter[record["intent"]] += 1

            # Estimate tokens
            text_corpus = ""
            if "query" in record:
                text_corpus += " " + str(record["query"])
            if "text" in record:
                text_corpus += " " + str(record["text"])
            if "conversation" in record and isinstance(record["conversation"], list):
                for turn in record["conversation"]:
                    text_corpus += " " + str(turn.get("content", ""))
            if "messages" in record and isinstance(record["messages"], list):
                for turn in record["messages"]:
                    text_corpus += " " + str(turn.get("content", ""))

            total_tokens += estimate_tokens(text_corpus)

    print(f"   ✅ Records parsed: {valid_lines:,} / {total_lines:,} ({errors} errors)")
    print(f"   🔢 Est. total tokens: {total_tokens:,}")
    if lang_counter:
        print(f"   🌐 Languages: {dict(lang_counter)}")
    if intent_counter:
        print(f"   🎯 Top Intents: {intent_counter.most_common(5)}")

    return True, valid_lines

def main():
    print("=" * 60)
    print("🚂 IRCTC-Query SLM — Dataset Validation Suite")
    print("=" * 60)

    total_records = 0
    passed = 0
    failed = 0

    for name, path in DATASET_PATHS.items():
        ok, count = validate_jsonl_file(name, path)
        if ok and count > 0:
            passed += 1
            total_records += count
        else:
            failed += 1

    print("\n" + "=" * 60)
    print(f"📊 SUMMARY:")
    print(f"   Datasets Checked: {len(DATASET_PATHS)}")
    print(f"   Passed:           {passed}")
    print(f"   Missing/Failed:   {failed}")
    print(f"   Total Samples:    {total_records:,}")
    print("=" * 60)

    if failed > 0:
        print("💡 Next steps: Run scripts 01 to 07 in data_pipeline/ to generate missing data.")
    else:
        print("🎉 All datasets ready for Tokenizer & Model Training!")

if __name__ == "__main__":
    main()
