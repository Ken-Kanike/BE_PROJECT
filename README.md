# 🚆 IRCTC-Query — Multilingual Indian Railways AI Assistant
### Final Year B.E. Project | 100% Free Live Cloud Architecture ($0 Budget)

---

## 🌟 Executive Summary

**IRCTC-Query** is a production-grade, domain-specific AI conversational assistant for Indian Railways. Designed specifically for India's linguistic diversity, it allows passengers to interact naturally using **Voice or Text across 6 Indian languages + Hinglish** (English, Hindi, Marathi, Bengali, Telugu, Tamil, and Romanized Hinglish).

Unlike generic AI demos that hallucinate or rely on paid cloud API wrappers, IRCTC-Query is built on:
1. **Fine-Tuned Multilingual Action SLM (TinyLlama-1.1B-Chat + QLoRA)**: Fine-tuned on Google Colab T4 GPU over verified Indian Railways datasets (intent classification, entity slot extraction, relative date normalization, and strict JSON tool calling). While initial exploration considered a 66.7M from-scratch prototype, QLoRA fine-tuning on TinyLlama-1.1B delivered vastly superior Indic language reasoning, zero hallucinations, and **100% valid JSON tool calling** with an ultra-compact **50.5 MB LoRA adapter package**.
2. **Real-Time Live Railway API Integration (RailRadar & NTES)** for authentic 2026 train running status, station boards, timetable schedules, and PNR tracking.
3. **Live RAG System (Supabase PostgreSQL + `pgvector`)**: Dynamic semantic retrieval over official railway policies (Tatkal booking windows, cancellation refund slabs, TDR filing, and senior citizen quotas) at **$0 cloud cost**.
4. **Official IRCTC Deep-Link Handoff** for direct, secure, and legally compliant ticket booking checkout.
5. **Production Scale Architecture (Hybrid Local/Cloud)**: Developed to run seamlessly first on your local workstation connected to live cloud services (Supabase DB, pgvector RAG, Upstash Redis cache, RailRadar API), and cleanly packaged for 1-click cloud deployment (Next.js on Vercel, FastAPI backend on Render / Hugging Face Spaces).

---

## ☁️ 100% Free Live Cloud Architecture ($0 Budget)

```
                       ┌────────────────────────────────────────────────────────┐
                       │                   END USER CHANNELS                    │
                       │     Next.js 14 PWA (Vercel) / Kotlin Android App       │
                       └──────────────────────────┬─────────────────────────────┘
                                                  │ (Voice or Text Query)
                                                  ▼
                       ┌────────────────────────────────────────────────────────┐
                       │             VOICE INGESTION (Web Audio / STT)          │
                       │     Browser SpeechRecognition / Indic Whisper (Free)   │
                       └──────────────────────────┬─────────────────────────────┘
                                                  │ Text in EN / HI / MR / BN / TE / TA / Hinglish
                                                  ▼
                       ┌────────────────────────────────────────────────────────┐
                       │          FASTAPI BACKEND ORCHESTRATION GATEWAY         │
                       │       (Hosted Free on Render.com or HF Spaces)         │
                       └──────────────┬───────────────────────────┬─────────────┘
                                      │                           │
                                      ▼                           ▼
                 ┌───────────────────────────────┐  ┌───────────────────────────┐
                 │       MULTILINGUAL SLM        │  │     HYBRID RAG SYSTEM     │
                 │   Custom Action Transformer   │  │ • Supabase pgvector       │
                 │ • Intent Recognition          │  │ • Dense BGE-M3 Embeddings │
                 │ • Slot Extraction             │  │ • Official IRCTC Policies │
                 │ • Strict Tool-Calling JSON    │  │   (Tatkal, Refunds, TDR)  │
                 └──────────────┬────────────────┘  └─────────────┬─────────────┘
                                │ Structured Tool Call            │ Verified Context
                                ▼                                 ▼
                 ┌──────────────────────────────────────────────────────────────┐
                 │                   TOOL EXECUTION ENGINE                      │
                 │   (Pydantic validated arguments + Upstash Cloud Cache)       │
                 └──────┬───────────────┬────────────────┬───────────────┬──────┘
                        │               │                │               │
                        ▼               ▼                ▼               ▼
                 ┌────────────┐  ┌─────────────┐  ┌─────────────┐ ┌─────────────┐
                 │ RailRadar  │  │  Supabase   │  │   Upstash   │ │ Official    │
                 │ Live API   │  │  Cloud DB   │  │ Serverless  │ │ IRCTC Deep- │
                 │ (Status &  │  │  (Postgres  │  │    Redis    │ │ Link Engine │
                 │  Boards)   │  │  +pgvector) │  │ (Cache 60s) │ │ (Checkout)  │
                 └────────────┘  └─────────────┘  └─────────────┘ └─────────────┘
```

