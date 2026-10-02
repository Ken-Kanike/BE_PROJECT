# 🚆 IRCTC-Query — Multilingual Indian Railways AI Assistant
### Final Year B.E. Project | 4-Member Team Engineering Blueprint

---

## 🌟 Executive Summary

**IRCTC-Query** is a production-grade, domain-specific AI conversational assistant for Indian Railways. Designed specifically for the linguistic diversity of India, it allows passengers to interact naturally using **Voice or Text in 6 Indian languages + Hinglish** (English, Hindi, Marathi, Bengali, Telugu, Tamil, and Romanized Hinglish).

Unlike generic AI demos that hallucinate or rely on cloud API wrappers, IRCTC-Query is built on:
1. **A Custom Domain Action SLM (~66.7M params / QLoRA)** trained on 119,973 verified Indian Railways dataset samples for intent classification, slot extraction, relative date resolution, and structured tool calling.
2. **Real-Time Live Railway API Integration (RailRadar & NTES)** for authentic 2026 train running status, station boards, timetable schedules, and PNR tracking.
3. **Official IRCTC Deep-Link Handoff** for direct, secure, and legally compliant ticket booking checkout.
4. **Hybrid Multilingual RAG (Qdrant Vector DB)** for official railway policies (Tatkal rules, cancellation charges, and refund timeframes).

---

## 🏗️ System Architecture

```
                       ┌────────────────────────────────────────────────────────┐
                       │                   END USER CHANNELS                    │
                       │     Next.js PWA / Responsive Web / Voice Interface     │
                       └──────────────────────────┬─────────────────────────────┘
                                                  │ (Voice or Text Query)
                                                  ▼
                       ┌────────────────────────────────────────────────────────┐
                       │             VOICE INGESTION (Web Audio / STT)          │
                       │      AI4Bharat Bhashini ASR / Whisper Multilingual     │
                       └──────────────────────────┬─────────────────────────────┘
                                                  │ Text in EN / HI / MR / BN / TE / TA / Hinglish
                                                  ▼
                       ┌────────────────────────────────────────────────────────┐
                       │          FASTAPI BACKEND ORCHESTRATION GATEWAY         │
                       │  • Rate Limiting  • Session Context  • Language Detect │
                       └──────────────┬───────────────────────────┬─────────────┘
                                      │                           │
                                      ▼                           ▼
                 ┌───────────────────────────────┐  ┌───────────────────────────┐
                 │       MULTILINGUAL SLM        │  │     HYBRID RAG SYSTEM     │
                 │   Custom Decoder Transformer  │  │ • Qdrant Vector Store     │
                 │ • Intent Recognition          │  │ • Dense BGE-M3 Embeddings │
                 │ • Slot Extraction             │  │ • Official IRCTC Policies │
                 │ • Strict Tool-Calling JSON    │  │   (Tatkal, Refunds, TDR)  │
                 └──────────────┬────────────────┘  └─────────────┬─────────────┘
                                │ Structured Tool Call            │ Verified Context
                                ▼                                 ▼
                 ┌──────────────────────────────────────────────────────────────┐
                 │                   TOOL EXECUTION ENGINE                      │
                 │   (Pydantic validated arguments + Redis Sub-15ms Cache)      │
                 └──────┬───────────────┬────────────────┬───────────────┬──────┘
                        │               │                │               │
                        ▼               ▼                ▼               ▼
                 ┌────────────┐  ┌─────────────┐  ┌─────────────┐ ┌─────────────┐
                 │ RailRadar  │  │ PostgreSQL  │  │    Redis    │ │ Official    │
                 │ Live API   │  │ Relational  │  │   Cache &   │ │ IRCTC Deep- │
                 │ (Status &  │  │ Core (Users,│  │   Sessions  │ │ Link Engine │
                 │  Boards)   │  │  Schedules) │  │  (TTL: 60s) │ │ (Checkout)  │
                 └────────────┘  └─────────────┘  └─────────────┘ └─────────────┘
```

---

## 👥 Team Roles & Responsibilities (4 Members)

To ensure zero overlap and crystal-clear accountability, the project is divided into 4 specialized ownership modules:

