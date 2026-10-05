# 🧠 IRCTC-Query SLM — Teammate Training & Data Handbook

> **FOR THE SLM ENGINEER / TEAMMATE:**
> Your mission is to train and evaluate the core multilingual Small Language Model (SLM) for Indian Railways natural language understanding and structured tool calling.
> Everything has been pre-configured, datasets are generated and validated, and execution scripts are ready.

---

## 📌 1. Mission Overview

You are building the AI Brain that:
1. **Understands Railway Queries** in 6 Indian languages + Hinglish: English, Hindi (हिंदी), Marathi (मराठी), Bengali (বাংলা), Telugu (తెలుగు), Tamil (தமிழ்), and Romanized Hinglish.
2. **Performs Intent Classification & Slot Extraction** across 8 core intents (Search, PNR, Live Status, Fare, Seat Availability, Policy, Clarification, Out-of-Scope).
3. **Decodes Structured Tool-Call Actions** in strict JSON matching real backend APIs (e.g. `search_trains`, `get_running_status`, `create_irctc_deeplink`).
4. **Resolves Relative Dates**: Automatically maps natural words like *"kal"*, *"tomorrow"*, *"repu"*, *"naale"* into normalized ISO dates (`YYYY-MM-DD`).

---

## 💻 2. Hardware Options

| Platform | Recommended Setup | Training Time |
|---|---|---|
| **Google Colab (Recommended)** | Free Tier **T4 GPU** (16GB VRAM) | **~30–40 mins** (LoRA) / **~2.5 hrs** (Scratch) |
| **Kaggle** | Free **P100 / T4×2 GPU** (30 hrs/week) | **~25–35 mins** |
| **Local PC / Laptop** | NVIDIA GTX 1660 / RTX 3050 / RTX 4060+ | Supported |

> 💡 **No GPU on your laptop?** Use Google Colab! You do **not** need an expensive GPU on your personal machine.

---

## 📊 3. The Verified Training Datasets (`slm/datasets/`)

All datasets have been generated, enriched with native script station names, and validated with **0 errors** (119,973 verified records):

```
slm/datasets/
├── intent/
│   ├── train.jsonl                   (65,450 records, 7 language groups)
│   └── val.jsonl                     (11,550 records, validation split)
├── tool_calls/
│   ├── tool_calls_train.jsonl        (23,788 structured tool-call actions)
│   └── tool_calls_val.jsonl          (4,198 validation records)
├── conversations/
│   ├── conversations_train.jsonl     (12,738 multi-turn dialogue trees)
│   └── conversations_val.jsonl       (2,249 validation dialogues)
├── railway_domain/
│   ├── real_trains_2026.json         (Live 2026 fleet: Vande Bharat, Rajdhani, Shatabdi)
│   ├── real_stations_2026.json       (Live station directory)
│   ├── real_domain_corpus_2026.txt   (Domain pretraining text)
│   └── railway_clean.csv             (Cleaned master timetable: 69,006 rows)
└── rag_docs/
    ├── tatkal_policy.txt             (Official Tatkal booking circulars)
    ├── cancellation_policy.txt       (Cancellation refund slabs)
    └── refund_policy.txt             (TDR filing rules & timelines)
```

---

## ⚡ 4. Fast Track: 1-Click Colab Execution

### Step 1: Open Colab
1. Go to [colab.research.google.com](https://colab.research.google.com).
2. Click **New Notebook** → Go to **Runtime → Change runtime type → Select "T4 GPU"** → Click **Save**.

### Step 2: Upload & Extract
Upload `irctc_slm_training_data.zip` and run in a cell:

```python
!unzip -q irctc_slm_training_data.zip
%cd slm
!pip install -q -r requirements.txt
```

### Step 3: Run the Automated Training Pipeline
```python
# Option A: Fast LoRA Fine-Tuning (Recommended: ~30 mins on T4 GPU)
!python colab_runner.py --mode lora

# OR Option B: Custom 66.7M from-scratch architecture (~2.5 hours)
!python colab_runner.py --mode scratch
```

This single command will:
1. Verify the GPU environment.
2. Check and validate all 119,973 dataset samples.
3. Train the model using mixed-precision FP16.
4. Run the benchmark evaluation suite across all 7 language groups.
5. Export the trained weights and evaluation reports into `outputs/`.

---

## 🛠️ 5. Step-by-Step Manual Execution

If you prefer to run and inspect each stage individually:

### 1. Tokenizer Training & Testing
```bash
# Trains 32K SentencePiece BPE tokenizer on multilingual + railway domain text
python tokenizer/train_tokenizer.py

# Verifies fertility rate and special tokens (<|system|>, <|user|>, <|assistant|>, <|tool_call|>)
python tokenizer/test_tokenizer.py
```

### 2. Model Training Pathways

#### Pathway A: Fast 4-bit LoRA Fine-Tuning (Colab Free Tier)
```bash
python training/lora_finetune.py --epochs 2 --batch_size 4 --accum_steps 4
```
*Base Model:* `TinyLlama/TinyLlama-1.1B-Chat-v1.0` (or `Qwen/Qwen2.5-1.5B-Instruct`).  
*Memory footprint:* Under 5.5 GB VRAM.

#### Pathway B: Custom 66.7M Architecture (From Scratch)
```bash
# Stage 1: Causal LM Pretraining
python training/pretrain.py --epochs 2 --batch_size 16 --accum_steps 4

# Stage 2: Railway Domain Adaptation
python training/domain_adapt.py --epochs 2

# Stage 3: Supervised Fine-Tuning (SFT) on Intent & Tool Calls
python training/sft.py --epochs 3 --batch_size 8 --accum_steps 4
```

---

## 📈 6. Benchmarking & Accuracy Evaluation

After training finishes, run the official benchmark suite:

```bash
python training/evaluate.py --model_path outputs/lora_model
# OR for scratch model:
python training/evaluate.py --model_path outputs/final_model/irctc_slm_final
```

This produces two presentation-ready files in `outputs/evaluation_results/`:
1. `eval_report.json`: Exact accuracy, F1 score, and latency metrics.
2. `eval_report.md`: Formatted Markdown report to paste directly into your final project review presentation slides!

---

## 🎮 7. Interactive Terminal Testing

Test the trained model interactively in real time:

```bash
python model/inference.py
```

Try these queries to verify multilingual capabilities:
- *"Where is train 12951 right now?"*
- *"12301 की लाइव रनिंग स्थिति क्या है?"* (Hindi)
- *"Bhai kal mumbai se delhi ki train dikhao"* (Hinglish)
- *"पुणे ते मुंबई जाणाऱ्या गाड्यांची यादी दाखवा"* (Marathi)
- *"হাওড়া থেকে নতুন দিল্লির ট্রেন সন্ধান করুন"* (Bengali)
- *"సికింద్రాబాద్ నుండి తిరుపతి వెళ్లే రైళ్లు"* (Telugu)
- *"சென்னை முதல் மதுரை செல்லும் ரயில்கள்"* (Tamil)

---

## 📦 8. Final Deliverables for Your Team

When your run is complete, zip and send these back to your team lead:
1. `outputs/lora_model/` or `outputs/final_model/`: Model weights + tokenizer config.
2. `outputs/evaluation_results/eval_report.md`: Benchmark metrics report.
3. `tokenizer/tokenizer_model/irctc_spm.model`: Custom 32K SentencePiece vocabulary.
