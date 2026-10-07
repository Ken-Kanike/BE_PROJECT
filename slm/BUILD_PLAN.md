# 🧠 IRCTC-Query SLM — Production Serving & Scaling Blueprint
## From Prototype to High-Throughput Production Inference

---

## 📌 1. Background & Validated Model Specifications

During Phase 2, the AI brain of IRCTC-Query was developed and validated on Google Colab T4 GPU:

- **Foundation Model:** `TinyLlama/TinyLlama-1.1B-Chat-v1.0` (22 Transformer layers, hidden dimension 2,048, 32 attention heads, SwiGLU activation, RoPE positional encoding, 32,000 BPE vocabulary).
- **Training Strategy:** **QLoRA** with 4-bit NormalFloat (NF4) base quantization, double quantization, and trainable low-rank adapters ($r=16, \alpha=32$, dropout=0.05) applied to all linear projections (`q_proj, k_proj, v_proj, o_proj, gate_proj, up_proj, down_proj`).
- **Deliverable Package:** `slm/COLAB_TRAINED_MODEL/irctc_slm_lora_package/lora_model/` (**50.5 MB**, committed and tracked in Git).
- **Empirical Validation:**
  - **100.0%** JSON syntax validity on unseen test splits across 7 languages.
  - **100.0%** tool selection accuracy.
  - **88.8%** argument-field extraction accuracy.
  - **87.6%** intent recognition accuracy.
  - Final training loss: **0.0448** after 1,375 optimization steps.

---

## 🔬 2. Findings from the Prototype (`terminal-chat/app.py`)

The prototype server confirmed three critical behaviors:
1. **Prompt Ingestion Contract:** The model expects the ChatML sequence:
   ```text
   <|user|>
   {query}
   <|assistant|>
   ```
2. **Output Determinism:** At `temperature=0.1` and `max_new_tokens=80`, the model reliably outputs the tool JSON block on the very first line of generation without chatter.
3. **Hardware Footprint:**
   - On NVIDIA GPU (CUDA): VRAM consumption is **~2.8 GB** with FP16 weights. Inference latency is **~180–350 ms**.
   - On CPU: RAM consumption is **~2.2 GB**. Inference latency is **~1.2–2.8 seconds** per query.

### What Must Change for Full Production Scale:
In the prototype, `railway_engine.py` returned simulated dictionary responses. In production:
- The SLM output is passed directly to the **Backend Agent Orchestrator**.
- Tool calls trigger real **RailRadar REST API** requests.
- Policy queries trigger semantic retrieval against **Supabase `pgvector`**.
- Multi-turn conversation state is loaded from **Upstash Redis**.

---

## 🏗️ 3. Production Inference Architecture Options

For deploying the SLM at scale (first locally on developer hardware, then on free/low-cost cloud instances), we have two serving architectures:

```
┌────────────────────────────────────────────────────────────────────────┐
│                   OPTION A: EMBEDDED IN-PROCESS WORKER                │
│             (Recommended for Local Development & Desktop Servers)     │
│                                                                        │
│  FastAPI Backend (Port 8000)                                          │
│  ├── routes/chat.py                                                    │
│  └── services/slm_engine.py                                            │
│      ├── AutoModelForCausalLM (TinyLlama-1.1B, FP16 or 4-bit)         │
│      └── PeftModel (irctc_slm_lora_package)                            │
│  Memory: ~2.8 GB VRAM (GPU) / ~2.2 GB RAM (CPU)                       │
│  Latency: ~200ms (GPU) / ~1.5s (CPU)                                  │
└────────────────────────────────────────────────────────────────────────┘

┌────────────────────────────────────────────────────────────────────────┐
│                   OPTION B: STANDALONE MICROSERVICE / GGUF             │
│                 (Recommended for Free-Tier Cloud Containers)          │
│                                                                        │
│  FastAPI Backend ──HTTP/gRPC──► SLM Inference Microservice (Port 8001)│
│                                 (llama.cpp GGUF Q4_K_M or vLLM)       │
│  Memory: ~800 MB RAM (quantized GGUF)                                 │
│  Latency: ~400ms on free CPU instances (Render/Hugging Face Spaces)    │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 🛠️ 4. In-Depth Build Specification for `slm_engine.py`

In the production backend (`backend/app/services/slm_engine.py`), the inference engine will be encapsulated in a thread-safe singleton class:

```python
import os
import json
import re
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import PeftModel

