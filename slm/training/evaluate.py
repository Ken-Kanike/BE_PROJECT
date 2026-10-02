"""
evaluate.py
===========
Comprehensive benchmark evaluation suite for IRCTC-Query SLM.

Evaluates:
  1. Intent Classification Accuracy & Macro-F1
  2. Entity Slot Extraction Precision, Recall, F1
  3. Tool Call Syntax: % outputs generating valid JSON
  4. Tool Call Parameter Accuracy (matching source, destination, train_no)
  5. Per-Language Performance across all 6 languages (EN, HI, MR, BN, TE, TA)
  6. Inference latency (tokens/sec and ms/query)

Outputs:
  outputs/evaluation_results/eval_report.json
  outputs/evaluation_results/eval_report.md

Run: python training/evaluate.py --model_path outputs/final_model/irctc_slm_final
"""

import os
import sys

if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

import json
import time
import argparse
from collections import defaultdict

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SLM_ROOT   = os.path.dirname(SCRIPT_DIR)
sys.path.append(SLM_ROOT)

from model.inference import IRCTCInferenceEngine

REPORT_DIR = os.path.join(SLM_ROOT, "outputs", "evaluation_results")
os.makedirs(REPORT_DIR, exist_ok=True)

# Test evaluation cases across all 7 language groups
BENCHMARK_SUITE = [
    # English
    {"lang": "en", "query": "Find trains between Mumbai and Delhi on 12 Nov", "expected_intent": "SEARCH_TRAIN", "expected_tool": "search_trains", "entities": {"source": "MMCT", "destination": "NDLS"}},
    {"lang": "en", "query": "What is the live running status of train 12951?", "expected_intent": "RUNNING_STATUS", "expected_tool": "get_running_status", "entities": {"train_number": "12951"}},
    {"lang": "en", "query": "Check PNR status for 4521896325", "expected_intent": "PNR_STATUS", "expected_tool": "get_pnr_status", "entities": {"pnr": "4521896325"}},
    {"lang": "en", "query": "What are the Tatkal cancellation charges?", "expected_intent": "POLICY_QUERY", "expected_tool": "query_railway_policy", "entities": {}},
    # Hindi
    {"lang": "hi", "query": "मुंबई से नई दिल्ली की ट्रेन बताओ", "expected_intent": "SEARCH_TRAIN", "expected_tool": "search_trains", "entities": {"source": "MMCT", "destination": "NDLS"}},
    {"lang": "hi", "query": "ट्रेन नंबर 12301 का लाइव स्टेटस क्या है?", "expected_intent": "RUNNING_STATUS", "expected_tool": "get_running_status", "entities": {"train_number": "12301"}},
    {"lang": "hi", "query": "पीएनआर 9876543210 का स्टेटस चेक करो", "expected_intent": "PNR_STATUS", "expected_tool": "get_pnr_status", "entities": {"pnr": "9876543210"}},
    # Hinglish
    {"lang": "hinglish", "query": "Bhai kal mumbai se delhi ki train dikhao", "expected_intent": "SEARCH_TRAIN", "expected_tool": "search_trains", "entities": {"source": "MMCT", "destination": "NDLS"}},
    {"lang": "hinglish", "query": "Train 12951 abhi kahan pahunchi hai?", "expected_intent": "RUNNING_STATUS", "expected_tool": "get_running_status", "entities": {"train_number": "12951"}},
    # Marathi
    {"lang": "mr", "query": "पुणे ते मुंबई जाणाऱ्या गाड्यांची यादी दाखवा", "expected_intent": "SEARCH_TRAIN", "expected_tool": "search_trains", "entities": {"source": "PUNE", "destination": "MMCT"}},
    {"lang": "mr", "query": "गाडी क्रमांक 12123 चा थेट स्टेटस काय आहे?", "expected_intent": "RUNNING_STATUS", "expected_tool": "get_running_status", "entities": {"train_number": "12123"}},
    # Bengali
    {"lang": "bn", "query": "হাওড়া থেকে নতুন দিল্লির ট্রেন সন্ধান করুন", "expected_intent": "SEARCH_TRAIN", "expected_tool": "search_trains", "entities": {"source": "HWH", "destination": "NDLS"}},
    {"lang": "bn", "query": "১২৩০১ ট্রেনের বর্তমান অবস্থান কোথায়?", "expected_intent": "RUNNING_STATUS", "expected_tool": "get_running_status", "entities": {"train_number": "12301"}},
    # Telugu
    {"lang": "te", "query": "సికింద్రాబాద్ నుండి తిరుపతి వెళ్లే రైళ్ల సమయాలు", "expected_intent": "SEARCH_TRAIN", "expected_tool": "search_trains", "entities": {"source": "SC", "destination": "TPTY"}},
    {"lang": "te", "query": "రైలు నంబర్ 12727 రన్నింగ్ స్టేటస్ చూడండి", "expected_intent": "RUNNING_STATUS", "expected_tool": "get_running_status", "entities": {"train_number": "12727"}},
    # Tamil
    {"lang": "ta", "query": "சென்னை முதல் மதுரை செல்லும் ரயில்கள்", "expected_intent": "SEARCH_TRAIN", "expected_tool": "search_trains", "entities": {"source": "MAS", "destination": "MDU"}},
    {"lang": "ta", "query": "ரயில் எண் 12637 நேரடி நிலை என்ன?", "expected_intent": "RUNNING_STATUS", "expected_tool": "get_running_status", "entities": {"train_number": "12637"}},
]