---

## 🆓 Free Cloud Services Used (Permanent Free Tiers — $0/Month)

| Layer | Provider | Free Tier Allowance | Setup Time | Cost |
|---|---|---|---|---|
| **Frontend Web/PWA** | **Vercel** | Unlimited deployments, fast global CDN, HTTPS | 1 minute | **$0.00** |
| **Backend API** | **Render.com** / **HF Spaces** | Free Web Service with public HTTPS URL | 2 minutes | **$0.00** |
| **Relational Database** | **Supabase** (PostgreSQL 16) | 500 MB storage, Mumbai region (`ap-south-1`) | 1 minute | **$0.00** |
| **Vector DB for RAG** | **Supabase `pgvector`** | Integrated directly inside PostgreSQL | Built-in | **$0.00** |
| **Cache & Sessions** | **Upstash** (Serverless Redis) | 10,000 commands/day, 256 MB memory | 1 minute | **$0.00** |
| **Live Railway API** | **RailRadar REST API** | Active API Key included in `.env` | Active | **Free** |
| **Model Training** | **Google Colab** | Free NVIDIA T4 GPU (16 GB VRAM) | Instant | **$0.00** |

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
│                      │                      │ • Checkpoints & Accuracy Report│
├──────────────────────┼──────────────────────┼────────────────────────────────┤
│ 2. Backend & System  │ Team Lead (You)      │ • FastAPI Orchestration Engine │
│    Architect         │                      │ • RailRadar Live API Client    │
│                      │                      │ • IRCTC Deep-Link Engine       │
├──────────────────────┼──────────────────────┼────────────────────────────────┤
│ 3. Frontend & UI/UX  │ Member 3             │ • Next.js 14 PWA (Vercel)      │
│    Engineer          │                      │ • Optional Kotlin Android App  │
│                      │                      │ • Live Tracker & Voice Input   │
├──────────────────────┼──────────────────────┼────────────────────────────────┤
│ 4. Database & RAG    │ Member 4             │ • Supabase Cloud PostgreSQL    │
│    Data Engineer     │                      │ • Supabase pgvector RAG setup  │
│                      │                      │ • Upstash Serverless Redis     │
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
  1. Deploy FastAPI backend to Render.com (or Hugging Face Spaces).
  2. Connect to Supabase PostgreSQL and Upstash Redis via `.env`.
  3. Implement RailRadar REST client with rate limiting and retry logic.
  4. Implement official IRCTC pre-filled checkout deep-link builder.
  5. Orchestrate conversation sessions and tool execution pipeline.

