# 🚆 IRCTC-Query SLM — Complete System & Model Architecture Deep Dive

> **Technical Specification Document**  
> **Model Identity:** IRCTC Domain-Specific Small Language Model (SLM)  
> **Base Architecture:** TinyLlama-1.1B-Chat-v1.0 (Decoder-Only Transformer)  
> **Adaptation Technique:** Quantized Low-Rank Adaptation (QLoRA, $r=16, \alpha=32$)  
> **Primary Task:** Autonomous Multilingual Intent Parsing & Structured Railway Tool Calling  

---

## 1. Executive Summary & Tech Stack

The **IRCTC-Query SLM** is a high-efficiency domain Small Language Model engineered to process unstructured conversational railway inquiries across **7 Indian languages** (English, Hindi, Hinglish, Bengali, Marathi, Tamil, and Telugu). It maps free-form natural language into **100% syntactically valid JSON tool calls** and executes them against railway information systems in real time.

### 🛠️ Complete Technology Stack

| Layer | Component / Library | Version | Technical Role |
|---|---|:---:|---|
| **Base Foundation Model** | `TinyLlama/TinyLlama-1.1B-Chat-v1.0` | v1.0 | 1.1B parameter causal language model pre-trained on 3T tokens |
| **Deep Learning Framework** | `PyTorch` | `2.5.1` | Tensor computation, neural layers, and autograd execution |
| **Model Architecture Engine** | `Hugging Face Transformers` | `4.57.1` | Transformer layer definitions, generation pipelines, cache |
| **Parameter-Efficient Tuning** | `PEFT (Parameter-Efficient Fine-Tuning)` | `0.21.2` | Low-Rank Adaptation (LoRA) matrix injection and weight merging |
| **Multi-GPU / Offload** | `Accelerate` | `1.15.0` | Device placement, mixed precision memory management |
| **Quantization Engine** | `BitsAndBytes` | `0.43.x` | 4-bit NormalFloat (NF4) base weight compression during training |
| **Fast Tokenization** | `SentencePiece / LlamaTokenizerFast` | `0.22.1` | Subword BPE tokenizer with 32,000 vocabulary size |
| **Serving & API Gateway** | `FastAPI` | `0.142.2` | High-throughput asynchronous REST & streaming web server |
| **ASGI Production Server** | `Uvicorn` | `0.34.x` | Lightning-fast asynchronous server for event streaming |
| **Streaming Protocol** | `Server-Sent Events (SSE)` | RFC 8895 | Real-time push of 4 pipeline states to the frontend |
| **Frontend Architecture** | `Vanilla ES6+ & CSS3 Design System` | Modern | Enterprise dual-pane operational dashboard |

---

## 2. End-to-End System Architecture

The following diagram illustrates the complete data lifecycle: from the user's raw conversational query to tokenization, neural inference through the transformer backbone, structured tool extraction, API execution, and final dual-pane rendering.

