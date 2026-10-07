# 🚆 IRCTC SLM Model Evaluation & Testing Guide

This guide summarizes how well your fine-tuned **IRCTC SLM LoRA Model** is performing based on the validation benchmarks and explains how to run the interactive terminal testing tool.

---

## 1. 📊 How Well is the Model Working?

Your model was fine-tuned on **TinyLlama-1.1B-Chat** using QLoRA (Rank = 16, Alpha = 32) over **22,000 domain examples** (14k tool calls + 5k intents + 3k conversations) for 1 epoch, converging to a low training loss of **0.0448**.

It was evaluated on strictly **unseen validation datasets** across **7 Indian languages** (English, Hindi, Bengali, Hinglish, Marathi, Tamil, Telugu):

### 🎯 Key Evaluation Metrics

| Metric | Score | Assessment |
|---|:---:|---|
| **Tool Selection Accuracy** | **100.0%** | **Flawless**: Across all 175 test queries in all 7 languages, the model chose the correct tool 100% of the time. |
| **Valid JSON Generation** | **100.0%** | **Perfect**: Never produced broken JSON or syntax errors. |
| **Argument-Field Accuracy** | **88.8%** | **High**: Successfully extracted station codes, dates, classes, and quotas from natural language. |
| **Exact Match (Tool + all Args)** | **65.1%** | **Solid**: Failure cases primarily occurred when the user query was ambiguous (e.g., didn't specify train number or quota), leading the model to supply valid defaults. |
| **Intent Classification Accuracy** | **87.6%** | **Strong**: High understanding of general IRCTC queries and user intents. |

---

### 🌐 Performance Across Languages

| Language | Valid JSON % | Tool Selection % | Argument Accuracy % | Intent Accuracy % |
|:---|:---:|:---:|:---:|:---:|
| **English (en)** | 100.0% | 100.0% | 90.0% | **100.0%** |
| **Hindi (hi)** | 100.0% | 100.0% | **95.3%** | 86.7% |
| **Telugu (te)** | 100.0% | 100.0% | 92.0% | 73.3% |
| **Hinglish** | 100.0% | 100.0% | 89.3% | 80.0% |
| **Bengali (bn)** | 100.0% | 100.0% | 87.3% | 93.3% |
| **Marathi (mr)** | 100.0% | 100.0% | 86.0% | **100.0%** |
| **Tamil (ta)** | 100.0% | 100.0% | 81.3% | 80.0% |

> **Verdict**: The model is performing **exceptionally well** for a 1.1B parameter SLM. It reliably triggers tool calls with valid JSON and handles multilingual Indian train queries with high semantic fidelity.

---

## 2. 💻 Terminal-Based Testing Tool (`test_slm_terminal.py`)

A lightweight CLI tool has been created to test the model locally.

### Location:
- In workspace root: [`test_slm_terminal.py`](file:///c:/Users/junai/Desktop/BE_PROJECT/slm/test_slm_terminal.py)
- Inside the package: [`COLAB_TRAINED_MODEL/irctc_slm_lora_package/test_slm_terminal.py`](file:///c:/Users/junai/Desktop/BE_PROJECT/slm/COLAB_TRAINED_MODEL/irctc_slm_lora_package/test_slm_terminal.py)

---

### 🚀 Example Commands to Run

#### Option A: Interactive Shell (Recommended)
Launch the interactive shell where you can type any query in any language:
```bash
python test_slm_terminal.py
```
Inside the interactive shell:
- Type any question or query (e.g., `Train 12951 status batao`, `Find trains from Delhi to Mumbai tomorrow`).
- Type `demo` to run preset multilingual test cases.
- Type `exit` to quit.

---

#### Option B: Run Pre-Configured Multilingual Demo
Run a battery of 7 test queries spanning multiple languages and intents:
```bash
python test_slm_terminal.py --demo
```

---

#### Option C: One-Shot Query from Command Line
Test a single query directly from your terminal:

**1. Live Running Status (Hinglish):**
```bash
python test_slm_terminal.py -q "Train 12951 abhi kahan pahunchi hai?"
```

**2. Train Search (Hindi):**
```bash
python test_slm_terminal.py -q "मुंबई से नई दिल्ली की ट्रेन बताओ कल"
```

**3. PNR Status (Hinglish):**
```bash
python test_slm_terminal.py -q "PNR 4521896325 ka status batao"
```

**4. Train Search (English):**
```bash
python test_slm_terminal.py -q "Find trains from Pune to Nagpur tomorrow"
```

**5. Tamil Train Query:**
```bash
python test_slm_terminal.py -q "சென்னை முதல் மதுரை செல்லும் ரயில்கள்"
```

**6. IRCTC Policy / FAQ:**
```bash
python test_slm_terminal.py -q "What are the Tatkal cancellation charges?"
```

---

### 📝 Note on First Execution
On first run, `transformers` will automatically download the base model weights (`TinyLlama/TinyLlama-1.1B-Chat-v1.0`, ~2.2 GB) into your HuggingFace cache (`~/.cache/huggingface/hub/`). Subsequent runs will load locally and instantly. If you have an NVIDIA GPU with CUDA, it will automatically run in 4-bit; on CPU, it will run in float32.
