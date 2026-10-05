"""
evaluate_lora.py
================
Benchmarks the fine-tuned LoRA model on UNSEEN validation data
(datasets/tool_calls/tool_calls_val.jsonl and datasets/intent/val.jsonl),
per language, and writes:
    outputs/evaluation_results/eval_report.json
    outputs/evaluation_results/eval_report.md

(The repo's training/evaluate.py only works with the custom from-scratch model,
 so it cannot load a LoRA adapter.)

Run:  python training/evaluate_lora.py --model_dir outputs/lora_model
Also importable:  from evaluate_lora import load_model, generate
"""

import os
import re
import sys
import json
import time
import random
import argparse
from collections import defaultdict

import torch
import transformers
from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig
from peft import PeftModel

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SLM_ROOT = os.path.dirname(SCRIPT_DIR)
DATA_DIR = os.path.join(SLM_ROOT, "datasets")

PROMPT = "<|user|>\n{q}\n<|assistant|>\n"  # must match lora_finetune.py

DEMO_QUERIES = [
    "Train 12951 abhi kahan pahunchi hai?",
    "मुंबई से नई दिल्ली की ट्रेन बताओ कल",
    "PNR 4521896325 ka status batao",
    "Find trains from Pune to Nagpur tomorrow",
    "சென்னை முதல் மதுரை செல்லும் ரயில்கள்",
    "What are the Tatkal cancellation charges?",
    "Book an Uber cab to the railway station",
]


def dtype_kwarg(dt):
    major, minor = [int(x) for x in transformers.__version__.split(".")[:2]]
    return {"dtype": dt} if (major, minor) >= (4, 56) else {"torch_dtype": dt}


def load_model(model_dir):
    """Loads base model (4-bit on GPU, fp32 on CPU) + the LoRA adapter."""
    with open(os.path.join(model_dir, "adapter_config.json"), "r", encoding="utf-8") as f:
        base = json.load(f)["base_model_name_or_path"]
    tok = AutoTokenizer.from_pretrained(model_dir)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    tok.padding_side = "left"  # required for batched generation

    if torch.cuda.is_available():
        bnb = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_compute_dtype=torch.float16,
            bnb_4bit_use_double_quant=True,
        )
        model = AutoModelForCausalLM.from_pretrained(
            base, quantization_config=bnb, device_map={"": 0}, **dtype_kwarg(torch.float16)
        )
    else:
        model = AutoModelForCausalLM.from_pretrained(base, **dtype_kwarg(torch.float32))
    model = PeftModel.from_pretrained(model, model_dir)
    model.eval()
    return model, tok


@torch.no_grad()
def generate(model, tok, queries, max_new_tokens=128, batch_size=16):
    """Greedy decoding. Returns one answer string per query (in order)."""
    outs = []
    for i in range(0, len(queries), batch_size):
        prompts = [PROMPT.format(q=q) for q in queries[i : i + batch_size]]
        enc = tok(prompts, return_tensors="pt", padding=True, truncation=True, max_length=512)
        enc = {k: v.to(model.device) for k, v in enc.items() if k in ("input_ids", "attention_mask")}
        gen = model.generate(
            **enc,
            max_new_tokens=max_new_tokens,
            do_sample=False,
            temperature=None,
            top_p=None,
            top_k=None,
            pad_token_id=tok.pad_token_id,
            eos_token_id=tok.eos_token_id,
        )
        new = gen[:, enc["input_ids"].shape[1] :]
        outs += [t.strip() for t in tok.batch_decode(new, skip_special_tokens=True)]
    return outs


def parse_tool_call(text):
    """Extracts the first JSON object from the model output (or None)."""
    i = text.find("{")
    if i < 0:
        return None
    try:
        obj, _ = json.JSONDecoder().raw_decode(text[i:])
    except json.JSONDecodeError:
        return None
    return obj if isinstance(obj, dict) else None


def canon(x):
    return json.dumps(x, sort_keys=True, ensure_ascii=False)


def read_jsonl(path):
    rows = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def stratified(rows, per_lang, seed):
    by = defaultdict(list)
    for r in rows:
        by[r.get("language", "?")].append(r)
    rng = random.Random(seed)
    out = []
    for lang in sorted(by):
        rng.shuffle(by[lang])
        out += by[lang][:per_lang]
    return out