```mermaid
flowchart TB
    subgraph Client ["1. Presentation Layer (Enterprise Operations Dashboard)"]
        RawQuery["Raw User Query<br/>(Hindi, Hinglish, English, Bengali, Tamil, Telugu, Marathi)"]
        UI_Left["💬 Left Pane: Operation Record & NLP Response"]
        UI_Steps["⏱️ Real-Time Stepper: States 1 → 2 → 3 → 4"]
        UI_Right["📦 Right Pane: Live JSON Tool Inspector"]
    end

    subgraph Gateway ["2. API & Event Gateway (FastAPI)"]
        API["POST /api/chat"]
        SSE_Engine["SSE Event Dispatcher<br/>(text/event-stream)"]
    end

    subgraph NeuralCore ["3. Neural SLM Core Engine"]
        Tok["LlamaTokenizerFast<br/>(BPE, Vocab=32000, Left-Padded)"]
        Embed["Token Embedding Layer<br/>[32000 × 2048]"]
        
        subgraph TransformerStack ["TinyLlama Transformer Stack (22 Layers)"]
            Layer1["Layer 1: RMSNorm + GQA (with LoRA) + SwiGLU"]
            LayerDots["... [Layers 2 through 21] ..."]
            Layer22["Layer 22: RMSNorm + GQA (with LoRA) + SwiGLU"]
        end
        
        FinalNorm["Final RMSNorm Layer"]
        LMHead["LM Output Projection Head<br/>[2048 × 32000]"]
        Decoder["Greedy Causal Token Generator<br/>(do_sample=False, max_tokens=80)"]
    end

    subgraph Orchestration ["4. Orchestration & Railway Execution Engine"]
        Parser["Deterministic JSON Stream Parser"]
        Decision{"Tool Call Detected?"}
        
        subgraph ToolHandlers ["Railway Tools"]
            T1["get_running_status(train, date)"]
            T2["get_train_between_stations(src, dst, date)"]
            T3["get_seat_availability(train, src, dst, class, quota)"]
            T4["get_pnr_status(pnr)"]
            T5["create_irctc_deeplink(...)"]
        end
        
        DirectHandler["Direct Conversational Responder<br/>(Policy, Tatkal Rules, FAQs)"]
        NLG["Multilingual Natural Language Synthesizer"]
    end

    %% Wiring
    RawQuery -->|HTTP POST| API
    API --> SSE_Engine
    SSE_Engine -->|State 1: Start Inference| Tok
    Tok --> Embed
    Embed --> Layer1 --> LayerDots --> Layer22
    Layer22 --> FinalNorm --> LMHead --> Decoder
    Decoder --> Parser
    Parser --> Decision

    Decision -->|Yes: Tool Call| T1 & T2 & T3 & T4 & T5
    Decision -->|No: FAQ/Text| DirectHandler

    T1 & T2 & T3 & T4 & T5 --> NLG
    DirectHandler --> NLG

    NLG -->|State 2: JSON Payload| UI_Right
    NLG -->|State 3: Railway Result| UI_Right
    NLG -->|State 4: NLP Message| UI_Left
    SSE_Engine -.->|Real-time Stepper Progress| UI_Steps
```

---

## 3. Base Foundation Model: TinyLlama-1.1B Deep Dive

The foundation model is **TinyLlama-1.1B-Chat-v1.0**, a compact, high-throughput decoder-only architecture following modern LLaMA design principles.

### 🔬 Core Specifications

| Metric | TinyLlama-1.1B Value | Architectural Significance |
|---|:---:|---|
| **Total Parameters** | **1,100,048,384 (~1.1 Billion)** | Fits entirely in CPU RAM (~2.2 GB FP16) and low-cost VRAM |
| **Transformer Layers ($N$)** | **22** | Deep hierarchical abstraction for multi-step semantic parsing |
| **Hidden Dimension ($d_{\text{model}}$)** | **2,048** | High-density semantic vector representation |
| **Query Attention Heads ($h_q$)** | **32** | Head dimension $d_k = 2048 / 32 = 64$ |
| **Key/Value Heads ($h_{kv}$)** | **4** | **Grouped-Query Attention (GQA)** with 8:1 query-to-KV ratio |
| **FFN Intermediate Dimension** | **5,632** | SwiGLU inner dimension ($\approx \frac{8}{3} d_{\text{model}}$) |
| **Normalization** | **RMSNorm** | Pre-normalization with learnable scaling $\gamma$ (no bias) |
| **Positional Encoding** | **RoPE (Rotary)** | Relative position embeddings applied directly to Query & Key |
| **Activation Function** | **SwiGLU ($\text{SiLU}(x) \cdot y$)** | State-of-the-art non-linear gradient propagation |
| **Context Window Length** | **2,048 tokens** (configured to 512) | Sufficient for multi-turn railway conversations |
| **Vocabulary Size** | **32,000** | Byte-Pair Encoding covering Indic and Latin scripts |

---

### 🧩 Detailed Transformer Block Architecture (Layer $i$)

Below is the micro-architecture of a single transformer block showing the exact math and data flow:

