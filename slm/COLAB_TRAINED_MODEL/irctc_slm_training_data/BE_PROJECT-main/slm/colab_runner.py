"""
colab_runner.py
===============
One-Click Google Colab Training Pipeline for IRCTC-Query SLM.

Designed specifically for running on Google Colab (Free T4 GPU).
This script runs the entire sequence automatically:
  1. Checks GPU and environment
  2. Installs required libraries
  3. Verifies or generates datasets
  4. Trains the 32K SentencePiece Tokenizer
  5. Runs Model Training (LoRA fine-tuning or 66.7M from-scratch)
  6. Evaluates Accuracy, JSON validity, and latency
  7. Packages checkpoints for download to Google Drive or local zip

Usage on Colab:
  !python slm/colab_runner.py --mode lora
  OR
  !python slm/colab_runner.py --mode scratch
"""

import os
import sys

if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

import subprocess
import argparse
import shutil
import time

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SLM_ROOT   = SCRIPT_DIR

def run_step(title: str, command: str, ignore_error: bool = False):
    print("\n" + "=" * 65)
    print(f"🚀 [{time.strftime('%H:%M:%S')}] {title}")
    print(f"   Command: {command}")
    print("=" * 65)
    
    ret = subprocess.call(command, shell=True)
    if ret != 0 and not ignore_error:
        print(f"\n❌ Step failed with exit code {ret}: {title}")
        print("Stopping Colab pipeline.")
        sys.exit(ret)
    return ret

def main():
    parser = argparse.ArgumentParser(description="Colab IRCTC SLM Pipeline")
    parser.add_argument("--mode", choices=["lora", "scratch"], default="lora",
                        help="Choose 'lora' (recommended for Colab T4, ~30 mins) or 'scratch' (custom 66M)")
    args = parser.parse_args()

    print("\n" + "🚂" * 30)
    print("   IRCTC-Query SLM — Google Colab Automated Pipeline")
    print(f"   Mode: {args.mode.upper()}")
    print("🚂" * 30 + "\n")

    # Step 1: Check GPU
    run_step("1. Check NVIDIA GPU", "nvidia-smi")

    # Step 2: Install dependencies
    req_file = os.path.join(SLM_ROOT, "requirements.txt")
    run_step("2. Install Requirements", f"pip install -q -r \"{req_file}\"")

    # Step 3: Run Data Generation if not already present
    data_dir = os.path.join(SLM_ROOT, "datasets")
    intent_data = os.path.join(data_dir, "intent", "train.jsonl")

    if not os.path.exists(intent_data):
        print("\n📂 Datasets not found. Generating synthetic & cleaned data...")
        run_step("3a. Clean Railway CSV", f"python \"{os.path.join(SLM_ROOT, 'data_pipeline', '01_clean_csv.py')}\"", ignore_error=True)
        run_step("3b. Generate RAG Policy Docs", f"python \"{os.path.join(SLM_ROOT, 'data_pipeline', '02_generate_rag_docs.py')}\"")
        run_step("3c. Generate Station Metadata", f"python \"{os.path.join(SLM_ROOT, 'data_pipeline', '03_generate_station_metadata.py')}\"")
        run_step("3d. Generate Intent Dataset", f"python \"{os.path.join(SLM_ROOT, 'data_pipeline', '04_generate_intent_dataset.py')}\"")
        run_step("3e. Generate Tool-Call Dataset", f"python \"{os.path.join(SLM_ROOT, 'data_pipeline', '05_generate_tool_call_dataset.py')}\"")
        run_step("3f. Generate Conversation Dataset", f"python \"{os.path.join(SLM_ROOT, 'data_pipeline', '07_generate_conversations.py')}\"")

    # Step 4: Validate Data
    run_step("4. Validate Datasets", f"python \"{os.path.join(SLM_ROOT, 'data_pipeline', '08_validate_datasets.py')}\"")

    # Step 5: Tokenizer (only needed for scratch mode)
    if args.mode == "scratch":
        run_step("5a. Train 32K SentencePiece Tokenizer", f"python \"{os.path.join(SLM_ROOT, 'tokenizer', 'train_tokenizer.py')}\"")
        run_step("5b. Test Tokenizer", f"python \"{os.path.join(SLM_ROOT, 'tokenizer', 'test_tokenizer.py')}\"")

        # Step 6: Training from scratch
        run_step("6a. Stage 1 Pretraining", f"python \"{os.path.join(SLM_ROOT, 'training', 'pretrain.py')}\" --epochs 2 --batch_size 16")
        run_step("6b. Stage 2 Domain Adapt", f"python \"{os.path.join(SLM_ROOT, 'training', 'domain_adapt.py')}\" --epochs 2")
        run_step("6c. Stage 3 SFT Fine-Tuning", f"python \"{os.path.join(SLM_ROOT, 'training', 'sft.py')}\" --epochs 3")
        final_model_dir = os.path.join(SLM_ROOT, "outputs", "final_model", "irctc_slm_final")
    else:
        # LoRA Mode (Fast & Proven for Colab)
        run_step("6. LoRA Fine-Tuning (4-bit QLoRA on TinyLlama)", f"python \"{os.path.join(SLM_ROOT, 'training', 'lora_finetune.py')}\" --epochs 2")
        final_model_dir = os.path.join(SLM_ROOT, "outputs", "lora_model")

    # Step 7: Run Evaluation Suite
    run_step("7. Evaluate Accuracy & Latency", f"python \"{os.path.join(SLM_ROOT, 'training', 'evaluate.py')}\" --model_path \"{final_model_dir}\"", ignore_error=True)

    # Step 8: Package Results
    zip_path = os.path.join(SLM_ROOT, "outputs", "irctc_slm_colab_package.zip")
    print(f"\n📦 Zipping output model and evaluation reports to: {zip_path}")
    shutil.make_archive(zip_path.replace(".zip", ""), "zip", os.path.join(SLM_ROOT, "outputs"))

    print("\n" + "🎉" * 30)
    print("   TRAINING PIPELINE FINISHED SUCCESSFULLY!")
    print(f"   Outputs: {final_model_dir}")
    print(f"   Download zip: {zip_path}")
    print("🎉" * 30 + "\n")


if __name__ == "__main__":
    main()
