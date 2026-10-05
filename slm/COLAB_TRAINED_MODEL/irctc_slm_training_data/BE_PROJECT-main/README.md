# 🚆 IRCTC-Query — Multilingual Indian Railways AI Assistant
### Final Year B.E. Project | 100% Free Live Cloud Architecture ($0 Budget)

---

## 🌟 Executive Summary

**IRCTC-Query** is a production-grade, domain-specific AI conversational assistant for Indian Railways. Designed specifically for India's linguistic diversity, it allows passengers to interact naturally using **Voice or Text across 6 Indian languages + Hinglish** (English, Hindi, Marathi, Bengali, Telugu, Tamil, and Romanized Hinglish).

Unlike generic AI demos that hallucinate or rely on paid cloud API wrappers, IRCTC-Query is built on:
1. **A Custom Domain Action SLM (~66.7M params / QLoRA)** trained on 119,973 verified Indian Railways dataset samples for intent classification, slot extraction, relative date resolution, and structured tool calling.
2. **Real-Time Live Railway API Integration (RailRadar & NTES)** for authentic 2026 train running status, station boards, timetable schedules, and PNR tracking.
3. **Official IRCTC Deep-Link Handoff** for direct, secure, and legally compliant ticket booking checkout.
4. **Unified Cloud Database & RAG (Supabase PostgreSQL + `pgvector`)** storing sessions, history, and official railway policies (Tatkal rules, cancellation charges, and refund timeframes) at **$0 cost**.
5. **Zero Local Hosting Constraints:** The entire system runs live on permanent free-tier cloud platforms (Vercel, Render, Supabase, Upstash) with zero Docker setup required.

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
├── README.md                          ← THIS GLOBAL ARCHITECTURE GUIDE
├── .env.example                       ← Environment template (API keys, DB URLs)
│
├── slm/                               ← AI Small Language Model Module (Member 1)
│   ├── README.md                      ← Teammate training handbook
│   ├── ARCHITECTURE.md                ← 66.7M parameter transformer architecture
│   ├── COLAB_GUIDE.md                 ← 1-click Google Colab guide
│   ├── colab_runner.py                ← Automated training & evaluation runner
│   ├── package_colab_data.py          ← Zips datasets for Colab
│   ├── irctc_slm_training_data.zip    ← Ready-to-upload training package (10.17 MB)
│   ├── requirements.txt               ← AI Python dependencies
│   ├── data_pipeline/                 ← Cleaners, scrapers, and generators
│   ├── datasets/                      ← 119,973 validated training records
│   ├── tokenizer/                     ← 32K SentencePiece BPE tokenizer
│   ├── model/                         ← PyTorch IRCTCQuerySLM implementation
│   └── training/                      ← Pretrain, Domain Adapt, SFT, LoRA, Eval
│
├── backend/                           ← FastAPI Backend & Orchestration (Lead)
│   ├── README.md                      ← Free cloud hosting guide & API specs
│   ├── app/
│   │   ├── main.py                    ← Application entry point & CORS
│   │   ├── api/                       ← Chat, search, train, PNR, policy routes
│   │   ├── services/                  ← RailRadar client, SLM caller, deep-links
│   │   └── db/                        ← Supabase async connection & models
│   └── requirements.txt
│
├── frontend/                          ← Next.js 14 PWA & Mobile Web (Member 3)
│   ├── README.md                      ← Vercel deployment & Kotlin Android spec
│   ├── src/
│   │   ├── components/                ← Chat, TrainCards, PNRTimeline, VoiceMic
│   │   ├── hooks/                     ← useChat, useVoiceRecorder, useLanguage
│   │   └── app/                       ← Pages & responsive layout
│   └── package.json
│
└── db/                                ← Cloud Database & RAG Schemas (Member 4)
    ├── README.md                      ← Supabase + Upstash free cloud setup guide
    ├── schema.sql                     ← Complete PostgreSQL + pgvector DDL schema
    └── seed_data.sql                  ← Multilingual stations & flagship trains
```

---

## 📡 Core API Specification

| Endpoint | Method | Input Parameters | Description |
|---|---|---|---|
| `/api/chat` | `POST` | `{ session_id, query, language }` | Main natural language query endpoint |
| `/api/train/{number}/live` | `GET` | `date` | Live running status and current delay |
| `/api/train/{number}/schedule`| `GET` | — | Complete station halt timetable |
| `/api/search/trains` | `GET` | `source, destination, date, class` | Real-time train search between stations |
| `/api/pnr/{pnr}` | `GET` | — | Current booking status & berth prediction |
| `/api/policy/query` | `POST` | `{ query }` | Official railway policy Q&A via `pgvector` |
| `/api/booking/deeplink` | `POST` | `{ src, dst, train_no, class, date }` | Generates official IRCTC checkout link |

---

## 📅 Project Milestone Roadmap

### 🏁 Review 1: Architecture & Data Foundations (Completed ✅)
* Real-world problem formulation and zero-cost cloud architecture defined.
* Generation and validation of **119,973 production training samples** across 7 language groups.
* Ingestion of **live 2026 fleet data** from RailRadar API.
* Packaging of **`irctc_slm_training_data.zip`** for Colab model training.
* DDL schema and `pgvector` RAG setup for Supabase cloud PostgreSQL.

### 🎯 Review 2: Core Model & Cloud API Integration (Next Phase)
* Training of the SLM on Colab T4 and verification of >90% tool-call accuracy.
* Deploy FastAPI backend to Render.com with live RailRadar status fetching.
* Deploy Next.js PWA to Vercel with language switching.
* Benchmark accuracy and latency reports generated for review presentation.

### 🏆 Final Review: Production Deployment & Viva Demo
* Full voice-to-text and text-to-speech roundtrip in regional Indian languages.
* Live train delay tracking cards with interactive station progress.
* Seamless pre-filled official IRCTC deep-link ticket reservation handoff.
* End-to-end evaluation report, slides, and final B.E. thesis submission.
