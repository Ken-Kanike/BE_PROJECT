# 🚆 IRCTC-Query — Multilingual Indian Railways AI Assistant
### Final Year B.E. Project | Autonomous Multi-Agent Swarm Over Fine-Tuned SLM ($0 Cost Architecture)

[![FastAPI](https://img.shields.io/badge/Backend-FastAPI%200.110-009688.svg?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Next.js](https://img.shields.io/badge/Frontend-Next.js%20PWA-000000.svg?logo=nextdotjs&logoColor=white)](https://nextjs.org)
[![PyTorch](https://img.shields.io/badge/Model-TinyLlama--1.1B%20LoRA-EE4C2C.svg?logo=pytorch&logoColor=white)](https://pytorch.org)
[![Docker](https://img.shields.io/badge/Container-Docker%20Compose-2496ED.svg?logo=docker&logoColor=white)](https://docker.com)
[![Tests](https://img.shields.io/badge/Tests-15%2F15%20Passing%20(100%25)-10B981.svg)](./backend/test_backend_full_v2.py)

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

**IRCTC-Query** is a production-grade, domain-specific autonomous AI portal and multi-agent assistant for Indian Railways. Designed specifically for India's linguistic diversity and digital divide, it combines an **authentic official IRCTC government portal** with an **autonomous Master Flow Copilot (सारथी)** that can operate the interface on behalf of semi-literate or visually impaired passengers using **Voice or Text across 7 Indian languages** (English, Hindi, Hinglish, Marathi, Bengali, Telugu, and Tamil).

Unlike generic AI demos that hallucinate or redirect users away to external portals, IRCTC-Query features:
1. **Authentic Official IRCTC Multi-Page Portal**: Navy Blue (`#213d77`) & Saffron (`#fb792b`) design, Live IST Clock, accessibility font resizers, Vande Bharat hero banner, and 3-tab Reservation Card (`टिकट आरक्षण`, `पीएनआर स्थिति`, `चार्ट / वेकेंसी`).
2. **Autonomous Master Flow Copilot (सारथी)**: Listens in native Indic dialects and actively remote-controls the UI—filling forms, popping up document upload modals, navigating pages, and triggering checkout.
   - **Full Multilingual Voice Speech Synthesis**: Speaks responses automatically across all 7 supported Indian languages (English, Hindi, Bengali, Marathi, Gujarati, Telugu, and Tamil).
   - **Brahmic Transcription Provider**: Integrates a client-side Unicode transliterator (`toDevanagariPhonetic`) mapping Gujarati, Telugu, and Tamil scripts into Devanagari phonetics so local/Windows speech engines articulate 100% of non-English words without dropping syllables or skipping text.
   - **Single-Tap Master Voice Toggle**: Global voice toggle in the Copilot header (enabled by default) for effortless hands-free interaction without message bubble clutter.
3. **In-App Razorpay Test Payment & 10-Digit PNR Issuance**: Built-in test checkout with HMAC-SHA256 cryptographic verification, realistic coach/berth allocation, and SQLite/Supabase persistence.
4. **Official Electronic Reservation Slip (ERS) & Free Email Engine**: Generates authentic printable HTML/SVG tickets with scannable QR codes and barcodes, dispatches email copies automatically, and stores them in `/tickets/`.
5. **In-App Concession Document Drop Tool**: In-app modal for uploading Senior Citizen / Divyangjan concession ID proofs with instant backend attachment.
6. **Fine-Tuned Multilingual Action SLM (TinyLlama-1.1B-Chat + QLoRA)**: Converged to a **0.0448 loss** on Google Colab T4 GPU, delivering **100% valid JSON tool calling** and station extraction across Dravidian and Indo-Aryan scripts.
7. **Hierarchical Multi-Agent Swarm (8 Micro-Agents)**: Coordinated by an asynchronous State Graph supervisor, enforcing security guardrails, intent slot-filling, and real-time Server-Sent Events (SSE) telemetry streaming.
8. **Real-Time Live Railway API Integration (RailRadar 2026)**: Authentic live GPS train running status, seat availability matrix, dynamic fare breakdown, coach composition, and station departure boards.
9. **Streaming TTS Proxy Route (`/api/tts`)**: Server-side audio streaming proxy for chunked regional TTS audio delivery without browser referrer restrictions.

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

### 🌐 Multi-Page Portal Directory
| Route | Page Name | Core Responsibility |
|---|---|---|
| `/` | **Home & 3-Tab Reservation** | Official IRCTC header, Vande Bharat banner, Ticket Booking / PNR / Charts card |
| `/trains` | **Train Search & Seat Matrix** | Live seat availability, dynamic fare breakdown, and 1-click in-app booking |
| `/pnr` | **Live PNR Status Tracker** | 10-digit PNR lookup with ML confirmation probability score and chart status |
| `/live` | **Live Train Running Status** | Real-time GPS station halt timeline, delay minutes, and next scheduled station |
| `/stations` | **Station Live Departure Board** | Digital railway platform board with upcoming arrivals & departures |
| `/bookings` | **My Bookings (`मेरी बुकिंग`)** | History of confirmed e-tickets, PNRs, passenger records, and ERS links |
| `/bookings/[pnr]` | **Printable ERS Ticket** | Official Electronic Reservation Slip with scannable QR code, CRIS barcode & print |
| `/settings` | **Language & System Health** | Indic voice/dialect switcher and live system liveness diagnostics |
| `/api/tts` | **Streaming Indic TTS** | Server-side proxy for chunked regional audio delivery with automatic header sanitization |

---

## 💳 In-App Autonomous Booking & Payment Workflow

1. **Station & Train Search**: Passenger or AI Copilot searches routes (`MMCT` ➔ `MAS`).
2. **Seat Matrix & Quota**: Live availability is fetched via RailRadar (`GN`, `TQ`, `PT`, `SS`).
3. **Concession Document Drop**: If senior citizen or Divyangjan, passenger uploads ID proof via the in-app modal.
4. **Razorpay In-App Checkout**: Secure checkout modal powered by test keys (`rzp_test_...`), verifying payments locally without external redirects.
5. **HMAC-SHA256 Signature Verification**: Backend verifies payment cryptographic signature, issues a real 10-digit PNR, and allocates coach/berth.
6. **Electronic Reservation Slip (ERS)**: Generates printable HTML/SVG ticket with QR code and dispatches an automated email to the passenger.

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