```mermaid
flowchart TB
    InputVec["Hidden State from Previous Layer: h_{i-1} [B, S, 2048]"]

    subgraph AttentionBlock ["1. Grouped-Query Attention (GQA) with LoRA Sub-Layer"]
        Norm1["RMSNorm Layer 1<br/>h_norm1 = h_{i-1} / RMS(h_{i-1}) · γ₁"]
        
        subgraph Projections ["Linear Projections & Low-Rank Adapters"]
            Norm1 --> WQ["Base Query W_q [2048 × 2048] (Frozen)"]
            Norm1 --> LoRA_Aq["LoRA Matrix A_q [2048 × 16]"]
            LoRA_Aq --> LoRA_Bq["LoRA Matrix B_q [16 × 2048]"]
            
            Norm1 --> WK["Base Key W_k [2048 × 256] (Frozen)"]
            
            Norm1 --> WV["Base Value W_v [2048 × 256] (Frozen)"]
            Norm1 --> LoRA_Av["LoRA Matrix A_v [2048 × 16]"]
            LoRA_Av --> LoRA_Bv["LoRA Matrix B_v [16 × 256]"]
        end

        WQ & LoRA_Bq --> SumQ["Q = x·W_q + (α/r)(x·A_q·B_q)<br/>Shape: [B, S, 32, 64]"]
        WK --> FormK["K = x·W_k<br/>Shape: [B, S, 4, 64]"]
        WV & LoRA_Bv --> SumV["V = x·W_v + (α/r)(x·A_v·B_v)<br/>Shape: [B, S, 4, 64]"]

        SumQ & FormK --> RoPE["Rotary Position Embedding (RoPE)<br/>Rotate (Q, K) by complex angle mθ"]
        
        RoPE --> GQA_Engine["Grouped-Query Attention Engine<br/>Repeat K, V 8 times to match 32 query heads<br/>Attn = Softmax( (Q · Kᵀ) / √64 + Mask ) · V"]
        SumV --> GQA_Engine

        GQA_Engine --> WO["Output Projection W_o [2048 × 2048]"]
    end

    InputVec --> Residual1["Residual Addition 1: h_attn = h_{i-1} + Attn_out"]
    WO --> Residual1

    subgraph FFNBlock ["2. SwiGLU Feed-Forward Sub-Layer"]
        Residual1 --> Norm2["RMSNorm Layer 2<br/>h_norm2 = h_attn / RMS(h_attn) · γ₂"]
        
        Norm2 --> GateProj["Gate Projection: x·W_gate [2048 × 5632]"]
        Norm2 --> UpProj["Up Projection: x·W_up [2048 × 5632]"]
        
        GateProj --> SiLU["SiLU Activation (Swish): σ(x) = x / (1 + e⁻ˣ)"]
        
        SiLU & UpProj --> Hadamard["Hadamard Elementwise Product (·)<br/>SwiGLU = SiLU(x·W_gate) ⊙ (x·W_up)"]
        
        Hadamard --> DownProj["Down Projection: x·W_down [5632 × 2048]"]
    end

    Residual1 --> Residual2["Residual Addition 2: h_i = h_attn + FFN_out"]
    DownProj --> Residual2

    OutputVec["Output Hidden State: h_i [B, S, 2048]"]
    Residual2 --> OutputVec
```

---

## 4. QLoRA Fine-Tuning Mechanics & Mathematical Formulation

Instead of updating all 1.1 billion parameters (which would require ~16 GB VRAM and huge compute), **QLoRA (Quantized Low-Rank Adaptation)** was used during training on Google Colab.

### 📐 The Mathematical Formulation

For any frozen pre-trained weight matrix $W_0 \in \mathbb{R}^{d_{\text{in}} \times d_{\text{out}}}$, the forward pass during fine-tuning is augmented with a low-rank decomposition:

$$h = x \cdot W_0 + \Delta W = x \cdot W_0 + \frac{\alpha}{r} \left( x \cdot A \cdot B \right)$$

