# 📊 IRCTC-Query — Project Presentation Guide
## Your Job: Build the Final Year Project PPT

> **READ THIS ENTIRE FILE FIRST.**
> This document tells you exactly what slides to make, what text/points to write on each slide, what diagrams to include, and what design to follow. Make it look premium.

---

## 🎨 Design Theme

| Element | Specification |
|---|---|
| Background | Dark navy / charcoal (#0A0F1E) |
| Primary Accent | Indian Railways Orange (#FF5200) |
| Text | White (#FFFFFF) for headings, Light grey (#B0B8C1) for body |
| Font | Inter or Poppins (Google Fonts) |
| Icons | Railway/AI themed illustrations |
| Style | Modern dark tech theme with subtle gradients and orange accents |

Use: **Google Slides**, **Canva Pro**, or **PowerPoint** — all fine.
Canva template suggestion: Search "Dark Tech Startup Pitch" — customize with orange.

---

## 📋 Slide Structure (20 Slides)

---

### Slide 1 — Title / Cover

**Layout:** Full bleed dark background, centered text

```
Title:      IRCTC-Query
Subtitle:   A Multilingual AI Railway Assistant
            Powered by a Small Language Model (SLM)

Team:       [Your Names, Enrollment Numbers]
Guide:      [Guide Name, Department]
College:    [College Name]
Year:       2026
```

**Visual:** Railway track illustration fading into neural network nodes on the right side.
**Footer:** Department + Year

---

### Slide 2 — Problem Statement

**Title:** The Problem We're Solving 🚂

**Content (bullet points):**
- Indian Railways serves **over 14 million passengers daily** — the world's 4th largest network
- Current IRCTC interface is **English-only** and requires navigating complex menus
- **65%+ of India's population prefers their native language** for digital services
- Users must know exact train numbers, station codes — no conversational interface exists
- Existing chatbots are rule-based and break on slight query variations
- **No single assistant handles** train search + PNR + live status + booking in one place

**Visual:** Split image — messy IRCTC UI vs simple chat interface

---

### Slide 3 — Proposed Solution

**Title:** Our Solution: IRCTC-Query 💡

**Content:**
> A multilingual conversational AI assistant that lets users query Indian Railways information in their native language — using a purpose-built Small Language Model.

**Key Capabilities (use icons):**
- 🌐 6 Languages: English, Hindi, Marathi, Bengali, Telugu, Tamil
- 🔍 Natural language train search
- 📍 Live running status
- 💰 Fare and seat availability
- 📋 PNR status check
- 📚 Railway policy questions (cancellation, tatkal, refund)
- 🎟️ Mock booking demo

---

### Slide 4 — Innovation & Novelty

**Title:** What Makes This Novel 🧠

**Content:**
1. **Custom SLM**: 66.7M parameter transformer trained from scratch — not a generic ChatGPT wrapper
2. **Domain-Specific Training**: Model is specifically trained on railway terminology, intents, and entities
3. **Multilingual from Ground Up**: 32K BPE tokenizer trained on 6 Indian languages simultaneously
4. **Tool-Calling Architecture**: SLM generates structured JSON → backend executes API calls → verified response
5. **Hallucination Prevention**: All AI responses are verified against live API data before being shown
6. **RAG for Policies**: Railway policy documents stored in vector DB for accurate, grounded answers

**Visual:** Simple diagram comparing "Generic LLM (GPT)" vs "IRCTC-Query SLM" for railway queries

---

### Slide 5 — System Architecture (Main Diagram)

**Title:** System Architecture Overview 🏗️

**Diagram (draw this carefully):**

```
┌─────────────────────────────────────────────────────────────┐
│                    USER (6 Languages)                        │
└──────────────────────────┬──────────────────────────────────┘
                           │ Natural Language Query
                           ▼
┌─────────────────────────────────────────────────────────────┐
│              FRONTEND (Next.js + TypeScript)                  │
│        Chat UI · Language Selector · Train Cards             │
└──────────────────────────┬──────────────────────────────────┘
                           │ REST API / JSON
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                 BACKEND (FastAPI + Python)                    │
│  ┌──────────────┐  ┌───────────────┐  ┌───────────────┐    │
│  │   SLM Model  │  │  Tool Router  │  │  RAG Service  │    │
│  │  (66.7M par) │  │               │  │    (Qdrant)   │    │
│  │  Intent +    │→ │  search_trains│  │  Policy Docs  │    │
│  │  Tool Call   │  │  get_status   │  │               │    │
│  └──────────────┘  │  get_fare     │  └───────────────┘    │
│                    │  check_pnr    │                        │
│                    └───────┬───────┘                        │
│  ┌──────────────┐          │         ┌───────────────┐      │
│  │  PostgreSQL  │          │         │     Redis     │      │
│  │  (69K trains)│          │         │   (Sessions + │      │
│  │  4,000+      │          │         │    Cache)     │      │
│  │  stations    │          ▼         └───────────────┘      │
└─────────────────────────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│               RailRadar API (Live Data)                      │
│    Live Status · Fare · Availability · PNR                   │
└─────────────────────────────────────────────────────────────┘
```

---

### Slide 6 — SLM Architecture

**Title:** Small Language Model Architecture 🧠

**Content:**
| Property | Value |
|---|---|
| Architecture | Decoder-only Transformer |
| Parameters | ~66.7 Million |
| Layers | 12 Transformer blocks |
| Hidden Dimension | 512 |
| Attention Heads | 8 |
| FFN Activation | SwiGLU |
| Position Encoding | RoPE (Rotary) |
| Normalization | RMSNorm (Pre-norm) |
| Vocabulary | 32,000 BPE tokens |
| Context Window | 1,024 tokens |
| Tokenizer | SentencePiece BPE |

**Visual:** Simple transformer block diagram showing:
```
Input Tokens
    ↓
Embedding (32K × 512)
    ↓
[×12] RMSNorm → Multi-Head Attention (RoPE) → RMSNorm → SwiGLU FFN
    ↓
Final RMSNorm
    ↓
LM Head → Tool Call JSON / Natural Language
```

---

### Slide 7 — Data Sources

**Title:** Datasets Used 📊

**Table:**

| Dataset | Source | Size | Purpose |
|---|---|---|---|
| Railway Timetable CSV | Indian Railways (2015) | 69,000 rows | Train/station data |
| IndicCorp v2 | AI4Bharat/HuggingFace | 300K samples × 5 langs | Multilingual pretraining |
| Samanantar | AI4Bharat/HuggingFace | 1.5M+ pairs | EN-Indic parallel text |
| Railway Policies | Indian Railways website | ~50 documents | RAG knowledge base |
| Synthetic Intent Data | Generated | 50,000+ examples | Intent classification training |
| Synthetic Tool Calls | Generated | 20,000+ examples | Tool-call format training |

**Note:** All live data (live status, fare, availability, PNR) comes from the **RailRadar API** at runtime.

---

### Slide 8 — Training Pipeline

**Title:** Model Training Pipeline 🏋️

**Flow diagram:**

```
Stage 1: Pretraining
  └─ Multilingual text (EN+HI+MR+BN+TE+TA)
  └─ Causal Language Modeling (next-token prediction)
  └─ 50,000 steps, LR 3e-4 cosine

Stage 2: Domain Adaptation
  └─ Railway-specific text from CSV
  └─ Continues pretraining on domain corpus
  └─ 10,000 steps, LR 1e-4

Stage 3: Supervised Fine-Tuning (SFT)
  └─ 50K intent examples + 20K tool-call examples
  └─ Instruction format: [INST] query [/INST] response
  └─ 5,000 steps, LR 5e-5

Output: Model that classifies intent + generates tool calls
```

**Alternative (if GPU unavailable):**
> LoRA fine-tuning of TinyLlama-1.1B on Colab T4 in 2-4 hours

---

### Slide 9 — Multilingual Support

**Title:** 6 Languages, One Model 🌐

**Show 6 example queries and their generated tool calls:**

| Language | User Query | Intent |
|---|---|---|
| English | "Show trains from Mumbai to Delhi tomorrow" | SEARCH_TRAIN |
| Hindi | "मुंबई से दिल्ली ट्रेन दिखाओ" | SEARCH_TRAIN |
| Marathi | "मला मुंबईहून पुण्याला जायचं आहे" | SEARCH_TRAIN |
| Bengali | "হায়দ্রাবাদ থেকে কলকাতা ট্রেন" | SEARCH_TRAIN |
| Telugu | "హైదరాబాద్ నుండి చెన్నైకి ట్రైన్" | SEARCH_TRAIN |
| Tamil | "சென்னையிலிருந்து பெங்களூருக்கு ரயில்" | SEARCH_TRAIN |

All produce: `{"tool": "search_trains", "arguments": {...}}`

---

### Slide 10 — Tool-Calling Flow

**Title:** How Tool Calling Works 🔧

**Flow (draw as numbered steps):**

```
① User: "Where is train 12952 right now?"
          ↓
② Language Detection: en
          ↓
③ SLM Inference:
   Intent: TRAIN_STATUS
   Tool Call: {"tool": "get_train_status", "arguments": {"train_number": "12952"}}
          ↓
④ Tool Router routes to RailRadar API
          ↓
⑤ API Response: {"current_station": "Bhopal", "delay": 15, ...}
          ↓
⑥ Verification: Cross-check API data
          ↓
⑦ Response Generation:
   "Train 12952 Mumbai Rajdhani is currently at Bhopal Junction.
    It is running 15 minutes late. Expected arrival at New Delhi: 08:30"
          ↓
⑧ Frontend displays formatted card
```

---

### Slide 11 — RAG Architecture

**Title:** Retrieval-Augmented Generation (RAG) 📚

**For policy questions:**

```
User: "What is the cancellation charge for 3A tickets?"
    ↓
Embed query with multilingual embedding model
    ↓
Vector similarity search in Qdrant (cosine distance)
    ↓
Retrieve top 3 relevant text chunks from railway policy docs
    ↓
Pass chunks as context to SLM for grounded response
    ↓
"The cancellation charge for 3A tickets is ₹90 if cancelled
 more than 48 hours before departure..."
```

**Visual:** Simple diagram showing Documents → Chunks → Embeddings → Qdrant → Query → Retrieved Chunks → SLM → Response

---

### Slide 12 — Database Design

**Title:** Database Architecture 🗄️

**3 databases explained:**

**PostgreSQL (Relational)**
- Tables: `trains`, `stations`, `train_stops`, `conversation_sessions`, `conversation_messages`, `mock_bookings`
- 69,000+ routes from 2015 railway data
- Used for static train schedules and session history

**Redis (Cache + Sessions)**
- Conversation sessions with 30-min TTL
- API response cache (5-min TTL) to prevent rate limiting
- Reduces RailRadar API calls by ~80%

**Qdrant (Vector DB)**
- Railway policy documents stored as vector embeddings
- 384-dimensional embeddings using multilingual MiniLM
- Used for semantic similarity search in RAG

---

### Slide 13 — API Endpoints

**Title:** Backend REST APIs 📡

**Table (key endpoints):**

| Endpoint | Method | Description |
|---|---|---|
| `/api/chat` | POST | Main conversational AI endpoint |
| `/api/search/trains` | GET | Search trains between stations |
| `/api/train/{number}/live` | GET | Real-time train status |
| `/api/train/{number}/fare` | GET | Fare between stations |
| `/api/train/{number}/seats` | GET | Seat availability |
| `/api/pnr/{pnr}` | GET | PNR status lookup |
| `/api/rag/query` | POST | Railway policy query |
| `/api/booking` | POST | Mock booking (demo) |

All responses: JSON, auto-documented via FastAPI Swagger at `/docs`

---

### Slide 14 — Evaluation Metrics

**Title:** Evaluation Results 📈

**Planned metrics (fill in actual values after training):**

| Metric | Target | Our Result |
|---|---|---|
| Intent Classification Accuracy | > 85% | [fill] |
| Intent Macro F1 | > 0.80 | [fill] |
| Entity Extraction Precision | > 0.80 | [fill] |
| Tool Call Accuracy | > 80% | [fill] |
| Language Detection Accuracy | > 95% | [fill] |
| Perplexity | < 50 | [fill] |
| Inference Latency (CPU) | < 500ms | [fill] |
| Model Size (FP16) | ~134 MB | [fill] |

**Ablation Study Results:**
Show bar chart comparing configurations A through G (see ARCHITECTURE.md):
- Baseline vs Domain Adapt vs +Tool Calling vs +Distillation vs Quantized versions

---

### Slide 15 — UI/UX Demo Screenshots

**Title:** Application Demo 💻

**Show 4 screenshot tiles:**

1. **Main Chat Interface** — Dark mode, chat with Hindi query
2. **Train Search Results** — Cards with multiple trains
3. **Live Train Status** — Delay indicator, current location
4. **Language Switcher** — 6 language buttons visible

**Or:** Show a QR code to the live demo URL (if deployed) or record a 30-second screen recording to play.

---

### Slide 16 — Technical Stack Summary

**Title:** Complete Tech Stack 🛠️

**Four columns:**

| AI/ML | Backend | Frontend | Infrastructure |
|---|---|---|---|
| PyTorch | FastAPI | Next.js 14 | Docker |
| SentencePiece | SQLAlchemy | TypeScript | Docker Compose |
| HuggingFace | Redis | Tailwind CSS | PostgreSQL |
| Qdrant | AsyncPG | shadcn/ui | Redis |
| Sentence Transformers | Uvicorn | Zustand | Qdrant |
| PEFT/LoRA (alt) | Alembic | Framer Motion | RailRadar API |

---

### Slide 17 — Challenges & Solutions

**Title:** Challenges We Overcame ⚡

| Challenge | Our Solution |
|---|---|
| No Indian railway NLP dataset | Generated 70K+ synthetic examples from railway CSV |
| Script diversity across 6 languages | SentencePiece BPE with 0.9995 character coverage |
| API rate limiting (RailRadar free tier) | Redis caching layer — 5-min TTL, 80% cache hit rate |
| Model hallucination | Verification service cross-checks every response against live API |
| Limited compute for training | LoRA on TinyLlama as fallback — runs on free Colab T4 |
| Static 2015 railway data | Live data from RailRadar API for all real-time queries |

---

### Slide 18 — Future Work

**Title:** Future Enhancements 🚀

**Planned next steps:**
1. **Voice Interface** — Speech-to-text for queries, text-to-speech for responses
2. **Real IRCTC API Integration** — Move from demo to actual booking
3. **More Languages** — Gujarati, Kannada, Odia, Punjabi
4. **Mobile App** — React Native wrapper for iOS/Android
5. **Train Recommendation** — ML-based suggestion based on user history
6. **On-device Inference** — INT4 quantized model for offline use
7. **Multi-modal** — Process photos of physical tickets for PNR extraction

---

### Slide 19 — Team & Roles

**Title:** Meet the Team 👥

| Name | Role | What They Built |
|---|---|---|
| [Lead Name] | Project Lead + Backend + Frontend | System architecture, FastAPI backend, Next.js frontend |
| [Member 1] | AI/ML Engineer | SLM model, tokenizer, training pipeline |
| [Member 2] | Presentation | Project documentation, PPT, report |
| [Member 3] | [Assign something useful] | Testing, data preprocessing, evaluation |

**Guide:** [Guide Name], [Department]

---

### Slide 20 — Thank You / Q&A

**Layout:** Full bleed, centered

```
Thank You 🙏

Questions & Answers

GitHub: github.com/[your-repo]
Demo:   [Your demo URL]

"Making Indian Railways accessible to every Indian,
 in every language."
```

**Visual:** Indian railway map with orange highlighted routes + neural network overlay

---

## 📎 Additional Tips

1. **Keep each slide to 5-7 bullet points max** — don't put paragraphs on slides
2. **Use real numbers** — "69,000 route records", "14 million daily passengers", "66.7M parameters"
3. **Diagrams > text** — Every technical slide should have a diagram
4. **Dark background looks WAY better** in projector rooms — use dark theme
5. **Font size minimum 20pt** for body text, 40pt+ for headings
6. **Orange = primary color** — buttons, borders, highlights
7. **Print 2 copies** — for guide and external examiner
8. **Prepare to explain**: architecture diagram, tool calling flow, and ablation study — professors WILL ask about these

## 📝 Report Abstract (copy-paste for the written report)

> This paper presents IRCTC-Query, a multilingual AI-powered assistant for the Indian Railways domain. The system employs a custom-built ~66.7 million parameter decoder-only transformer language model, trained on a curated multilingual corpus encompassing English, Hindi, Marathi, Bengali, Telugu, and Tamil. The model is designed to classify user intent, extract domain-specific entities, and generate structured JSON tool-call outputs that are routed to live railway data APIs. A Retrieval-Augmented Generation (RAG) pipeline using Qdrant vector database handles policy-oriented queries. Comprehensive ablation experiments evaluate the contribution of domain adaptation, supervised fine-tuning, and quantization. Results demonstrate that the system achieves [X]% intent classification accuracy with sub-500ms inference latency on commodity hardware, making it suitable for real-world deployment.

---

## 📬 Contact
Questions to lead (Junaid). Don't add extra slides without checking.
