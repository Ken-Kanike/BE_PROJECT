# 🖥️ IRCTC-Query Backend — Multi-Agent Orchestrator
## Production FastAPI Engine + 8-Agent Swarm + Live RailRadar API + RAG + Upstash Redis

> **STATUS:** **100% Implemented & Verified (12/12 Automated Tests Passing)**  
> **ARCHITECTURE:** Hierarchical Multi-Agent Swarm over Fine-Tuned TinyLlama-1.1B QLoRA.  
> **CLOUD COST:** $0.00 (Permanent Free Tiers across Supabase, Upstash, and RailRadar).

---

## 📌 1. Hierarchical Multi-Agent Swarm Architecture

The backend does not treat the Small Language Model as a passive text generator. It operates as an **Autonomous Multi-Agent Swarm** coordinated via a shared typed state contract (`RailwayState`):

```
                        [ User Query (Voice or Text in 7 Languages) ]
                                              │
                                              ▼
┌─────────────────────────────────────────────────────────────────────────────────────────────┐
│                       1. SUPERVISOR / ORCHESTRATOR AGENT                                    │
│   • Manages session state machine, memory scratchpad, and SSE real-time telemetry stream    │
└─────────────────────────────────────┬───────────────────────────────────────────────────────┘
                                      │
                                      ▼
┌─────────────────────────────────────────────────────────────────────────────────────────────┐
│                       2. SAFETY & GUARDRAIL AGENT                                           │
│   • Deflects prompt injections, jailbreaks, and out-of-domain queries (flights, code, etc.) │
└─────────────────────────────────────┬───────────────────────────────────────────────────────┘
                                      │ (Safe Railway Query)
                                      ▼
┌─────────────────────────────────────────────────────────────────────────────────────────────┐
│                    3. MULTILINGUAL SLM DISPATCHER AGENT                                     │
│   • Powered by fine-tuned TinyLlama-1.1B + QLoRA adapter (50.5 MB deliverable)              │
│   • Translates queries across EN, HI, Hinglish, MR, BN, TA, TE into strict JSON tool schemas │
└─────────────────────────────────────┬───────────────────────────────────────────────────────┘
                                      │
                       ┌──────────────┴──────────────┬────────────────────────┐
                       ▼                             ▼                        ▼
┌────────────────────────────────┐ ┌───────────────────────────┐ ┌───────────────────────────┐
│     4. RAILRADAR LIVE AGENT    │ │   5. PNR PREDICTIVE AGENT │ │   6. POLICY RAG AGENT     │
│ • Live GPS running tracking    │ │ • Live PNR tracker        │ │ • Dense vector search     │
│ • Delay minutes & next ETA     │ │ • Confirmation probability│ │   (all-MiniLM-L6-v2)      │
│ • Route timetable search       │ │ • Coach/berth allocation  │ │ • 11 official IRCTC docs  │
└──────────────┬─────────────────┘ └─────────────┬─────────────┘ └─────────────┬─────────────┘
               │                                 │                             │
               └────────────────────────┬────────┴─────────────────────────────┘
                                        ▼
┌─────────────────────────────────────────────────────────────────────────────────────────────┐
│                       7. IRCTC BOOKING & DEEPLINK AGENT                                     │
│   • Builds verified, pre-filled official IRCTC booking checkout URLs                        │
└───────────────────────────────────────┬─────────────────────────────────────────────────────┘
                                        │
                                        ▼
┌─────────────────────────────────────────────────────────────────────────────────────────────┐
│                   8. MULTILINGUAL RESPONSE SYNTHESIZER AGENT                                │
│   • Formulates conversational answers in user's native Indic dialect                        │
│   • Constructs rich interactive UI cards and logs execution trace to database audit log    │
└─────────────────────────────────────────────────────────────────────────────────────────────┘
```

---

## 🗂️ 2. Production Codebase Structure

