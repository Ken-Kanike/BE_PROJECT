# 🚆 IRCTC-Query — Multilingual Indian Railways AI Assistant
### Final Year B.E. Project | Autonomous Multi-Agent Swarm Over Fine-Tuned SLM ($0 Cost Architecture)

[![FastAPI](https://img.shields.io/badge/Backend-FastAPI%200.110-009688.svg?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Next.js](https://img.shields.io/badge/Frontend-Next.js%20PWA-000000.svg?logo=nextdotjs&logoColor=white)](https://nextjs.org)
[![PyTorch](https://img.shields.io/badge/Model-TinyLlama--1.1B%20LoRA-EE4C2C.svg?logo=pytorch&logoColor=white)](https://pytorch.org)
[![Docker](https://img.shields.io/badge/Container-Docker%20Compose-2496ED.svg?logo=docker&logoColor=white)](https://docker.com)
[![Tests](https://img.shields.io/badge/Tests-12%2F12%20Passing%20(100%25)-10B981.svg)](./test_backend_full.py)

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

## 🗂️ Project Repository Map

```
BE_PROJECT/
├── README.md                          ← GLOBAL ARCHITECTURE & SYSTEM GUIDE
├── docker-compose.yml                 ← Multi-container orchestration (Backend + Redis)
├── .dockerignore                      ← Docker build ignore rules
├── test_backend_full.py               ← Comprehensive 12-test automated verification suite
│
├── slm/                               ← AI Small Language Model Module (Member 1)
│   ├── ARCHITECTURE.md                ← Deep neural architecture & LoRA math
│   ├── BUILD_PLAN.md                  ← Inference serving & optimization plan
│   ├── COLAB_TRAINED_MODEL/           ← PRODUCTION DELIVERABLE FOLDER
│   │   ├── irctc_slm_lora_package/    ← Fine-tuned LoRA adapter (50.5 MB, tracked in Git)
│   │   └── TinyLlama-1.1B-Chat-v1.0/  ← Local base foundation model
│   └── datasets/                      ← Training records & official circulars
│
├── backend/                           ← FastAPI Backend & Multi-Agent Swarm (Lead)
│   ├── Dockerfile                     ← Production backend container
│   ├── requirements.txt               ← Backend dependencies
│   ├── README.md                      ← Backend engineering handbook
│   └── app/                           ← Agents, services, schemas, and API routes
│
├── db/                                ← Database & Vector RAG Layer (Member 4)
│   ├── __init__.py                    ← Python package export
│   ├── database.py                    ← Unified Database Manager (Supabase + SQLite)
│   ├── ingest_policies.py             ← 11-document semantic chunking pipeline
│   ├── policy_vectors.json            ← 95 pre-computed 384-dim policy embeddings
│   ├── schema.sql                     ← PostgreSQL 16 + pgvector DDL schema
│   └── README.md                      ← DB and RAG handbook
│
└── frontend/                          ← Next.js PWA & Mobile Web (Member 3)
    ├── package.json                   ← Next.js dependencies
    ├── next.config.ts                 ← API proxy rewrites to FastAPI
    ├── public/
    │   ├── manifest.json              ← PWA Web App Manifest
    │   └── sw.js                      ← PWA Service Worker for offline caching
    └── src/
        ├── app/                       ← App router, layout, and global styling
        ├── hooks/                     ← useChatStream.ts (SSE consumer)
        └── components/                ← Action cards & Swarm Telemetry Inspector
```

---

## ⚡ Quick Start: Running the Entire System Locally

### Step 1: Start the Multi-Agent Backend Server
```bash
# In the project root directory:
python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000 --reload
```
- Interactive Swagger Documentation: 👉 **`http://localhost:8000/docs`**
- Health probe: 👉 **`http://localhost:8000/api/health`**

### Step 2: Start the Next.js PWA Frontend
```bash
cd frontend
npm run dev
```
- Open in Browser: 👉 **`http://localhost:3000`**
- Install as App: Click **"Install App"** in your browser address bar on Desktop, or **"Add to Home Screen"** on Chrome for Android / Safari for iOS!

### Step 3: Run Full Automated Verification Suite
```bash
python test_backend_full.py
```
Validates all 12 test assertions (sessions, guardrails, GPS tracking, PNR prediction, RAG vectors, deep-links, multilingual synthesis, and audit traces).

---

## 🐳 Docker Deployment

To launch the complete containerized stack in one command:
```bash
docker compose up --build
```
This boots the FastAPI backend service and Redis cache connected via internal bridge network.