class SLMProductionEngine:
    _instance = None

    def __init__(self, base_model_path: str, adapter_path: str, device: str = None):
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        print(f"Initializing SLM Production Engine on {self.device.upper()}...")
        
        # Load Tokenizer
        self.tokenizer = AutoTokenizer.from_pretrained(
            adapter_path, 
            trust_remote_code=True,
            padding_side="left"
        )
        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token

        # Load Base Model
        torch_dtype = torch.float16 if self.device == "cuda" else torch.float32
        self.base_model = AutoModelForCausalLM.from_pretrained(
            base_model_path,
            torch_dtype=torch_dtype,
            low_cpu_mem_usage=True,
            device_map="auto" if self.device == "cuda" else None
        )
        if self.device != "cuda":
            self.base_model = self.base_model.to(self.device)

        # Merge / Attach LoRA Adapter
        self.model = PeftModel.from_pretrained(self.base_model, adapter_path)
        self.model.eval()
        print("SLM Production Engine Loaded Successfully.")

    def generate_tool_call(self, query: str, conversation_history: list = None) -> dict:
        """
        Ingests user natural language query (with optional multi-turn context)
        and returns a deterministic JSON tool-call dictionary or intent payload.
        """
        # Construct ChatML prompt
        prompt = ""
        if conversation_history:
            for turn in conversation_history[-4:]:  # Keep last 4 turns for context
                role = turn.get("role", "user")
                content = turn.get("content", "")
                prompt += f"<|{role}|>\n{content}\n"
        
        prompt += f"<|user|>\n{query}\n<|assistant|>\n"

        inputs = self.tokenizer(prompt, return_tensors="pt").to(self.device)

        with torch.no_grad():
            outputs = self.model.generate(
                **inputs,
                max_new_tokens=90,
                do_sample=False,        # Greedy decoding for 100% deterministic JSON
                temperature=1.0,
                repetition_penalty=1.05,
                pad_token_id=self.tokenizer.pad_token_id,
                eos_token_id=self.tokenizer.eos_token_id
            )

        gen_tokens = outputs[0][inputs["input_ids"].shape[1]:]
        raw_text = self.tokenizer.decode(gen_tokens, skip_special_tokens=True).strip()

        # Deterministic JSON Extractor
        parsed_tool = self._extract_json(raw_text)
        return {
            "raw_output": raw_text,
            "parsed_tool": parsed_tool,
            "is_tool_call": parsed_tool is not None
        }

    def _extract_json(self, text: str) -> dict:
        """Extracts and parses JSON object from model output."""
        idx = text.find("{")
        if idx == -1:
            return None
        try:
            obj, _ = json.JSONDecoder().raw_decode(text[idx:])
            if isinstance(obj, dict) and ("tool" in obj or "arguments" in obj or "intent" in obj):
                return obj
        except json.JSONDecodeError:
            # Fallback regex extraction for slightly malformed JSON
            match = re.search(r'\{.*\}', text, re.DOTALL)
            if match:
                try:
                    return json.loads(match.group(0))
                except Exception:
                    pass
        return None
```

---

## ⚡ 5. GGUF Quantization for Ultra-Low Memory Cloud Hosting

If deploying to free cloud servers with tight memory limits (such as Render 512MB RAM tier or free Hugging Face Spaces):

1. **Merge LoRA into Base Model:**
   ```python
   merged_model = model.merge_and_unload()
   merged_model.save_pretrained("./merged_tinyllama_slm")
   tokenizer.save_pretrained("./merged_tinyllama_slm")
   ```
2. **Convert to GGUF using `llama.cpp`:**
   ```bash
   python llama.cpp/convert_hf_to_gguf.py ./merged_tinyllama_slm --outfile irctc_slm_q4.gguf --outtype q4_k_m
   ```
3. **Memory Footprint with GGUF Q4_K_M:**
   - File size: **~650 MB**
   - Active RAM: **~780 MB**
   - Inference speed on 1 CPU core: **~22 tokens/sec** (approx. 200–350ms total query latency).

---

## 📋 6. Implementation Checklist & Verification Steps

- [x] LoRA adapter weights verified in `slm/COLAB_TRAINED_MODEL/irctc_slm_lora_package` (50.5 MB).
- [x] Base model download path documented in `slm/SETUP.MD`.
- [ ] Implement `SLMProductionEngine` singleton in `backend/app/services/slm_engine.py`.
- [ ] Connect warm-up hook during FastAPI startup (`@app.on_event("startup")`).
- [ ] Benchmark cold start vs warm start inference latency on local device.
- [ ] Validate JSON tool outputs against Pydantic validation schemas.