```
backend/
├── Dockerfile                         ← Production container definition
├── requirements.txt                   ← Pinned dependencies
├── README.md                          ← THIS FILE
├── BUILD_PLAN.md                      ← Architecture blueprint
│
└── app/
    ├── main.py                        ← FastAPI application entry point, CORS & lifespan
    ├── config.py                      ← Settings and environment configuration
    │
    ├── schemas/
    │   ├── chat.py                    ← ChatRequest, ChatResponse, PipelineStep
    │   ├── state.py                   ← RailwayState (TypedDict inter-agent contract)
    │   └── railway.py                 ← LiveStatusCard, TrainSearchCard, PNRCard, PolicyCard
    │
    ├── services/
    │   ├── railradar_client.py        ← Authenticated HTTP client for RailRadar 2026 API
    │   ├── rag_service.py             ← 384-dim semantic policy search (all-MiniLM-L6-v2)
    │   ├── cache_service.py           ← Multi-tier cache (Upstash Redis + in-memory TTL)
    │   ├── deeplink_builder.py        ← Official IRCTC booking deep-link generator
    │   └── db_service.py              ← Unified database bridge for sessions and traces
    │
    ├── agents/
    │   ├── supervisor.py              ← Orchestrator / Supervisor Agent (Master loop)
    │   ├── guardrail.py               ← Safety & Guardrail Agent
    │   ├── slm_dispatcher.py          ← SLM Dispatcher Agent (TinyLlama LoRA + fallback)
    │   ├── railradar_live_agent.py    ← Live GPS & Train timetable specialist
    │   ├── pnr_agent.py               ← PNR status & confirmation probability specialist
    │   ├── policy_agent.py            ← Official IRCTC rules RAG specialist
    │   ├── booking_agent.py           ← 1-click booking deep-link specialist
    │   └── synthesizer.py             ← Multilingual response generator & UI card builder
    │
    └── api/
        ├── chat.py                    ← POST /api/chat (SSE streaming & JSON fallback)
        ├── train.py                   ← GET /api/train/{number}/live & /schedule
        ├── search.py                  ← GET /api/search/trains
        ├── pnr.py                     ← GET /api/pnr/{pnr}
        ├── policy.py                  ← POST /api/policy/query
        ├── booking.py                 ← POST /api/booking/deeplink
        └── health.py                  ← GET /api/health & /api/traces
```

---

## 📡 3. REST & Server-Sent Events (SSE) Endpoints

| Endpoint | Method | Params / Payload | Description |
|---|---|---|---|
| `/api/chat` | `POST` | `{"session_id": "...", "query": "...", "language": "hi"}` | **Primary query endpoint**. Streams real-time 5-step pipeline events over SSE or returns JSON. |
| `/api/train/{number}/live` | `GET` | — | Live GPS train location, delay minutes, next halt ETA. |
| `/api/train/{number}/schedule`| `GET` | — | Station halt timetable and route details. |
| `/api/search/trains` | `GET` | `source=MMCT&destination=NDLS&date=YYYY-MM-DD` | Search all scheduled trains between stations. |
| `/api/pnr/{pnr}` | `GET` | — | 10-digit PNR booking status and confirmation probability. |
| `/api/policy/query` | `POST` | `{"query": "Tatkal refund"}` | Vector semantic search over official IRCTC circulars. |
| `/api/booking/deeplink`| `POST`| `{"train_number": "12951", ...}` | Generates pre-filled official IRCTC checkout URL. |
| `/api/health` | `GET` | — | Liveness probe (model, vector store, and live API status). |
| `/api/traces` | `GET` | `limit=15` | Retrieves recent agent execution audit logs. |

---

## 🚀 4. Running Locally

### Option A: Direct Python (Fastest)
```bash
# In the project root:
python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000 --reload
```
Interactive Swagger documentation will be available at:  
👉 **`http://localhost:8000/docs`**

### Option B: Docker Compose
```bash
docker compose up --build
```

---

## 🧪 5. Automated Verification Test Suite

Run the full end-to-end test suite anytime:
```bash
python test_backend_full.py
```
**Results:** **12 / 12 Tests Passed (100%)**
- Database session creation & persistence
- Guardrail safety evaluation and jailbreak prevention
- Live GPS tracking via authentic RailRadar API
- Route train search between stations
- PNR prediction and chart status
- Policy vector similarity search (Tatkal, refund slabs)
- Multi-Agent stream execution across Hindi, Marathi, Bengali, and English
- Audit trace logging in `agent_traces` table