```
┌──────────────────────────────────────────────────────────────────────────────┐
│                               TEAM STRUCTURE                                 │
├──────────────────────┬──────────────────────┬────────────────────────────────┤
│ Role                 │ Owner                │ Core Deliverables              │
├──────────────────────┼──────────────────────┼────────────────────────────────┤
│ 1. SLM & AI Lead     │ Member 1             │ • Model Training (Colab T4)    │
│                      │                      │ • Tokenizer & Benchmark Eval   │
│                      │                      │ • Checkpoints & Latency Report │
├──────────────────────┼──────────────────────┼────────────────────────────────┤
│ 2. Backend & System  │ Team Lead (You)      │ • FastAPI Orchestration Engine │
│    Architect         │                      │ • RailRadar Live API Client    │
│                      │                      │ • IRCTC Deep-Link Engine       │
├──────────────────────┼──────────────────────┼────────────────────────────────┤
│ 3. Frontend & UI/UX  │ Member 3             │ • Next.js Responsive Web App   │
│    Engineer          │                      │ • Live Train Tracker Cards     │
│                      │                      │ • Multilingual Voice Recorder  │
├──────────────────────┼──────────────────────┼────────────────────────────────┤
│ 4. Database & RAG    │ Member 4             │ • PostgreSQL & Redis Setup     │
│    Data Engineer     │                      │ • Qdrant Vector Collection     │
│                      │                      │ • Policy Document Ingestion    │
└──────────────────────┴──────────────────────┴────────────────────────────────┘
```

### Detailed Responsibility Matrix

