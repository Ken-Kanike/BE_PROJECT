# 🧠 IRCTC-Query SLM — Small Language Model Engineering & Deliverable Handbook

> **EXECUTIVE STATUS: MODEL DEVELOPED & BENCHMARKED (100% JSON VALIDITY)**  
> The core AI Brain of IRCTC-Query has been developed by fine-tuning **TinyLlama-1.1B-Chat-v1.0** via **QLoRA (Rank 16, Alpha 32)** on Google Colab T4 GPU.  
> It replaces the initial experimental 66.7M from-scratch concept with a vastly superior, production-ready deliverable achieving **100% valid JSON tool calling** and **100% tool selection accuracy** across 7 Indian language groups.

---

## 📌 1. Strategic Architecture Evolution: From Scratch vs QLoRA

During initial engineering, two pathways were designed:
1. **Experimental Prototype:** A custom ~66.7M parameter Decoder-only Transformer trained from scratch.
2. **Production Pathway (Adopted & Completed):** **QLoRA Fine-Tuning of `TinyLlama-1.1B-Chat-v1.0`** using 4-bit NormalFloat (NF4) base weights and trainable low-rank adapters ($r=16, \alpha=32$).

### Why QLoRA Won for Production:
| Metric | 66.7M From Scratch (Initial Plan) | TinyLlama-1.1B + QLoRA (Delivered) |
|---|---|---|
| **Base Language Foundation** | Zero prior knowledge (must learn grammar from 0) | Pretrained on 3 Trillion tokens (robust grammar & multilingual base) |
| **JSON Syntax Reliability** | Fragile (~70-80% parse rate) | **100.0% valid JSON syntax** |
| **Tool Selection Accuracy** | ~75-85% | **100.0% across all 7 languages** |
| **Deliverable Package Size** | ~268 MB FP32 weights | **50.5 MB LoRA adapter** (cleanly tracked in Git) |
| **Training Time (T4 GPU)** | ~2.5 - 3 hours | **~66.7 minutes** |
| **Final Training Loss** | ~1.4 - 1.8 | **0.0448** (near-perfect domain convergence) |

---

## 📊 2. Verified Benchmark Results Across 7 Languages

The deliverable in `slm/COLAB_TRAINED_MODEL/irctc_slm_lora_package` was evaluated on an unseen validation split across **all 7 language groups**:

| Language Group | Script / Dialect | Valid JSON % | Tool Selection Acc % | Arg-Field Acc % | Intent Acc % |
|---|---|---|---|---|---|
| **English (`en`)** | Latin | **100.0%** | **100.0%** | **90.0%** | **100.0%** |
| **Hindi (`hi`)** | Devanagari | **100.0%** | **100.0%** | **95.3%** | **86.7%** |
| **Hinglish (`hinglish`)** | Romanized Hindi | **100.0%** | **100.0%** | **89.3%** | **80.0%** |
| **Marathi (`mr`)** | Devanagari | **100.0%** | **100.0%** | **86.0%** | **100.0%** |
| **Bengali (`bn`)** | Eastern Nagari | **100.0%** | **100.0%** | **87.3%** | **93.3%** |
| **Telugu (`te`)** | Telugu script | **100.0%** | **100.0%** | **92.0%** | **73.3%** |
| **Tamil (`ta`)** | Tamil script | **100.0%** | **100.0%** | **81.3%** | **80.0%** |
| **OVERALL AVERAGE** | **Multilingual** | **100.0%** | **100.0%** | **88.8%** | **87.6%** |

