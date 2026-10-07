# 🚆 IRCTC-Query SLM — Setup & Execution Guide

This guide explains how to set up, download the required base model, and run the **IRCTC Multilingual Small Language Model (SLM)** locally.

---

## 📌 Overview

- **Included in Git:** The fine-tuned LoRA adapter (`irctc_slm_lora_package/lora_model/`, ~50MB), tokenizers, evaluation reports, terminal CLI, and web chat interface.
- **Excluded from Git (`.gitignore`):** The foundation base model (`TinyLlama-1.1B-Chat-v1.0/model.safetensors`, ~2.2GB), which cannot be stored on GitHub due to file size limits.

The system requires both the **base model** and the **fine-tuned LoRA adapter** to perform multilingual railway intent classification, tool calling, and response synthesis.

---

## ⚙️ 1. Environment & Prerequisites

Ensure you have **Python 3.10+** installed.

### Create and Activate Virtual Environment
```bash
# Windows
python -m venv venv
.\venv\Scripts\activate

# Linux / macOS
python3 -m venv venv
source venv/bin/activate
```

### Install Required Dependencies
```bash
# 1. Install PyTorch (Choose GPU or CPU):
# For NVIDIA GPU (CUDA 12.1+):
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121

# For CPU-only:
pip install torch torchvision torchaudio

# 2. Install Transformers, PEFT, and Web dependencies:
pip install transformers peft accelerate huggingface_hub fastapi uvicorn sse-starlette pydantic requests
```

---

## 📥 2. Download the Base Model Weights (`TinyLlama-1.1B-Chat-v1.0`)

Place the base model in `slm/COLAB_TRAINED_MODEL/TinyLlama-1.1B-Chat-v1.0/`.

### Option A: Python 1-Liner (Recommended — All Platforms)

From the repository root (`BE_PROJECT/`):
```bash
python -c "from huggingface_hub import snapshot_download; snapshot_download(repo_id='TinyLlama/TinyLlama-1.1B-Chat-v1.0', local_dir='slm/COLAB_TRAINED_MODEL/TinyLlama-1.1B-Chat-v1.0', allow_patterns=['*.safetensors', '*.json'])"
```

Or from inside `slm/COLAB_TRAINED_MODEL/`:
```bash
python -c "from huggingface_hub import snapshot_download; snapshot_download(repo_id='TinyLlama/TinyLlama-1.1B-Chat-v1.0', local_dir='TinyLlama-1.1B-Chat-v1.0', allow_patterns=['*.safetensors', '*.json'])"
```

### Option B: Using Hugging Face CLI
```bash
pip install huggingface_hub
huggingface-cli download TinyLlama/TinyLlama-1.1B-Chat-v1.0 --local-dir slm/COLAB_TRAINED_MODEL/TinyLlama-1.1B-Chat-v1.0
```

### Option C: Using Git LFS
```bash
git clone https://huggingface.co/TinyLlama/TinyLlama-1.1B-Chat-v1.0 slm/COLAB_TRAINED_MODEL/TinyLlama-1.1B-Chat-v1.0
```

### Option D: Automatic Fallback
> 💡 If you do not download the weights locally, both `test_slm_terminal.py` and `terminal-chat/app.py` will automatically load `"TinyLlama/TinyLlama-1.1B-Chat-v1.0"` directly from the Hugging Face Hub cache upon first launch.

---

## 📂 3. Directory Layout Verification

Once downloaded, your `slm/COLAB_TRAINED_MODEL/` directory should look like this:

```
slm/COLAB_TRAINED_MODEL/
├── setup.md                                   <-- This Guide
├── ARCHITECTURE.md                            <-- Complete Architecture Blueprint
├── TESTING_GUIDE.md                           <-- Evaluation & Testing Guide
│
├── TinyLlama-1.1B-Chat-v1.0/                  <-- Downloaded Base Model (~2.2 GB, gitignored)
│   ├── model.safetensors
│   └── config.json
│
├── irctc_slm_lora_package/                    <-- Tracked in Git (~50 MB)
│   ├── lora_model/
│   │   ├── adapter_model.safetensors          <-- Fine-tuned LoRA weights
│   │   ├── adapter_config.json
│   │   ├── tokenizer.json
│   │   └── train_info.json
│   ├── evaluation_results/
│   │   ├── eval_report.json
│   │   └── eval_report.md
│   ├── evaluate_lora.py
│   └── lora_finetune.py
│
├── terminal-chat/                             <-- Dual-Pane Web UI & FastAPI Server
│   ├── app.py
│   ├── railway_engine.py
│   ├── test_slm_terminal.py
│   └── static/
│       ├── index.html
│       ├── style.css
│       └── app.js
│
└── test_slm_terminal.py                       <-- Interactive CLI Testing Tool
```

---

## 🚀 4. Running the System

### Mode 1: Dual-Pane Web Interface & API (Recommended)
Launches the full FastAPI server with live SSE streaming, dual-pane conversational chat, and real-time execution telemetry.

```bash
cd slm/COLAB_TRAINED_MODEL/terminal-chat
python app.py
```
Open your browser at: **`http://localhost:8000`**

- **Left Pane:** Conversational chat interface with multilingual query suggestions.
- **Right Pane:** Real-time 4-step pipeline inspector (Raw Output → Parsed Tool Schema → Live API Telemetry → Final Response).

---

### Mode 2: Interactive Terminal Chat CLI
Run a direct terminal chat session:

```bash
cd slm/COLAB_TRAINED_MODEL
python test_slm_terminal.py
```
Type any query in English, Hindi, Hinglish, Bengali, Tamil, Telugu, or Marathi. Type `exit` to quit.

---

### Mode 3: Multilingual Benchmark Demo
Run 7 preset multi-lingual test queries covering train search, live running status, PNR status, seat availability, and IRCTC policy:

```bash
cd slm/COLAB_TRAINED_MODEL
python test_slm_terminal.py --demo
```

---

### Mode 4: Single Query CLI Test
Test an individual query directly without entering interactive mode:

```bash
cd slm/COLAB_TRAINED_MODEL

# Live running status
python test_slm_terminal.py -q "Train 12951 abhi kahan pahunchi hai?"

# Hindi train search
python test_slm_terminal.py -q "मुंबई से नई दिल्ली की ट्रेन बताओ कल"

# PNR Status
python test_slm_terminal.py -q "PNR 4521896325 ka status batao"

# English policy
python test_slm_terminal.py -q "What are the Tatkal cancellation charges?"
```

---

### Mode 5: Run Full Evaluation Benchmarks
Evaluate the LoRA model across the test split and generate performance metrics:

```bash
cd slm/COLAB_TRAINED_MODEL/irctc_slm_lora_package
python evaluate_lora.py
```

---

## 🛠️ Troubleshooting

- **CUDA Out of Memory (OOM):** The scripts automatically detect if CUDA is available and fall back to CPU. To force CPU inference on low-memory machines, set `CUDA_VISIBLE_DEVICES=""`.
- **Windows Console Encoding:** If Indian language characters or emojis display as `???` in Windows cmd/PowerShell, the scripts already enable UTF-8 mode. You can also run: `chcp 65001` before launching Python.
- **Port 8000 in use:** If port 8000 is occupied, launch with: `uvicorn app:app --port 8080` inside `slm/COLAB_TRAINED_MODEL/terminal-chat`.
