# 🏗️ IRCTC-Query SLM — Architecture Deep Dive

## Overview

IRCTC-Query is a **~66.7M parameter Decoder-only Transformer** built from scratch in PyTorch. It is designed to be the smallest possible model that can reliably perform railway-domain intent classification, entity extraction, and structured tool-call generation across 6 Indian languages.

---

## Architecture Summary

| Component | Specification |
|---|---|
| Architecture | Decoder-only Transformer (GPT-style) |
| Total Parameters | **~66.7M** |
| Transformer Layers | 12 |
| Hidden Dimension (d_model) | 512 |
| Attention Heads | 8 |
| Head Dimension | 64 (= 512/8) |
| FFN Inner Dimension | 2,048 |
| FFN Activation | **SwiGLU** |
| Position Encoding | **RoPE** (Rotary Position Embedding) |
| Normalization | **RMSNorm** (Pre-norm) |
| Vocabulary Size | **32,000** tokens |
| Context Window | **1,024** tokens |
| Tokenizer | SentencePiece BPE |
| Framework | PyTorch |
| Precision | BF16/FP16 training, INT8/INT4 inference |
| Weight Tying | Embedding ↔ LM Head (saves ~16M params) |

---

## Parameter Breakdown

### Token Embedding
```
vocab_size × d_model
= 32,000 × 512
= 16,384,000 parameters
```

### Per Transformer Layer

**Multi-Head Self-Attention (Q, K, V, O projections):**
```
4 × (d_model × d_model)
= 4 × (512 × 512)
= 1,048,576 parameters
```

**SwiGLU FFN (3 linear layers):**
```
3 × (d_model × d_ff)
= 3 × (512 × 2,048)
= 3,145,728 parameters
```

**RMSNorm (2 per block, tiny):**
```
2 × 512 = 1,024 parameters
```

**Total per layer: ~4,194,304**

### 12 Layers Total
```
4,194,304 × 12 = 50,331,648
```

### Grand Total
```
Embedding:  16,384,000
12 Layers:  50,331,648
Final Norm:        512
─────────────────────
TOTAL:     ~66,716,160  (~66.7M)
```

> Note: With weight tying (embedding = lm_head), we don't count lm_head separately.

---

## Component Deep Dives

### 1. RMSNorm (Root Mean Square Layer Normalization)

Used instead of LayerNorm for simplicity and speed.

**Formula:**
```
RMSNorm(x) = x / RMS(x) × γ

where RMS(x) = sqrt(mean(x²) + ε)
and γ is a learnable scale parameter
```

**Why RMSNorm over LayerNorm?**
- Removes mean centering (simpler)
- Same or better performance empirically
- Used in LLaMA, Mistral, Gemma
- Faster computation

**Pre-norm placement** (applied BEFORE attention/FFN, not after):
```
x = x + Attention(RMSNorm(x))
x = x + FFN(RMSNorm(x))
```
Pre-norm training is more stable than post-norm.

---

### 2. Causal Multi-Head Self-Attention

Each input token is allowed to attend **only to itself and previous tokens** (causal mask). This enables next-token prediction (language modeling).

**Attention formula:**
```
Attention(Q, K, V) = softmax(QKᵀ / √dₖ) × V
```

**Shape flow:**
```
Input: [B, T, 512]
       ↓ QKV projection (Linear: 512 → 1536)
Q, K, V: each [B, T, 512]
       ↓ Reshape to heads
Q, K, V: [B, 8, T, 64]  (8 heads × 64 dim)
       ↓ Apply RoPE to Q, K
       ↓ Attention scores: [B, 8, T, T]
       ↓ Causal mask: upper triangle = -inf
       ↓ Softmax
       ↓ × V: [B, 8, T, 64]
       ↓ Reshape
Output: [B, T, 512]
       ↓ Output projection (Linear: 512 → 512)
```