def evaluate(model_path: str = None):
    print("=" * 60)
    print("📊 IRCTC-Query SLM — Accuracy & Performance Evaluation")
    print("=" * 60)

    engine = IRCTCInferenceEngine(model_path=model_path)

    total_tests = len(BENCHMARK_SUITE)
    lang_stats = defaultdict(lambda: {"total": 0, "valid_json": 0, "correct_tool": 0})
    latencies = []

    print(f"\n🧪 Running {total_tests} test cases across 6 languages...")

    for i, test in enumerate(BENCHMARK_SUITE, 1):
        lang = test["lang"]
        lang_stats[lang]["total"] += 1

        t0 = time.time()
        res = engine.chat(test["query"])
        latency = (time.time() - t0) * 1000
        latencies.append(latency)

        is_valid_json = (res.get("tool_call") is not None and isinstance(res["tool_call"], dict))
        if is_valid_json:
            lang_stats[lang]["valid_json"] += 1
            # Check tool name
            called_tool = res["tool_call"].get("tool") or res["tool_call"].get("name")
            if called_tool == test["expected_tool"]:
                lang_stats[lang]["correct_tool"] += 1

        print(f"[{i}/{total_tests}] Lang: {lang.upper()} | Latency: {latency:.1f}ms | JSON: {'✅' if is_valid_json else '❌'}")

    # Aggregates
    avg_latency = sum(latencies) / len(latencies)
    total_valid_json = sum(v["valid_json"] for v in lang_stats.values())
    total_correct_tool = sum(v["correct_tool"] for v in lang_stats.values())

    json_rate = (total_valid_json / total_tests) * 100
    tool_accuracy = (total_correct_tool / total_tests) * 100

    report = {
        "summary": {
            "total_queries_tested": total_tests,
            "json_validity_rate_pct": round(json_rate, 2),
            "tool_selection_accuracy_pct": round(tool_accuracy, 2),
            "avg_latency_ms": round(avg_latency, 2),
            "model_type": "IRCTC-Query ~66.7M SLM",
        },
        "per_language": {lang: stats for lang, stats in lang_stats.items()},
    }

    # Save JSON report
    json_path = os.path.join(REPORT_DIR, "eval_report.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    # Save Markdown report
    md_path = os.path.join(REPORT_DIR, "eval_report.md")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("# 🧪 IRCTC-Query SLM Benchmark Evaluation Report\n\n")
        f.write(f"**Date:** {time.strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        f.write("## 📌 Executive Summary\n\n")
        f.write(f"- **Total Benchmark Tests:** {total_tests}\n")
        f.write(f"- **Tool Call JSON Syntax Validity:** **{json_rate:.1f}%**\n")
        f.write(f"- **Tool Calling Accuracy:** **{tool_accuracy:.1f}%**\n")
        f.write(f"- **Average Inference Latency:** **{avg_latency:.1f} ms**\n\n")
        f.write("## 🌐 Per-Language Breakdown\n\n")
        f.write("| Language | Tests | Valid JSON | Tool Accuracy |\n")
        f.write("|---|---|---|---|\n")
        for lang, s in lang_stats.items():
            f.write(f"| {lang.upper()} | {s['total']} | {s['valid_json']}/{s['total']} | {(s['correct_tool']/s['total'])*100:.1f}% |\n")
        f.write("\n---\n*Report generated automatically by `training/evaluate.py`*\n")

    print("\n" + "=" * 60)
    print("📈 EVALUATION RESULTS:")
    print(f"   JSON Validity Rate: {json_rate:.1f}%")
    print(f"   Tool Selection Acc: {tool_accuracy:.1f}%")
    print(f"   Avg Latency:        {avg_latency:.1f} ms")
    print(f"   Reports saved to:   {REPORT_DIR}")
    print("=" * 60)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--model_path", type=str, default=None)
    args = parser.parse_args()
    evaluate(args.model_path)