def clean_pool(val_path, train_path, key, label_fn):
    """Validation rows whose text is NOT in the training set and has one consistent label.
    (The shipped val splits contain many duplicates of training queries, which would inflate accuracy.)"""
    train_texts = {r[key] for r in read_jsonl(train_path)}
    val = read_jsonl(val_path)
    labels = defaultdict(set)
    for r in val:
        labels[r[key]].add(label_fn(r))
    keep = [r for r in val if r[key] not in train_texts and len(labels[r[key]]) == 1]
    return keep, len(val) - len(keep)


def pct(a, b):
    return round(100.0 * a / b, 1) if b else 0.0


def evaluate(model, tok, per_lang, intent_per_lang, batch_size, seed, out_dir):
    # ---------------- tool calling ----------------
    pool, removed_tool = clean_pool(
        os.path.join(DATA_DIR, "tool_calls", "tool_calls_val.jsonl"),
        os.path.join(DATA_DIR, "tool_calls", "tool_calls_train.jsonl"),
        "query", lambda r: canon(r["tool_call"]),
    )
    tool_rows = stratified(pool, per_lang, seed)
    print(f"🧪 Tool-call test: {len(tool_rows)} unseen queries "
          f"({removed_tool} val rows skipped: duplicates of training data or conflicting labels) ...")
    t0 = time.time()
    preds = generate(model, tok, [r["query"] for r in tool_rows], 128, batch_size)
    batched_ms = (time.time() - t0) * 1000 / max(1, len(tool_rows))

    ts = defaultdict(lambda: dict(n=0, valid=0, tool=0, exact=0, fields=0.0))
    examples = []
    for r, p in zip(tool_rows, preds):
        s = ts[r["language"]]
        s["n"] += 1
        gold = r["tool_call"]
        obj = parse_tool_call(p)
        if obj is not None:
            s["valid"] += 1
            if obj.get("tool") == gold.get("tool"):
                s["tool"] += 1
                if canon(obj.get("arguments", {})) == canon(gold.get("arguments", {})):
                    s["exact"] += 1
            g_args = gold.get("arguments", {}) or {}
            p_args = obj.get("arguments", {}) if isinstance(obj.get("arguments"), dict) else {}
            if g_args:
                s["fields"] += sum(1 for k, v in g_args.items() if canon(p_args.get(k)) == canon(v)) / len(g_args)
            else:
                s["fields"] += 1.0 if not p_args else 0.0
        if len(examples) < 5 and (obj is None or canon(obj) != canon(gold)):
            examples.append({"query": r["query"], "gold": gold, "pred": p})

    # single-query latency (what a real chat request would see)
    single = []
    for r in tool_rows[:5]:
        t = time.time()
        generate(model, tok, [r["query"]], 128, 1)
        single.append((time.time() - t) * 1000)
    single_ms = sum(single) / len(single) if single else 0.0

    # ---------------- intent ----------------
    ipool, removed_intent = clean_pool(
        os.path.join(DATA_DIR, "intent", "val.jsonl"),
        os.path.join(DATA_DIR, "intent", "train.jsonl"),
        "text", lambda r: r["intent"],
    )
    intent_rows = stratified(ipool, intent_per_lang, seed)
    print(f"🧪 Intent test: {len(intent_rows)} unseen queries ({removed_intent} val rows skipped) ...")
    ipreds = generate(model, tok, [r["text"] for r in intent_rows], 64, batch_size)
    its = defaultdict(lambda: dict(n=0, ok=0))
    for r, p in zip(intent_rows, ipreds):
        m = re.search(r"Intent:\s*([A-Za-z_]+)", p)
        its[r["language"]]["n"] += 1
        if m and m.group(1) == r["intent"]:
            its[r["language"]]["ok"] += 1

    # ---------------- aggregate ----------------
    N = sum(s["n"] for s in ts.values())
    tot = lambda key: sum(s[key] for s in ts.values())
    IN = sum(s["n"] for s in its.values())
    summary = {
        "tool_queries_tested": N,
        "json_validity_pct": pct(tot("valid"), N),
        "tool_selection_accuracy_pct": pct(tot("tool"), N),
        "exact_match_pct": pct(tot("exact"), N),
        "argument_field_accuracy_pct": round(100.0 * tot("fields") / N, 1) if N else 0.0,
        "intent_queries_tested": IN,
        "intent_accuracy_pct": pct(sum(s["ok"] for s in its.values()), IN),
        "val_rows_skipped_tool": removed_tool,
        "val_rows_skipped_intent": removed_intent,
        "latency_ms_per_query_single": round(single_ms, 1),
        "latency_ms_per_query_batched": round(batched_ms, 1),
    }
    per_language = {
        lang: {
            "tool_n": s["n"],
            "json_valid_pct": pct(s["valid"], s["n"]),
            "tool_acc_pct": pct(s["tool"], s["n"]),
            "exact_match_pct": pct(s["exact"], s["n"]),
            "arg_field_acc_pct": round(100.0 * s["fields"] / s["n"], 1) if s["n"] else 0.0,
            "intent_n": its[lang]["n"],
            "intent_acc_pct": pct(its[lang]["ok"], its[lang]["n"]),
        }
        for lang, s in sorted(ts.items())
    }

    os.makedirs(out_dir, exist_ok=True)
    report = {"summary": summary, "per_language": per_language, "failure_examples": examples}
    with open(os.path.join(out_dir, "eval_report.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    md = ["# IRCTC-Query SLM — Evaluation Report (LoRA)", ""]
    md.append(f"Date: {time.strftime('%Y-%m-%d %H:%M')}  ")
    md.append("Data: validation split, restricted to queries that do NOT appear in the training set "
              f"(skipped {removed_tool} tool-call and {removed_intent} intent rows: duplicates of training data or conflicting labels).")
    md += ["", "## Summary", ""]
    md += [f"- Tool-call queries tested: **{N}**; intent queries tested: **{IN}**"]
    md += [f"- Valid JSON tool calls: **{summary['json_validity_pct']}%**"]
    md += [f"- Correct tool selected: **{summary['tool_selection_accuracy_pct']}%**"]
    md += [f"- Exact match (tool + all arguments): **{summary['exact_match_pct']}%**"]
    md += [f"- Argument-field accuracy: **{summary['argument_field_accuracy_pct']}%**"]
    md += [f"- Intent accuracy: **{summary['intent_accuracy_pct']}%**"]
    md += [f"- Latency per query: **{summary['latency_ms_per_query_single']} ms** (single), "
           f"**{summary['latency_ms_per_query_batched']} ms** (batched)"]
    md += ["", "## Per language", "",
           "| Lang | Tool n | Valid JSON % | Tool acc % | Exact match % | Arg-field acc % | Intent n | Intent acc % |",
           "|---|---|---|---|---|---|---|---|"]
    for lang, v in per_language.items():
        md.append(f"| {lang} | {v['tool_n']} | {v['json_valid_pct']} | {v['tool_acc_pct']} | "
                  f"{v['exact_match_pct']} | {v['arg_field_acc_pct']} | {v['intent_n']} | {v['intent_acc_pct']} |")
    with open(os.path.join(out_dir, "eval_report.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")

    print("\n" + "=" * 60)
    for k, v in summary.items():
        print(f"  {k}: {v}")
    print(f"  Reports saved in: {out_dir}")
    print("=" * 60)
    return report


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model_dir", default=os.path.join(SLM_ROOT, "outputs", "lora_model"))
    ap.add_argument("--per_lang", type=int, default=25, help="tool-call test queries per language")
    ap.add_argument("--intent_per_lang", type=int, default=15)
    ap.add_argument("--batch_size", type=int, default=16)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--out_dir", default=os.path.join(SLM_ROOT, "outputs", "evaluation_results"))
    ap.add_argument("--no_demo", action="store_true")
    args = ap.parse_args()

    model, tok = load_model(args.model_dir)
    evaluate(model, tok, args.per_lang, args.intent_per_lang, args.batch_size, args.seed, args.out_dir)

    if not args.no_demo:
        print("\n🎮 Demo queries")
        for q, a in zip(DEMO_QUERIES, generate(model, tok, DEMO_QUERIES, 128, 8)):
            print(f"\n  Q: {q}\n  A: {a}")


if __name__ == "__main__":
    main()