**Causal mask example (T=4):**
```
Token 1 → can attend to: [Token 1]
Token 2 → can attend to: [Token 1, Token 2]
Token 3 → can attend to: [Token 1, Token 2, Token 3]
Token 4 → can attend to: [Token 1, Token 2, Token 3, Token 4]
```
Implemented as: `scores.masked_fill(triu_mask, -inf)`

---

### 3. Rotary Position Embedding (RoPE)

Unlike learned absolute position embeddings, RoPE injects position information directly into the Q and K matrices using rotation in complex space.

**Key idea:** Rotate Q and K by angle proportional to token position.

**Why RoPE?**
- No extra parameters (unlike learned embeddings)
- Better generalization to longer sequences
- Used in LLaMA, Mistral, GPT-NeoX, Gemma
- Preserves relative position information

**Implementation sketch:**
```python
# For dimension pair (i, i+1) in Q/K:
θᵢ = 1 / (10000^(2i/d))

# For token at position m:
rotate Q[m] by angle m × θᵢ
rotate K[m] by angle m × θᵢ

# The dot product Q·Kᵀ then naturally encodes relative position (m-n)
```

---

### 4. SwiGLU Feed-Forward Network

Instead of the standard `FFN(x) = max(0, xW₁)W₂`, we use SwiGLU:

```
SwiGLU(x) = (SiLU(xW₁) ⊙ (xW₃)) W₂

where SiLU(x) = x × sigmoid(x)  [Sigmoid Linear Unit]
```

**Three linear projections:**
- `W₁: 512 → 2048` (gate path)
- `W₃: 512 → 2048` (value path)
- `W₂: 2048 → 512` (output)

**Why SwiGLU?**
- Gates the information flow (element-wise multiplication)
- Empirically outperforms ReLU and GeLU on language tasks
- Used in LLaMA, PaLM, Mistral

---

### 5. Weight Tying

The input embedding matrix and the output language model head matrix are **shared**:

```python
self.lm_head.weight = self.embed.weight
```

This means the same 32,000 × 512 matrix is used for:
1. Converting input token IDs to embeddings (token → vector)
2. Converting final hidden states to logits (vector → probability over vocab)

**Benefit:** Saves ~16.4M parameters without performance loss. Well-established technique since Press & Wolf (2016).

---

### 6. SentencePiece BPE Tokenizer (32K)

**Training corpus:** Balanced mixture of:
- English text (railway descriptions, Wikipedia)
- Hindi text (IndicCorp)
- Marathi text (IndicCorp)
- Bengali text (IndicCorp)
- Telugu text (IndicCorp)
- Tamil text (IndicCorp)
- Railway terminology (station names, train names, codes)
- Romanized Indic (code-mixed text)

**Special tokens:**
- `<pad>` = 0
- `<unk>` = 1
- `<s>` = 2 (BOS)
- `</s>` = 3 (EOS)
- Railway intent tokens: `SEARCH_TRAIN`, `PNR_STATUS`, etc.
- Class codes: `SL`, `3A`, `2A`, `1A`, `CC`, `2S`

**character_coverage = 0.9995** ensures coverage of all Indic scripts.

---

## Training Pipeline

### Stage 1: Pretraining (Causal Language Modeling)
```
Objective: Next-token prediction
Loss: Cross-entropy on shifted tokens
Data: ~300-500M tokens (multilingual + railway)
Steps: 50,000+
LR: 3e-4 → cosine decay to 3e-5
```

### Stage 2: Railway Domain Adaptation
```
Objective: CLM on railway-specific text
Data: 20-50M railway domain tokens
Steps: ~10,000
LR: 1e-4
```

### Stage 3: Supervised Fine-Tuning (SFT)
```
Objective: Intent classification + tool call generation
Data: 50,000 intent examples + 20,000 tool call examples
Format: [INST] query [/INST] JSON response
Steps: ~5,000
LR: 5e-5
```

---

## Training Hyperparameters