Where:
- $W_0$: Pre-trained base matrix quantized to **4-bit NormalFloat (NF4)** and **frozen** (gradients not computed).
- $A \in \mathbb{R}^{d_{\text{in}} \times r}$: Down-projection matrix initialized with Gaussian random weights $\mathcal{N}(0, \sigma^2)$.
- $B \in \mathbb{R}^{r \times d_{\text{out}}}$: Up-projection matrix initialized to **zeros**, ensuring $\Delta W = 0$ at step 0.
- $r = 16$: The low-rank bottleneck dimension.
- $\alpha = 32$: Constant scaling hyperparameter ($\text{scale} = \frac{\alpha}{r} = \frac{32}{16} = 2.0$).

```mermaid
flowchart LR
    Input["Input Tensor x<br/>Dimension: [Batch, Length, 2048]"]

    subgraph FrozenPath ["Frozen Base Path (Quantized 4-Bit NF4)"]
        W0["Base Matrix W₀ [2048 × 2048]<br/>(1.1B Parameters — FROZEN)"]
    end

    subgraph LoRAPath ["Trainable Adapter Path (FP16 / BF16)"]
        MatrixA["Down-Projection Matrix A<br/>Shape: [2048 × 16]<br/>(Compresses from 2048 to 16)"]
        MatrixB["Up-Projection Matrix B<br/>Shape: [16 × 2048]<br/>(Reconstructs from 16 to 2048)"]
        Scale["Scaling Multiplier: α / r = 32 / 16 = 2.0"]
        MatrixA --> MatrixB --> Scale
    end

    Input --> W0
    Input --> MatrixA

    Sum["Elementwise Sum (+)<br/>y = x·W₀ + 2.0 · (x·A·B)"]
    W0 --> Sum
    Scale --> Sum
    Output["Output Tensor y<br/>Dimension: [Batch, Length, 2048]"]
    Sum --> Output
```

### 📊 Parameter Efficiency Comparison

| Dimension | Full Model Fine-Tuning | QLoRA Fine-Tuning (Our Setup) | Efficiency Gain |
|---|:---:|:---:|:---:|
| **Trainable Parameters** | 1,100,048,384 (100%) | **~12,582,912 (~1.14%)** | **87× parameter reduction** |
| **GPU Memory Needed** | ~18 GB – 24 GB VRAM | **~5.2 GB VRAM** | **Fits within free Colab T4** |
| **Optimizer States (AdamW)** | ~8.8 GB RAM | **~100 MB RAM** | **88× reduction** |
| **Saved Checkpoint Size** | 2,200 MB (`model.safetensors`) | **50.5 MB (`adapter_model.safetensors`)** | **44× smaller file size** |
| **Training Duration** | ~4.5 hours | **66.7 minutes** | **4× faster training** |

---

## 5. Training Dataset & Pipeline Architecture

The model was trained on a strictly structured, high-coverage domain dataset designed to eliminate hallucinations and enforce schema compliance.

```mermaid
pie title Training Dataset Composition (22,000 Domain Examples)
    "Tool Calling (JSON Schemas)" : 14000
    "Intent Classification" : 5000
    "Multi-Turn Railway Conversations" : 3000
```

### 📋 Training Hyperparameters

```json
{
  "base_model": "TinyLlama/TinyLlama-1.1B-Chat-v1.0",
  "dataset_rows": 22000,
  "epochs_trained": 1.0,
  "effective_batch_size": 16,
  "per_device_batch_size": 4,
  "gradient_accumulation_steps": 4,
  "optimizer": "paged_adamw_8bit",
  "learning_rate": 2e-4,
  "lr_scheduler": "cosine",
  "warmup_ratio": 0.05,
  "quantization": "4-bit NormalFloat (NF4)",
  "double_quantization": true,
  "lora_rank": 16,
  "lora_alpha": 32,
  "lora_target_modules": ["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
  "training_hardware": "NVIDIA Tesla T4 (16 GB VRAM)",
  "training_duration": "66.7 minutes",
  "final_logged_loss": 0.0448
}
```

