# 🚀 IRCTC-Query SLM — Google Colab & Kaggle Training Guide

> **FOR THE TEAMMATE RESPONSIBLE FOR MODEL TRAINING:**
> Follow these exact steps. You do **not** need an expensive GPU on your personal laptop.
> You can run everything on **Google Colab Free Tier (T4 GPU)** in **under 45 minutes**.

---

## ⚡ Option 1: 1-Click Automated Colab Run (Recommended)

### Step 1: Open Google Colab
1. Go to [colab.research.google.com](https://colab.research.google.com).
2. Click **New Notebook**.
3. Go to **Runtime → Change runtime type → Select "T4 GPU"** → Click **Save**.

### Step 2: Upload the Code
1. Zip the entire `slm/` folder and `data/` folder on your local machine.
2. In Colab, click the 📁 **Files** icon on the left panel.
3. Drag and drop `slm.zip` and `data.zip` (or upload via Google Drive).
4. Run this cell in Colab:

```python
# Unzip code and data
!unzip -q slm.zip
!unzip -q data.zip
%cd slm
```

### Step 3: Run the 1-Click Pipeline
In a new code cell, run:

```python
# Fast LoRA mode (Recommended: ~30 mins on T4 GPU)
!python colab_runner.py --mode lora
```

*OR if you want to train the custom 66.7M parameter architecture from scratch:*
```python
!python colab_runner.py --mode scratch
```

### What this automatically does:
1. Installs all required libraries (`torch`, `transformers`, `peft`, `bitsandbytes`, `sentencepiece`)
2. Cleans the railway dataset and generates all 50K+ synthetic multilingual training examples
3. Runs the training loop with mixed-precision FP16 on the T4 GPU
4. Evaluates accuracy across all 6 Indian languages (EN, HI, MR, BN, TE, TA)
5. Packages the resulting weights, tokenizers, and evaluation reports into `irctc_slm_colab_package.zip` ready to download!

---

## 🛠️ Option 2: Step-by-Step Manual Execution

If you want to run each phase manually to observe the progress and loss graphs:

### 1. Install Dependencies
```bash
!pip install -q torch transformers datasets sentencepiece tokenizers accelerate peft trl bitsandbytes scikit-learn tqdm
```

### 2. Prepare Training Data
```bash
!python data_pipeline/01_clean_csv.py
!python data_pipeline/02_generate_rag_docs.py
!python data_pipeline/03_generate_station_metadata.py
!python data_pipeline/04_generate_intent_dataset.py
!python data_pipeline/05_generate_tool_call_dataset.py
!python data_pipeline/07_generate_conversations.py
!python data_pipeline/08_validate_datasets.py
```

### 3. Option A — LoRA Fine-Tuning (TinyLlama-1.1B or Qwen2.5-0.5B)
```bash
!python training/lora_finetune.py --epochs 2 --batch_size 4 --accum_steps 4
```

### 3. Option B — Train Custom 66.7M Model from Scratch
```bash
# A. Train 32K SentencePiece Tokenizer
!python tokenizer/train_tokenizer.py
!python tokenizer/test_tokenizer.py

# B. Stage 1: Pre-training (CLM)
!python training/pretrain.py --epochs 2 --batch_size 16

# C. Stage 2: Domain Adaptation
!python training/domain_adapt.py --epochs 2

# D. Stage 3: Supervised Fine-Tuning (SFT)
!python training/sft.py --epochs 3 --batch_size 8
```

### 4. Run Evaluation Suite
```bash
!python training/evaluate.py --model_path outputs/final_model/irctc_slm_final
```

### 5. Test Live in Terminal / Notebook
```python
from model.inference import IRCTCInferenceEngine

engine = IRCTCInferenceEngine(model_path="outputs/final_model/irctc_slm_final")
res = engine.chat("मुंबई से नई दिल्ली की ट्रेन बताओ")
print(res)
```

---

## 📊 Expected Deliverables for Review 1 & 2
When done, you will have:
1. `outputs/final_model/` or `outputs/lora_model/`: Model weights + tokenizer files.
2. `outputs/evaluation_results/eval_report.md`: Benchmark metrics report to paste into the final year project presentation and paper!
3. `irctc_spm.model`: Custom Indian Railways 32,000 BPE vocabulary.