| Hyperparameter | Value | Reason |
|---|---|---|
| Optimizer | AdamW | Standard for transformers |
| β₁ | 0.9 | Standard |
| β₂ | 0.95 | Slightly higher for better stability |
| Weight decay | 0.1 | Regularization |
| LR schedule | Cosine with warmup | Standard |
| Warmup steps | 2,000 | Avoids initial instability |
| Gradient clip | 1.0 | Prevents exploding gradients |
| Batch size | 16 (GPU) / 2 (CPU) | Fit in VRAM |
| Sequence length | 1,024 tokens | Context window |
| Dropout | 0.1 | Regularization during training |

---

## Inference

The model generates JSON tool calls autoregressively using **top-p (nucleus) sampling**:

```
1. User query → tokenize → input_ids
2. model.forward(input_ids) → logits
3. logits[:,-1,:] / temperature  [scale by temperature]
4. Sort descending, cumsum → find top-p cutoff
5. Sample from top-p distribution
6. Append next token, repeat until </s> or max_new_tokens
```

**For intent classification:** Temperature = 0.1 (near-greedy, deterministic)
**For natural language response:** Temperature = 0.7 (some creativity)

---

## Ablation Experiments

The project runs 7 experimental configurations to measure contribution of each component:

| Exp | Domain Adapt | Multilingual SFT | Tool Calling | Distillation | Quantization |
|---|---|---|---|---|---|
| A (Baseline) | ❌ | ✅ | ❌ | ❌ | ❌ |
| B | ✅ | ✅ | ❌ | ❌ | ❌ |
| C | ✅ | ✅ | ✅ | ❌ | ❌ |
| D | ✅ | ✅ | ✅ | ✅ | ❌ |
| E | ✅ | ✅ | ✅ | ✅ | INT8 |
| F | ✅ | ✅ | ✅ | ✅ | INT4 |
| G (LoRA) | ✅ | ✅ | ✅ | ❌ | INT8 |

---

## Quantization (Post-Training)

After training, the model will be quantized for faster CPU inference:

| Format | Size | Speedup | Accuracy Drop |
|---|---|---|---|
| FP32 | ~268 MB | 1× | 0% (baseline) |
| FP16 | ~134 MB | 1.5-2× | ~0% |
| INT8 | ~67 MB | 2-3× | ~1-2% |
| INT4 | ~34 MB | 3-4× | ~3-5% |

Tools: `bitsandbytes`, `ONNX Runtime`, `llama.cpp` (GGUF format)

---

## Comparison: From-Scratch vs LoRA

| Aspect | From-Scratch SLM | TinyLlama + LoRA |
|---|---|---|
| Base model | None | TinyLlama-1.1B |
| GPU needed | Yes (≥6GB) | Yes (free Colab T4) |
| Training time | 20-40h | 2-4h |
| Model size | ~67M params | 1.1B base + adapters |
| Railway specialization | Full control | Limited by base |
| Research novelty | Higher | Lower |
| Fallback option | No | Yes |

> **Primary approach:** Train from scratch (higher academic value)
> **Fallback:** LoRA on TinyLlama if GPU unavailable

---

## Tool Call Output Format

The SLM must learn to output valid JSON tool calls. Example outputs:

```json
{"tool": "search_trains", "arguments": {"source": "MMCT", "destination": "NDLS", "date": "2026-10-15", "travel_class": "3A", "quota": "GN"}}
```

```json
{"tool": "get_pnr_status", "arguments": {"pnr_number": "2345678901"}}
```

```json
{"tool": "get_train_status", "arguments": {"train_number": "12952", "journey_date": "2026-10-15"}}
```

These are parsed by the backend Tool Router and used to call the appropriate RailRadar API endpoint.

---

## Research Questions This Architecture Answers

1. Can a ~67M parameter model learn railway-domain NLP in 6 languages?
2. How much does railway-domain adaptation improve intent F1?
3. Can a compact SLM reliably generate structured JSON tool calls?
4. What is the accuracy-size trade-off at INT8/INT4 quantization?
5. Does distillation from a larger teacher improve the compact student?