#### 🎨 Member 3: Frontend & UI/UX Developer
* **Workspace:** `frontend/`
* **Handbook:** [`frontend/README.md`](file:///c:/Users/junai/Desktop/BE_PROJECT/frontend/README.md)
* **Tasks:**
  1. Develop modern, responsive Next.js 14 PWA with native 6-language switcher.
  2. Deploy to Vercel in 1 click (connected to live backend API URL).
  3. Implement real-time train running status cards and visual station progress bar.
  4. Add Web Audio API microphone component for voice queries.
  5. *(Optional)* Build native Kotlin Android App (Jetpack Compose) if required by examiners.

#### 🗄️ Member 4: Database & RAG Knowledge Engineer
* **Workspace:** `db/`
* **Handbook:** [`db/README.md`](file:///c:/Users/junai/Desktop/BE_PROJECT/db/README.md)
* **Tasks:**
  1. Create free cloud accounts on **Supabase** (Postgres) and **Upstash** (Redis).
  2. Run the DDL schema in Supabase SQL Editor (creates tables, indexes, and `pgvector`).
  3. Embed official railway policy documents (`slm/datasets/rag_docs/`) and insert into `railway_policy_vectors` table.
  4. Provide connection strings to Backend Lead.

---

## 🗂️ Project Repository Structure

```
BE_PROJECT/
├── README.md                          ← GLOBAL ARCHITECTURE & PRODUCTION GUIDE
├── PLAN_FOR_NEXT.md                   ← MASTER ROADMAP: Moving from prototype to live production
├── .env.example                       ← Environment template (API keys, DB URLs)
│
├── slm/                               ← AI Small Language Model Module (Member 1)
│   ├── README.md                      ← Model development & evaluation handbook
│   ├── BUILD_PLAN.md                  ← Production serving & inference optimization plan
│   ├── ARCHITECTURE.md                ← Deep technical neural architecture & LoRA blueprint
│   ├── SETUP.MD                       ← Local model download & execution instructions
│   ├── COLAB_TRAINED_MODEL/           ← PRODUCTION DELIVERABLE FOLDER
│   │   ├── irctc_slm_lora_package/    ← Fine-tuned LoRA adapter (50.5 MB, tracked in Git)
│   │   │   ├── lora_model/            ← Trained adapter weights & tokenizer
│   │   │   ├── evaluation_results/    ← 7-Language benchmark report (100% valid JSON)
│   │   │   └── evaluate_lora.py       ← Benchmark validation runner
│   │   ├── terminal-chat/             ← Interactive test server & SSE Web UI
│   │   │   ├── app.py                 ← FastAPI prototype server
│   │   │   ├── railway_engine.py      ← Execution & NLG simulation engine
│   │   │   └── static/                ← Dual-pane streaming interface
│   │   └── test_slm_terminal.py       ← Multilingual CLI testing harness
│   └── datasets/                      ← 119,973 validated training records
│
├── backend/                           ← FastAPI Backend & Orchestration (Lead)
│   ├── README.md                      ← Live cloud architecture & API specifications
│   ├── BUILD_PLAN.md                  ← Step-by-step production backend build plan
│   └── requirements.txt               ← Backend dependencies
│
├── frontend/                          ← Next.js 14 PWA & Mobile Web (Member 3)
│   ├── README.md                      ← Vercel deployment & PWA specification
│   ├── BUILD_PLAN.md                  ← Step-by-step production frontend build plan
│   └── package.json                   ← Frontend dependencies
│
└── db/                                ← Cloud Database & Live RAG (Member 4)
    ├── README.md                      ← Supabase (pgvector) + Upstash Redis architecture
    ├── BUILD_PLAN.md                  ← Step-by-step live DB & vector RAG build plan
    ├── schema.sql                     ← Complete PostgreSQL + pgvector DDL schema
    └── seed_data.sql                  ← Multilingual stations & flagship trains
```

---

## 📡 Core API Specification

| Endpoint | Method | Input Parameters | Description |
|---|---|---|---|
| `/api/chat` | `POST` | `{ session_id, query, language }` | Main natural language query endpoint (SSE streaming) |
| `/api/train/{number}/live` | `GET` | `date` | Live running status and current delay via RailRadar |
| `/api/train/{number}/schedule`| `GET` | — | Complete station halt timetable |
| `/api/search/trains` | `GET` | `source, destination, date, class` | Real-time train search between stations |
| `/api/pnr/{pnr}` | `GET` | — | Current booking status & berth prediction |
| `/api/policy/query` | `POST` | `{ query }` | Official railway policy Q&A via Supabase `pgvector` RAG |
| `/api/booking/deeplink` | `POST` | `{ src, dst, train_no, class, date }` | Generates official IRCTC checkout link |

---

## 📅 Project Milestone Roadmap

### 🏁 Review 1: Architecture & Data Foundations (Completed ✅)
* Real-world problem formulation and zero-cost cloud architecture defined.
* Generation and validation of **119,973 production training samples** across 7 language groups.
* Ingestion of **live 2026 fleet data** from RailRadar API.
* Packaging of **`irctc_slm_training_data.zip`** for Colab model training.
* DDL schema and `pgvector` RAG setup for Supabase cloud PostgreSQL.

### 🎯 Review 2: Fine-Tuned SLM & Evaluation Deliverable (Completed ✅)
* **Trained TinyLlama-1.1B-Chat + QLoRA** on Google Colab T4 GPU (loss: 0.0448).
* **100% valid JSON tool calling** and **100% tool selection accuracy** across English, Hindi, Hinglish, Marathi, Bengali, Tamil, Telugu.
* Package delivered in `slm/COLAB_TRAINED_MODEL/irctc_slm_lora_package` (~50.5 MB).
* Working prototype terminal CLI and dual-pane SSE web test interface created in `terminal-chat/`.
* Comprehensive architecture blueprint and evaluation benchmarks documented.

### 🏆 Review 3 / Production Phase: Live Full-Scale System (Current Focus 🚀)
* **Live Cloud DB & Vector RAG:** Populate Supabase `pgvector` with official IRCTC policies for real semantic search (not mock text).
* **Live Orchestration Backend:** Connect FastAPI to actual RailRadar REST APIs and integrate the fine-tuned SLM engine with Upstash Redis memory.
* **Production Frontend:** Build the Next.js 14 PWA with streaming chat, live train cards, audio voice input, and IRCTC checkout handoff.
* **Execution & Deployment Strategy:** Validate complete end-to-end flow locally on developer machine connecting to live cloud services, ready for 1-click cloud hosting (Vercel + Render / HF Spaces).
