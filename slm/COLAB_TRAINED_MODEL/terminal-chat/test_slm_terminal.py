#!/usr/bin/env python3
"""
🚆 IRCTC-Query SLM — Terminal Testing CLI
========================================
Interactive terminal interface to test your Colab fine-tuned LoRA model
(TinyLlama-1.1B-Chat + LoRA adapter).

Usage:
  1) Interactive prompt:
     python test_slm_terminal.py

  2) Run preset benchmark/demo queries across 7 languages:
     python test_slm_terminal.py --demo

  3) Test a single query directly:
     python test_slm_terminal.py -q "Train 12951 abhi kahan pahunchi hai?"
     python test_slm_terminal.py -q "मुंबई से नई दिल्ली की ट्रेन बताओ कल"
"""

import os
import sys
import io
import json
import time
import argparse

# Fix Windows console UTF-8 encoding for Indic scripts & emojis
if sys.platform == "win32":
    if hasattr(sys.stdout, "buffer"):
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "buffer"):
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

# Sample multilingual queries spanning tools and intents
DEMO_QUERIES = [
    {
        "lang": "Hinglish",
        "category": "Live Running Status",
        "query": "Train 12951 abhi kahan pahunchi hai?",
    },
    {
        "lang": "Hindi",
        "category": "Train Search",
        "query": "मुंबई से नई दिल्ली की ट्रेन बताओ कल",
    },
    {
        "lang": "Hinglish",
        "category": "PNR Status",
        "query": "PNR 4521896325 ka status batao",
    },
    {
        "lang": "English",
        "category": "Train Search",
        "query": "Find trains from Pune to Nagpur tomorrow",
    },
    {
        "lang": "Tamil",
        "category": "Train Search",
        "query": "சென்னை முதல் மதுரை செல்லும் ரயில்கள்",
    },
    {
        "lang": "Bengali",
        "category": "Seat Availability",
        "query": "হাওড়া থেকে পুরী ট্রেনের স্লিপার ক্লাসের টিকিট খালি আছে?",
    },
    {
        "lang": "English",
        "category": "IRCTC Policy / Rules",
        "query": "What are the Tatkal cancellation charges?",
    },
]

PROMPT_TEMPLATE = "<|user|>\n{q}\n<|assistant|>\n"


def locate_adapter_dir():
    """Finds the trained LoRA adapter directory."""
    this_dir = os.path.dirname(os.path.abspath(__file__))
    parent_dir = os.path.dirname(this_dir)
    grandparent_dir = os.path.dirname(parent_dir)

    candidates = [
        os.path.join(parent_dir, "irctc_slm_lora_package", "lora_model"),
        os.path.join(this_dir, "irctc_slm_lora_package", "lora_model"),
        os.path.join(this_dir, "lora_model"),
        os.path.join(parent_dir, "lora_model"),
        os.path.join(grandparent_dir, "COLAB_TRAINED_MODEL", "irctc_slm_lora_package", "lora_model"),
        os.path.join(this_dir, "COLAB_TRAINED_MODEL", "irctc_slm_lora_package", "lora_model"),
        os.path.join(this_dir, "outputs", "lora_model"),
    ]
    for c in candidates:
        if os.path.exists(os.path.join(c, "adapter_config.json")):
            return os.path.abspath(c)
    return None


def extract_tool_call(output_text):
    """Extracts JSON tool call payload if present."""
    idx = output_text.find("{")
    if idx < 0:
        return None
    try:
        obj, _ = json.JSONDecoder().raw_decode(output_text[idx:])
        if isinstance(obj, dict) and ("tool" in obj or "arguments" in obj):
            return obj
    except json.JSONDecodeError:
        pass
    return None


def load_model(adapter_dir):
    """Loads base model + LoRA adapter."""
    try:
        import torch
        from transformers import AutoTokenizer, AutoModelForCausalLM
        from peft import PeftModel
    except ImportError as e:
        print(f"\n❌ Missing required libraries: {e}")
        print("Please run:  pip install torch transformers peft accelerate")
        sys.exit(1)

    print(f"\n📂 Loading LoRA adapter from:\n   {adapter_dir}")
    with open(os.path.join(adapter_dir, "adapter_config.json"), "r", encoding="utf-8") as f:
        cfg = json.load(f)
    base_model_id = cfg.get("base_model_name_or_path", "TinyLlama/TinyLlama-1.1B-Chat-v1.0")

    # Search current, parent, and project directories for local base model
    this_dir = os.path.dirname(os.path.abspath(__file__))
    parent_dir = os.path.dirname(this_dir)
    grandparent_dir = os.path.dirname(parent_dir)

    local_base_candidates = [
        os.path.join(this_dir, "TinyLlama-1.1B-Chat-v1.0"),
        os.path.join(parent_dir, "TinyLlama-1.1B-Chat-v1.0"),
        os.path.join(grandparent_dir, "TinyLlama-1.1B-Chat-v1.0"),
        os.path.join(this_dir, "COLAB_TRAINED_MODEL", "TinyLlama-1.1B-Chat-v1.0"),
        os.path.join(parent_dir, "COLAB_TRAINED_MODEL", "TinyLlama-1.1B-Chat-v1.0"),
        os.path.join(grandparent_dir, "COLAB_TRAINED_MODEL", "TinyLlama-1.1B-Chat-v1.0"),
        os.path.join(this_dir, "base_model"),
        os.path.join(parent_dir, "base_model"),
    ]
    for cand in local_base_candidates:
        if os.path.isdir(cand) and os.path.exists(os.path.join(cand, "model.safetensors")):
            base_model_id = os.path.abspath(cand)
            # Ensure config.json exists in base model directory
            cfg_file = os.path.join(cand, "config.json")
            if not os.path.exists(cfg_file):
                try:
                    from transformers import AutoConfig
                    AutoConfig.from_pretrained("TinyLlama/TinyLlama-1.1B-Chat-v1.0").save_pretrained(cand)
                except Exception:
                    pass
            break

    print(f"🤖 Base model: {base_model_id}")
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"⚙️  Inference device: {device.upper()}")

    print("⏳ Loading tokenizer...")
    tok = AutoTokenizer.from_pretrained(adapter_dir)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    tok.padding_side = "left"

    print("⏳ Loading base weights...")
    if device == "cuda":
        try:
            from transformers import BitsAndBytesConfig
            bnb = BitsAndBytesConfig(
                load_in_4bit=True,
                bnb_4bit_quant_type="nf4",
                bnb_4bit_compute_dtype=torch.float16,
                bnb_4bit_use_double_quant=True,
            )
            base_model = AutoModelForCausalLM.from_pretrained(
                base_model_id,
                quantization_config=bnb,
                device_map={"": 0},
                dtype=torch.float16,
            )
        except Exception:
            base_model = AutoModelForCausalLM.from_pretrained(
                base_model_id,
                device_map="auto",
                dtype=torch.float16,
            )
    else:
        # CPU mode: utilize multiple CPU cores for faster generation
        try:
            torch.set_num_threads(min(8, os.cpu_count() or 4))
        except Exception:
            pass
        base_model = AutoModelForCausalLM.from_pretrained(
            base_model_id,
            dtype=torch.float32,
            low_cpu_mem_usage=True,
        )

    print("⏳ Attaching LoRA adapter...")
    model = PeftModel.from_pretrained(base_model, adapter_dir)
    model.eval()
    print("✅ Model loaded and ready!\n")
    return model, tok, device


