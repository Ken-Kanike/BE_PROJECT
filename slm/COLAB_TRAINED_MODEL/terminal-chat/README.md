# 🚄 IRCTC-Query SLM — Terminal & Web Chat Interface

This folder contains the **Web Chat Interface** and **Terminal Interactive Shell** for the fine-tuned IRCTC SLM model.

It references:
- **LoRA Adapter:** `../irctc_slm_lora_package/lora_model`
- **Base Weights:** `../TinyLlama-1.1B-Chat-v1.0`

---

## 🌟 1. Web Chat Interface (FastAPI + Dual-Pane UI)

Features real-time step streaming:
- **Step 1:** Neural SLM Inference
- **Step 2:** Tool Call Extraction
- **Step 3:** Railway API Execution
- **Step 4:** Conversational Natural Language Synthesis
- **Right Pane:** Live JSON Inspector with telemetry

### How to Run:
```powershell
# Inside this folder:
cd COLAB_TRAINED_MODEL\terminal-chat
python app.py
```

Then open your browser at:
👉 **`http://localhost:8000`**

---

## 💻 2. Terminal CLI Shell

If you prefer testing directly inside your command prompt:
```powershell
# Inside this folder:
python test_slm_terminal.py
```
Or test a single query:
```powershell
python test_slm_terminal.py -q "Train 12951 abhi kahan pahunchi hai?"
```