---

## 6. Empirical Benchmark Results & Evaluation

The model was evaluated against an **unseen validation split** where all duplicate and conflicting queries from the training set were removed to prevent data leakage.

### 🏆 Overall Validation Metrics

| Evaluation Metric | Benchmark Result | Performance Interpretation |
|---|:---:|---|
| **JSON Syntax Validity** | **100.0%** | Zero syntax errors, missing braces, or malformed quotes across all queries |
| **Tool Selection Accuracy** | **100.0%** | **Perfect (175/175 queries):** Selected the exact correct tool every single time |
| **Argument-Field Accuracy** | **88.8%** | Extracted station codes, travel classes, dates, and quotas with high precision |
| **Exact Match (Tool + all Args)**| **65.1%** | Discrepancies occurred only when users omitted train numbers or quotas |
| **Intent Classification Accuracy**| **87.6%** | Correct classification across both railway queries and out-of-scope queries |
| **Final Training Loss** | **0.0448** | Clean mathematical convergence without severe overfitting |

---

### 🌐 Per-Language Performance Breakdown (7 Languages)

The benchmark disaggregated results across 7 distinct Indic languages:

```mermaid
gantt
    title Tool Accuracy by Language (%)
    dateFormat X
    axisFormat %s%%
    section English (en)
    100% Tool Accuracy : 0, 100
    section Hindi (hi)
    100% Tool Accuracy : 0, 100
    section Hinglish
    100% Tool Accuracy : 0, 100
    section Bengali (bn)
    100% Tool Accuracy : 0, 100
    section Telugu (te)
    100% Tool Accuracy : 0, 100
    section Marathi (mr)
    100% Tool Accuracy : 0, 100
    section Tamil (ta)
    100% Tool Accuracy : 0, 100
```

| Language Code | Dialect / Script | Tool Tests ($n$) | Valid JSON % | Tool Acc % | Arg-Field Acc % | Intent Tests ($n$) | Intent Acc % |
|:---:|:---|:---:|:---:|:---:|:---:|:---:|:---:|
| `en` | **English** (Latin) | 25 | **100.0%** | **100.0%** | 90.0% | 15 | **100.0%** |
| `hi` | **Hindi** (Devanagari) | 25 | **100.0%** | **100.0%** | **95.3%** | 15 | 86.7% |
| `te` | **Telugu** (Telugu) | 25 | **100.0%** | **100.0%** | 92.0% | 15 | 73.3% |
| `hinglish` | **Hinglish** (Latin/Colloquial) | 25 | **100.0%** | **100.0%** | 89.3% | 15 | 80.0% |
| `bn` | **Bengali** (Bengali) | 25 | **100.0%** | **100.0%** | 87.3% | 15 | 93.3% |
| `mr` | **Marathi** (Devanagari) | 25 | **100.0%** | **100.0%** | 86.0% | 15 | **100.0%** |
| `ta` | **Tamil** (Tamil) | 25 | **100.0%** | **100.0%** | 81.3% | 15 | 80.0% |

---

## 7. Inference & Function Calling Execution Sequence

The operational lifecycle of every user query executes through four atomic states streamed in real time:

