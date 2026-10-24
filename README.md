# 🚆 IRCTC-Query — Multilingual Indian Railways AI Assistant
### Final Year B.E. Project | Autonomous Multi-Agent Swarm Over Fine-Tuned SLM ($0 Cost Architecture)

[![FastAPI](https://img.shields.io/badge/Backend-FastAPI%200.110-009688.svg?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Next.js](https://img.shields.io/badge/Frontend-Next.js%20PWA-000000.svg?logo=nextdotjs&logoColor=white)](https://nextjs.org)
[![PyTorch](https://img.shields.io/badge/Model-TinyLlama--1.1B%20LoRA-EE4C2C.svg?logo=pytorch&logoColor=white)](https://pytorch.org)
[![Docker](https://img.shields.io/badge/Container-Docker%20Compose-2496ED.svg?logo=docker&logoColor=white)](https://docker.com)
[![Tests](https://img.shields.io/badge/Tests-12%2F12%20Passing%20(100%25)-10B981.svg)](./test_backend_full.py)

---

## 📚 Complete Project Documentation & Module Links

All components of the project are modularized with dedicated handbooks and architectural blueprints:

| Component | Architecture & Guides | Engineering Build Plan | Core Responsibility |
|---|---|---|---|
| **Autonomous Backend & Swarm** | [📖 `backend/README.md`](./backend/README.md) | [📋 `backend/BUILD_PLAN.md`](./backend/BUILD_PLAN.md) | 8-Agent Swarm, RailRadar API client, SSE streaming, multi-tier cache |
| **Next.js 16 PWA Frontend** | [📖 `frontend/README.md`](./frontend/README.md) | [📋 `frontend/BUILD_PLAN.md`](./frontend/BUILD_PLAN.md) | Dual-pane interface, Web Speech voice input, PWA manifest, action cards |
| **Database & Vector RAG** | [📖 `db/README.md`](./db/README.md) | [📋 `db/BUILD_PLAN.md`](./db/BUILD_PLAN.md) | Supabase/SQLite unified manager, 95 policy embeddings (`all-MiniLM-L6-v2`) |
| **Fine-Tuned SLM Engine** | [📖 `slm/README.md`](./slm/README.md) | [📋 `slm/BUILD_PLAN.md`](./slm/BUILD_PLAN.md) | TinyLlama-1.1B + QLoRA adapter (50.5 MB), 100% JSON tool calling |
| **Neural Architecture Deep Dive** | [🧠 `slm/ARCHITECTURE.md`](./slm/ARCHITECTURE.md) | [🛠️ `slm/SETUP.MD`](./slm/SETUP.MD) | GQA, SwiGLU, NF4 quantization, and LoRA rank math |
| **Deep Architecture Blueprint** | [🏛️ `DEEP_ARCHITECTURE_PLAN.md`](./DEEP_ARCHITECTURE_PLAN.md) | [🎯 `MASTER_EXECUTION_PLAN.md`](./MASTER_EXECUTION_PLAN.md) | Complete multi-page redesign, Razorpay, Copilot remote control & ERS |
| **Examiner Q&A & Viva Defense** | [🎓 `QNA_FineTunedModel.md`](./QNA_FineTunedModel.md) | [📑 `PPT_SLIDES.md`](./PPT_SLIDES.md) | Complete oral defense, metric tables, error analyses, and slides |

---

## 🌟 Executive Summary

**IRCTC-Query** is a production-grade, domain-specific AI conversational assistant for Indian Railways. Designed specifically for India's linguistic diversity, it allows passengers to interact naturally using **Voice or Text across 7 Indian languages** (English, Hindi, Hinglish, Marathi, Bengali, Telugu, and Tamil).

Unlike generic AI demos that hallucinate or rely on costly third-party LLM API wrappers, IRCTC-Query is built on:
1. **Fine-Tuned Multilingual Action SLM (TinyLlama-1.1B-Chat + QLoRA)**: Converged to a **0.0448 loss** on Google Colab T4 GPU, delivering **100% valid JSON tool calling** and **100% tool selection accuracy** with an ultra-compact **50.5 MB LoRA adapter package**.
2. **Hierarchical Multi-Agent Swarm (8 Micro-Agents)**: Coordinated by an asynchronous State Graph supervisor, enforcing security guardrails, intent slot-filling, and real-time Server-Sent Events (SSE) telemetry streaming.
3. **Real-Time Live Railway API Integration (RailRadar 2026)**: Authentic live GPS train running status, station delay metrics, timetables, and PNR tracking.
4. **Official IRCTC Policy RAG Knowledge Base**: 95 pre-computed 384-dimensional dense semantic chunks embedded with `all-MiniLM-L6-v2` covering Tatkal booking windows, cancellation refund slabs, TDR filing, and senior concessions.
5. **Next.js PWA Dual-Pane Experience**: Responsive Web & Installable Mobile App (Android/iOS) featuring interactive action cards (`LiveStatusCard`, `TrainSearchCard`, `PNRStatusCard`, `PolicyCard`, `IRCTCBookingCard`) and regional voice recording.
6. **100% Free Live Cloud Deployment ($0 Budget)**: Runs locally with live cloud connections or packages cleanly via Docker Compose.

---

## 🏛️ Autonomous Multi-Agent Swarm Architecture

```
                        [ User Query (Voice / Text across 7 Languages) ]
                                                │
                                                ▼
┌─────────────────────────────────────────────────────────────────────────────────────────────┐
│                       1. SUPERVISOR / ORCHESTRATOR AGENT                                    │
│   • Manages session state machine, memory scratchpad, and SSE real-time telemetry stream    │
└───────────────────────────────────────┬─────────────────────────────────────────────────────┘
                                        │
                                        ▼
┌─────────────────────────────────────────────────────────────────────────────────────────────┐
│                       2. SAFETY & GUARDRAIL AGENT                                           │
│   • Deflects prompt injections, jailbreaks, and out-of-domain queries (flights, code, etc.) │
└───────────────────────────────────────┬─────────────────────────────────────────────────────┘
                                        │ (Safe Railway Query)
                                        ▼
┌─────────────────────────────────────────────────────────────────────────────────────────────┐
│                    3. MULTILINGUAL SLM DISPATCHER AGENT                                     │
│   • Powered by fine-tuned TinyLlama-1.1B + QLoRA adapter (50.5 MB deliverable)              │
│   • Translates queries across EN, HI, Hinglish, MR, BN, TA, TE into strict JSON tool schemas │
└───────────────────────────────────────┬─────────────────────────────────────────────────────┘
                                        │
                         ┌──────────────┴──────────────┬────────────────────────┐
                         ▼                             ▼                        ▼
┌──────────────────────────────────┐ ┌───────────────────────────┐ ┌───────────────────────────┐
│     4. RAILRADAR LIVE AGENT      │ │   5. PNR PREDICTIVE AGENT │ │   6. POLICY RAG AGENT     │
│ • Live GPS running tracking      │ │ • Live PNR tracker        │ │ • Dense vector search     │
│ • Delay minutes & next ETA       │ │ • Confirmation probability│ │   (all-MiniLM-L6-v2)      │
│ • Route timetable search         │ │ • Coach/berth allocation  │ │ • 11 official IRCTC docs  │
└────────────────┬─────────────────┘ └─────────────┬─────────────┘ └─────────────┬─────────────┘
                 │                                 │                             │
                 └────────────────────────┬────────┴─────────────────────────────┘
                                          ▼
┌─────────────────────────────────────────────────────────────────────────────────────────────┐
│                         7. IRCTC BOOKING & DEEPLINK AGENT                                     │
│   • Builds verified, pre-filled official IRCTC booking checkout URLs                        │
└─────────────────────────────────────────┬───────────────────────────────────────────────────┘
                                          │
                                          ▼
┌─────────────────────────────────────────────────────────────────────────────────────────────┐
│                     8. MULTILINGUAL RESPONSE SYNTHESIZER AGENT                                │
│   • Formulates conversational answers in user's native Indic dialect                        │
│   • Constructs rich interactive UI cards and logs execution trace to database audit log    │
└─────────────────────────────────────────────────────────────────────────────────────────────┘
```

---

## ⚡ Execution Commands Reference (Run Locally)

Execute these commands in two separate terminal windows:

### Terminal 1: Launch FastAPI Backend Server
```bash
# From the project root (BE_PROJECT):
python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000 --reload
```
- **Backend API URL:** `http://localhost:8000`
- **Interactive Swagger Documentation:** [`http://localhost:8000/docs`](http://localhost:8000/docs)
- **Health Liveness Probe:** [`http://localhost:8000/api/health`](http://localhost:8000/api/health)

### Terminal 2: Launch Next.js PWA Frontend
```bash
# Navigate to the frontend directory:
cd frontend

# Run the optimized production server (Fastest & pre-compiled):
npm run start

# Alternatively, run development mode:
# npm run dev
```
- **Frontend Web & PWA URL:** [`http://localhost:3000`](http://localhost:3000)
- **Mobile Installation:** Click **"Install App"** in your browser URL bar on Desktop, or select **"Add to Home Screen"** on Chrome for Android / Safari for iOS.

---

## 🧪 Verification & Maintenance Commands

### Run Full End-to-End Automated Test Suite (15/15 Passing - 100%)
```bash
python backend/test_backend_full_v2.py
```
Validates all 15 comprehensive test assertions:
- Database session creation, bookings table persistence & retrieval
- Guardrail safety evaluation and prompt injection prevention
- Live GPS tracking via authentic RailRadar API
- Multilingual station entity extraction across 7 Indic scripts (Tamil, Telugu, Gujarati, Bengali, Marathi, Hindi, English)
- PNR prediction and ML chart status score
- Policy vector similarity search (Tatkal, refund slabs)
- Multi-Agent stream execution across Hindi, Tamil, and English
- Audit trace logging in `agent_traces` table
- RailRadar live seat availability, dynamic fare breakdown, coach composition, and station departure boards
- Concession document upload endpoint (`/api/upload/document`)
- Razorpay order creation (`/api/payment/create-order`) and cryptographic HMAC-SHA256 signature verification (`/api/payment/verify`)
- High-fidelity IRCTC Electronic Reservation Slip (ERS) HTML/SVG ticket generation with QR code and local file persistence

### Re-Ingest Policy Knowledge Base (RAG)
```bash
python db/ingest_policies.py
```
Re-chunks all 11 official circulars in `slm/datasets/rag_docs/`, regenerates dense 384-dimensional embeddings, and writes to `db/policy_vectors.json`.

---

## 🐳 Docker Container Deployment

To launch the containerized backend and Redis cache using Docker Compose:

```bash
# Build and run containers in detached mode:
docker compose up --build -d

# View container logs:
docker compose logs -f backend

# Stop all containers:
docker compose down
```