*Evaluation Artifacts:* [`eval_report.md`](file:///c:/Users/junai/Desktop/BE_PROJECT/slm/COLAB_TRAINED_MODEL/irctc_slm_lora_package/evaluation_results/eval_report.md) & [`eval_report.json`](file:///c:/Users/junai/Desktop/BE_PROJECT/slm/COLAB_TRAINED_MODEL/irctc_slm_lora_package/evaluation_results/eval_report.json).

---

## 🧩 3. How the Model Operates

### 1. Prompt Ingestion Format
The model is fine-tuned on ChatML-style tokens:
```text
<|user|>
{user_query}
<|assistant|>
```

### 2. Deterministic JSON Tool Call Emission
For actionable queries (running status, train search, PNR lookup, seat availability), the model directly outputs a strict JSON tool payload:
```json
{"tool": "get_running_status", "arguments": {"train_number": "12951"}}
```
```json
{"tool": "search_trains", "arguments": {"source": "MMCT", "destination": "NDLS", "journey_date": "2026-10-15"}}
```
```json
{"tool": "get_pnr_status", "arguments": {"pnr_number": "4521896325"}}
```

---

## 📂 4. Module Directory Structure

```
slm/
├── README.md                          ← THIS HANDBOOK
├── BUILD_PLAN.md                      ← Production SLM serving & scaling blueprint
├── SETUP.MD                           ← Instructions to download ~2.2GB base model
├── ARCHITECTURE.md                    ← Full mathematical & neural architecture deep dive
│
├── COLAB_TRAINED_MODEL/               ← MODEL DELIVERABLE DIRECTORY
│   ├── irctc_slm_lora_package/        ← Trained LoRA adapter package (~50.5 MB, in Git)
│   │   ├── lora_model/                ← Adapter weights & tokenizer configs
│   │   │   ├── adapter_model.safetensors
│   │   │   ├── adapter_config.json
│   │   │   └── tokenizer.json
│   │   ├── evaluation_results/        ← 7-Language benchmark reports
│   │   │   ├── eval_report.md
│   │   │   └── eval_report.json
│   │   ├── evaluate_lora.py           ← Benchmark runner script
│   │   └── lora_finetune.py           ← Original Colab training script
│   │
│   ├── terminal-chat/                 ← Prototype Server & Web UI (Validation Proof)
│   │   ├── app.py                     ← FastAPI server with SSE streaming
│   │   ├── railway_engine.py          ← Tool execution & multilingual response engine
│   │   └── static/                    ← Dual-pane browser dashboard
│   │
│   ├── test_slm_terminal.py           ← CLI testing tool (interactive, demo, query modes)
│   └── TinyLlama-1.1B-Chat-v1.0/      ← Base model weights (downloaded locally, gitignored)
│
└── datasets/                          ← 119,973 verified Indian Railways training records
    ├── intent/                        ← Intent classification records
    ├── tool_calls/                    ← Structured tool-calling records
    ├── conversations/                 ← Multi-turn dialogue trees
    └── rag_docs/                      ← Official railway policy documents
```

---

## 🧪 5. Testing the Model Locally

Follow the instructions in [`slm/SETUP.MD`](file:///c:/Users/junai/Desktop/BE_PROJECT/slm/SETUP.MD) to download the base model weights, then run:

### A. Terminal Interactive Shell
```bash
cd slm/COLAB_TRAINED_MODEL
python test_slm_terminal.py
```

### B. 7-Language Benchmark Demo
```bash
python test_slm_terminal.py --demo
```

### C. Prototype Dual-Pane Web Server
```bash
cd slm/COLAB_TRAINED_MODEL/terminal-chat
python app.py
```
Open `http://localhost:8000` to interact with the model via a visual browser interface.

---

## 🚀 6. Next Step: Production Scale Deployment

The prototype server (`terminal-chat/app.py`) successfully validated that the model works. However, to scale to a **real, live production system**:
1. Replace simulated responses with **real RailRadar live REST API calls**.
2. Connect policy questions to **Supabase `pgvector` for live RAG**.
3. Implement **Upstash Redis** for sub-15ms caching and stateful multi-turn session memory.
4. Integrate with the production **Next.js 14 frontend**.

For the complete technical implementation details, refer to **[`slm/BUILD_PLAN.md`](file:///c:/Users/junai/Desktop/BE_PROJECT/slm/BUILD_PLAN.md)** and the global **[`PLAN_FOR_NEXT.md`](file:///c:/Users/junai/Desktop/BE_PROJECT/PLAN_FOR_NEXT.md)**.