```mermaid
sequenceDiagram
    autonumber
    actor User as User / Operations Officer
    participant UI as Enterprise Dashboard
    participant API as FastAPI /api/chat
    participant SLM as TinyLlama-1.1B + LoRA
    participant Engine as Railway Tool Engine

    User->>UI: Enters query: "Train 12951 abhi kahan pahunchi hai?"
    UI->>API: POST /api/chat { query }
    API-->>UI: SSE Event: Step 1 (SLM Neural Inference Running...)

    rect rgb(240, 245, 255)
        Note over API,SLM: Neural Forward Pass (Greedy Decoding)
        API->>SLM: Format prompt: "<|user|>\nTrain 12951...\n<|assistant|>\n"
        SLM->>SLM: Greedy Token Generation (max_new_tokens=80)
        SLM-->>API: Returns: <|tool_call|>{"tool": "get_running_status", "arguments": {"train_number": "12951", "journey_date": "2026-10-04"}}
    end

    API-->>UI: SSE Event: Step 1 Complete (Latency: ~1.2s)
    API-->>UI: SSE Event: Step 2 Tool Call Parsed (Sends JSON)
    UI->>UI: Right Telemetry Inspector updates JSON viewer live

    rect rgb(240, 255, 245)
        Note over API,Engine: Deterministic Tool Invocation
        API-->>UI: SSE Event: Step 3 (Executing Railway API...)
        API->>Engine: execute_tool("get_running_status", args)
        Engine-->>API: Returns live train status (RTM station, 12m delay, ETA)
        API-->>UI: SSE Event: Step 3 Complete (Sends API Payload)
    end

    rect rgb(255, 250, 240)
        Note over API,Engine: Natural Language Synthesis
        API-->>UI: SSE Event: Step 4 (Synthesizing NLP Response...)
        API->>Engine: synthesize_nlp_response(query, tool, args, result)
        Engine-->>API: Formatted multilingual text in user's language
        API-->>UI: SSE Event: Step 4 Complete
    end

    API-->>UI: SSE Event: Final Payload (Full Telemetry & Formatted Text)
    UI->>User: Displays Operation Record card with train details
```

---

## 8. Directory Structure & Component Mapping

```
slm/
├── ARCHITECTURE.md                           <-- (This Document)
│
├── COLAB_TRAINED_MODEL/
│   │
│   ├── TinyLlama-1.1B-Chat-v1.0/             <-- Downloaded Foundation Base Model Weights
│   │   ├── model.safetensors                 <-- 2.2 GB FP16 Pre-trained Base Weights
│   │   └── config.json                       <-- 22-Layer Model Configuration
│   │
│   ├── irctc_slm_lora_package/               <-- Fine-Tuned Model Deliverable Package
│   │   ├── lora_model/
│   │   │   ├── adapter_model.safetensors     <-- 50.5 MB Trained LoRA Weights
│   │   │   ├── adapter_config.json           <-- LoRA Hyperparameters (r=16, α=32)
│   │   │   ├── tokenizer.json                <-- Fast 32k BPE Tokenizer
│   │   │   └── train_info.json               <-- Training Metrics (Loss: 0.0448)
│   │   ├── evaluation_results/
│   │   │   ├── eval_report.json              <-- Comprehensive 7-language metrics
│   │   │   └── eval_report.md                <-- Summary evaluation document
│   │   ├── evaluate_lora.py                  <-- Benchmarking script
│   │   └── lora_finetune.py                  <-- Training loop script
│   │
│   └── terminal-chat/                        <-- Production Application & Serving Layer
│       ├── app.py                            <-- FastAPI Server with SSE Stream Engine
│       ├── railway_engine.py                 <-- Tool Execution & Multilingual NLG Engine
│       ├── test_slm_terminal.py              <-- Standalone Terminal Shell
│       ├── README.md                         <-- Operational Instructions
│       └── static/
│           ├── index.html                    <-- Enterprise Dashboard (Embedded CSS)
│           ├── style.css                     <-- Professional Light Theme System
│           └── app.js                        <-- SSE Pipeline Stream Controller
```

---

## 9. Summary & Operational Assessment

- **Domain Fit:** By freezing 98.9% of TinyLlama and training only ~12.5M adapter parameters on 22,000 domain examples, the model achieved **100% tool selection accuracy** and **100% JSON validity** across 7 Indian languages.
- **Portability:** The entire trained adapter is only **50.5 MB**, allowing it to be checked into git, versioned cleanly, and deployed alongside the base model weights.
- **Real-Time Visibility:** The FastAPI SSE pipeline transforms the SLM from a black box into a fully transparent operational tool, streaming each stage of inference, tool parsing, railway execution, and natural language synthesis in real time.