def query_model(model, tok, device, query_text, max_new_tokens=80):
    """Generates an answer for a single query."""
    import torch
    prompt = PROMPT_TEMPLATE.format(q=query_text)
    inputs = tok(prompt, return_tensors="pt", truncation=True, max_length=512)
    inputs = {k: v.to(model.device) for k, v in inputs.items() if k in ("input_ids", "attention_mask")}

    t0 = time.time()
    with torch.no_grad():
        out = model.generate(
            **inputs,
            max_new_tokens=max_new_tokens,
            do_sample=False,
            pad_token_id=tok.pad_token_id,
            eos_token_id=tok.eos_token_id,
        )
    elapsed_ms = (time.time() - t0) * 1000

    generated_tokens = out[0][inputs["input_ids"].shape[1] :]
    text = tok.decode(generated_tokens, skip_special_tokens=True).strip()
    return text, elapsed_ms


def display_result(query_text, raw_output, latency_ms):
    """Nicely formats and prints model output."""
    tool_call = extract_tool_call(raw_output)

    print("─" * 60)
    print(f"🗣️  Query : {query_text}")
    print(f"⚡ Time  : {latency_ms:.1f} ms")
    if tool_call:
        print("🔧 Type  : Structured Tool Call")
        print(f"👉 Tool  : \033[1;32m{tool_call.get('tool', 'N/A')}\033[0m")
        args = tool_call.get("arguments", {})
        print("📦 Args  :")
        for k, v in args.items():
            print(f"     • {k}: \033[1;36m{v}\033[0m")
        print(f"\n📄 Raw JSON:\n  {json.dumps(tool_call, ensure_ascii=False, indent=2)}")
    else:
        print("💬 Response:")
        print(f"  {raw_output}")
    print("─" * 60 + "\n")


def run_demo(model, tok, device):
    """Executes preset multilingual demo queries."""
    print("🚀 Running preset demonstration across multiple Indian languages...\n")
    for idx, item in enumerate(DEMO_QUERIES, 1):
        print(f"[{idx}/{len(DEMO_QUERIES)}] ({item['lang']} - {item['category']})")
        raw, ms = query_model(model, tok, device, item["query"])
        display_result(item["query"], raw, ms)


def interactive_loop(model, tok, device):
    """Interactive CLI REPL."""
    print("=" * 60)
    print("🚄 IRCTC-Query SLM — Interactive Testing Shell")
    print("Type your query in English, Hindi, Hinglish, Bengali, Tamil, etc.")
    print("Commands:")
    print("  'demo'   -> Run preset demo queries")
    print("  'exit'   -> Quit")
    print("=" * 60 + "\n")

    while True:
        try:
            q = input("Query > ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nExiting...")
            break

        if not q:
            continue
        if q.lower() in ("exit", "quit", "q"):
            print("Goodbye!")
            break
        if q.lower() == "demo":
            run_demo(model, tok, device)
            continue

        raw, ms = query_model(model, tok, device, q)
        display_result(q, raw, ms)


def main():
    parser = argparse.ArgumentParser(description="Test fine-tuned IRCTC SLM LoRA model")
    parser.add_argument("-q", "--query", type=str, help="Single query to test and exit")
    parser.add_argument("--demo", action="store_true", help="Run preset multi-language demonstration")
    parser.add_argument("--adapter_dir", type=str, default=None, help="Path to LoRA model directory")
    args = parser.parse_args()

    adapter_dir = args.adapter_dir or locate_adapter_dir()
    if not adapter_dir:
        print("❌ Error: Could not find 'lora_model' folder with adapter_config.json.")
        print("Checked paths under: COLAB_TRAINED_MODEL/irctc_slm_lora_package/lora_model")
        sys.exit(1)

    model, tok, device = load_model(adapter_dir)

    if args.query:
        raw, ms = query_model(model, tok, device, args.query)
        display_result(args.query, raw, ms)
    elif args.demo:
        run_demo(model, tok, device)
    else:
        interactive_loop(model, tok, device)


if __name__ == "__main__":
    main()