#### 🧠 Member 1: SLM & AI Engineer
* **Workspace:** `slm/`
* **Handbook:** [`slm/README.md`](file:///c:/Users/junai/Desktop/BE_PROJECT/slm/README.md) & [`slm/COLAB_GUIDE.md`](file:///c:/Users/junai/Desktop/BE_PROJECT/slm/COLAB_GUIDE.md)
* **Tasks:**
  1. Extract `slm/irctc_slm_training_data.zip` in Google Colab (with T4 GPU).
  2. Run `!python colab_runner.py --mode lora` (or `--mode scratch`).
  3. Validate model outputs and export `eval_report.md` for project review slides.
  4. Hand over final trained weights to Backend Lead.

#### ⚙️ Member 2 (Lead): Fullstack Backend & Integration Architect
* **Workspace:** `backend/`
* **Handbook:** [`backend/README.md`](file:///c:/Users/junai/Desktop/BE_PROJECT/backend/README.md)
* **Tasks:**
  1. Build FastAPI application structure and load trained SLM into memory.
  2. Implement RailRadar REST client with rate limiting and retry logic.
  3. Implement official IRCTC pre-filled checkout deep-link builder.
  4. Orchestrate conversation sessions and tool execution pipeline.

#### 🎨 Member 3: Frontend & UI/UX Developer
* **Workspace:** `frontend/`
* **Handbook:** [`frontend/README.md`](file:///c:/Users/junai/Desktop/BE_PROJECT/frontend/README.md)
* **Tasks:**
  1. Develop modern, responsive chat interface with native 6-language switcher.
  2. Implement real-time train running status cards and visual station progress bar.
  3. Build PNR status timeline and coach/berth indicator cards.
  4. Add Web Audio API microphone component for voice queries.

#### 🗄️ Member 4: Database & RAG Knowledge Engineer
* **Workspace:** `db/` & `backend/app/rag/`
* **Handbook:** [`db/README.md`](file:///c:/Users/junai/Desktop/BE_PROJECT/db/README.md)
* **Tasks:**
  1. Spin up PostgreSQL 16, Redis 7.2, and Qdrant using `docker compose up -d`.
  2. Execute DDL migrations (`db/schema.sql`) and load master seed data (`db/seed_data.sql`).
  3. Ingest official railway policy documents (`slm/datasets/rag_docs/`) into Qdrant collection with dense multilingual embeddings.
  4. Configure Redis caching for live running status (TTL 60s) and timetables (TTL 24h).

---

## 🗂️ Project Repository Structure

```
BE_PROJECT/
├── README.md                          ← THIS GLOBAL ARCHITECTURE GUIDE
├── .env.example                       ← Environment template (API keys, DB URLs)
│
├── slm/                               ← AI Small Language Model Module (Member 1)
│   ├── README.md                      ← Teammate training handbook
│   ├── ARCHITECTURE.md                ← 66.7M parameter transformer architecture
│   ├── COLAB_GUIDE.md                 ← 1-click Google Colab guide
│   ├── colab_runner.py                ← Automated training & evaluation runner
│   ├── package_colab_data.py          ← Zips datasets for Colab
│   ├── irctc_slm_training_data.zip    ← Ready-to-upload training package (10.18 MB)
│   ├── requirements.txt               ← AI Python dependencies
│   ├── data_pipeline/                 ← Cleaners, scrapers, and generators
│   ├── datasets/                      ← 119,973 validated training records
│   ├── tokenizer/                     ← 32K SentencePiece BPE tokenizer
│   ├── model/                         ← PyTorch IRCTCQuerySLM implementation
│   └── training/                      ← Pretrain, Domain Adapt, SFT, LoRA, Eval
│
├── backend/                           ← FastAPI Backend & Orchestration (Lead)
│   ├── README.md                      ← API specifications & service design
│   ├── app/
│   │   ├── main.py                    ← Application entry point & middleware
│   │   ├── api/                       ← Chat, search, train, PNR, RAG routes
│   │   ├── core/                      ← Config, security, rate limiting
│   │   ├── services/                  ← RailRadar client, SLM caller, deep-links
│   │   ├── rag/                       ← Qdrant vector retrieval engine
│   │   └── db/                        ← SQLAlchemy models & Redis connection
│   └── requirements.txt
│
├── frontend/                          ← Next.js / React User Interface (Member 3)
│   ├── README.md                      ← Design system, components, & state
│   ├── src/
│   │   ├── components/                ← Chat, TrainCards, PNRTimeline, VoiceMic
│   │   ├── hooks/                     ← useChat, useAudioRecorder, useLanguage
│   │   └── pages/                     ← Main dashboard & live map views
│   └── package.json
│
└── db/                                ← Database Infrastructure & Schemas (Member 4)
    ├── README.md                      ← Schema documentation & caching strategies
    ├── docker-compose.yml             ← 1-click PostgreSQL + Redis + Qdrant stack
    ├── schema.sql                     ← Complete PostgreSQL DDL schema
    └── seed_data.sql                  ← Multilingual stations & flagship trains
```

---

## 📡 Core API Specification

| Endpoint | Method | Input Parameters | Description |
|---|---|---|---|
| `/api/chat` | `POST` | `{ session_id, message, language }` | Main natural language query endpoint |
| `/api/train/{number}/live` | `GET` | `date` | Live running status and current delay |
| `/api/train/{number}/schedule`| `GET` | — | Complete station halt timetable |
| `/api/search/trains` | `GET` | `src, dst, date, class` | Real-time train search between stations |
| `/api/pnr/{pnr}` | `GET` | — | Current booking status & berth prediction |
| `/api/rag/policy` | `POST` | `{ query, topic }` | Official railway policy Q&A |
| `/api/booking/deeplink` | `POST` | `{ src, dst, train_no, class, date }` | Generates official IRCTC checkout link |

---

## 🚀 Quickstart Guide (Local Development)

### 1. Start Database Services
```bash
cd db
docker compose up -d
# Verifies PostgreSQL (5432), Redis (6379), and Qdrant (6333) are healthy
docker compose ps
```

### 2. Configure Environment
```bash
cp .env.example .env
# Ensure your RAIL_RADAR_API_KEY is active
```

### 3. Launch Backend
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### 4. Launch Frontend
```bash
cd frontend
npm install
npm run dev
# Open http://localhost:3000 in your browser
```

---

## 📅 Project Milestone Roadmap

### 🏁 Review 1: Architecture & Data Foundations (Completed ✅)
* Comprehensive problem formulation and architecture documentation.
* Generation and validation of **119,973 production training samples** across 7 language groups.
* Ingestion of **live 2026 fleet data** from RailRadar API.
* Packaging of **`irctc_slm_training_data.zip`** for Colab model training.
* DDL schema and Docker Compose stack for PostgreSQL, Redis, and Qdrant.

### 🎯 Review 2: Core Model & API Integration (Next Phase)
* Training of the SLM on Colab T4 and verification of >90% tool-call accuracy.
* Complete FastAPI backend routes with live RailRadar status fetching.
* Working multi-turn chat interface with language switching.
* Benchmark accuracy and latency reports generated for review presentation.

### 🏆 Final Review: Production Deployment & Viva Demo
* Full voice-to-text and text-to-speech roundtrip in regional Indian languages.
* Live train delay tracking cards with interactive station progress.
* Seamless pre-filled official IRCTC deep-link ticket reservation handoff.
* End-to-end evaluation report, slides, and final B.E. thesis submission.
