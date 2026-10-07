# 🖥️ IRCTC-Query Backend — 100% Free Live Cloud Build Guide
## FastAPI Orchestration Engine + Live RailRadar Integration + Free Cloud Storage (Supabase + Upstash)

> **FOR THE BACKEND ARCHITECT (Lead):**
> **Zero Local DB. Zero Paid Cloud Services ($0 Cost). 100% Live in Production.**
> This guide details the complete FastAPI backend architecture connecting to live cloud databases, live railway APIs, and the trained SLM.

---

## 📌 1. Architecture Overview

```
                                  ┌───────────────────────────┐
                                  │   Frontend / Mobile App   │
                                  └─────────────┬─────────────┘
                                                │ REST / WebSockets
                                                ▼
                   ┌────────────────────────────────────────────────────────┐
                   │               FASTAPI ORCHESTRATION SERVER             │
                   │    (Hosted Free on Render.com or HuggingFace Spaces)   │
                   └───────┬──────────────┬─────────────┬─────────────┬─────┘
                           │              │             │             │
              Tool Routing │              │ SQL & RAG   │ Sub-15ms    │ Live GPS
                           ▼              ▼             ▼             ▼
                   ┌──────────────┐ ┌───────────┐ ┌───────────┐ ┌───────────┐
                   │  Trained SLM │ │  Supabase │ │  Upstash  │ │ RailRadar │
                   │  (PyTorch /  │ │  Cloud DB │ │ Serverless│ │  Live API │
                   │  ONNX Model) │ │ +pgvector │ │   Redis   │ │ (Schedules│
                   │  (Action AI) │ │ (Sessions)│ │  (Cache)  │ │  & Status)│
                   └──────────────┘ └───────────┘ └───────────┘ └───────────┘
```

---

## ☁️ 2. 100% Free Cloud Infrastructure ($0 Budget)

| Component | Free Cloud Provider | Permanent Free Limits | Configuration Variable |
|---|---|---|---|
| **API Server Hosting** | **Render.com** or **HF Spaces** | Free Web Service with public HTTPS URL | `PORT=8000` |
| **Relational & Vector DB** | **Supabase** (Postgres + pgvector) | 500 MB DB, AWS Mumbai region | `DATABASE_URL` |
| **In-Memory Cache** | **Upstash** (Serverless Redis) | 10,000 commands/day, 256 MB | `REDIS_URL` |
| **Live Railway API** | **RailRadar REST API** | Active API Key (`.env`) | `RAIL_RADAR_API_KEY` |

---

## 🗂️ 3. Folder Structure

```
backend/
├── README.md                          ← THIS FILE
├── requirements.txt                   ← Python dependencies
├── .env                               ← Secrets & cloud connection strings
├── .env.example                       ← Sample template
│
├── app/
│   ├── main.py                        ← FastAPI entry point & CORS middleware
│   ├── config.py                      ← Pydantic settings loading from cloud env
│   │
│   ├── api/                           ← API Routes
│   │   ├── chat.py                    ← POST /api/chat (Main Natural Language Orchestrator)
│   │   ├── train.py                   ← GET  /api/train/{number}/live & /schedule
│   │   ├── search.py                  ← GET  /api/search/trains
│   │   ├── pnr.py                     ← GET  /api/pnr/{pnr}
│   │   ├── policy.py                  ← POST /api/policy/query (RAG via pgvector)
│   │   ├── deeplink.py                ← POST /api/booking/deeplink (IRCTC checkout)
│   │   └── health.py                  ← GET  /api/health
│   │
│   ├── services/                      ← Business Logic & Integrations
│   │   ├── agent_orchestrator.py      ← Master Agentic Loop (Scratchpad, Memory, Planning)
│   │   ├── slm_engine.py              ← Ingests query → outputs tool-call JSON
│   │   ├── memory_service.py          ← Redis Session State & Supabase Long-term Memory
│   │   ├── railradar_client.py        ← Authenticated HTTP client for live train data
│   │   ├── pgvector_rag.py            ← Semantic policy search in Supabase
│   │   ├── redis_cache.py             ← Upstash caching layer (TTL 60s live, 24h schedule)
│   │   └── deeplink_builder.py        ← Constructs pre-filled IRCTC booking URLs
│   │
│   └── db/                            ← Database Models
│       ├── connection.py              ← Async SQLAlchemy connection pool to Supabase
│       └── models.py                  ← User, Session, Message, Memory, Trace tables
```

---

## 🤖 3.1 The Agentic Orchestrator & Memory Execution Loop

Our backend does not treat the SLM as a passive one-shot text generator. It operates as an **Autonomous Agent with Memory and Tool Execution**:

```
 [User sends: "What about 3A fare for that train?"]
                        │
                        ▼
 ┌────────────────────────────────────────────────────────┐
 ├─ 1. MEMORY RECALL (Upstash Redis + Supabase)           │
 │  • Fetches active state machine: session:123:state     │
 │    → Recalls: source=MMCT, dest=NDLS, train_no=12951   │
 │  • Fetches user preferences: preferred_class="3A"      │
 └──────────────────────┬─────────────────────────────────┘
                        ▼
 ┌────────────────────────────────────────────────────────┐
 ├─ 2. REASONING & TOOL PLANNING (SLM Action Core)        │
 │  • SLM detects context dependency (User said "that")   │
 │  • Resolves "that train" → "12951" from memory         │
 │  • Emits: <|tool_call|>{"tool": "get_fare_enquiry",    │
 │            "train": "12951", "class": "3A"}           │
 └──────────────────────┬─────────────────────────────────┘
                        ▼
 ┌────────────────────────────────────────────────────────┐
 ├─ 3. INTELLIGENT CACHE CHECK (Upstash Redis)            │
 │  • Key: cache:fare:12951:MMCT:NDLS:3A                  │
 │  • Hit: Return cached fare in 8ms                      │
 │  • Miss: Call RailRadar API → cache result for 12 hrs  │
 └──────────────────────┬─────────────────────────────────┘
                        ▼
 ┌────────────────────────────────────────────────────────┐
 ├─ 4. STATE UPDATE & TRACE AUDIT                         │
 │  • Updates journey state in Redis: class="3A"          │
 │  • Logs step to Supabase agent_traces table            │
 │  • Synthesizes grounded visual card + native text      │
 └────────────────────────────────────────────────────────┘
```


---

## ⚙️ 4. Environment Configuration (`.env`)

Create your `.env` in `backend/` using free cloud credentials:

```env
# ─── Server ──────────────────────────────────────────────
APP_ENV=production
DEBUG=false
PORT=8000
CORS_ORIGINS=["http://localhost:3000","https://*.vercel.app"]

# ─── Supabase PostgreSQL + pgvector (100% Free Cloud) ────
# Get from: https://supabase.com -> Project Settings -> Database -> Connection Pooling URI
DATABASE_URL=postgresql+asyncpg://postgres.[YOUR-REF]:[YOUR-PASSWORD]@aws-0-ap-south-1.pooler.supabase.com:6543/postgres

# ─── Upstash Redis Cache (100% Free Serverless) ──────────
# Get from: https://upstash.com -> Database Details -> Redis URL
REDIS_URL=rediss://default:[YOUR-TOKEN]@[YOUR-ENDPOINT].upstash.io:6379

# ─── RailRadar API Key (Active Live API) ──────────────────
RAIL_RADAR_API_KEY=rg_75495a710a984eee9d21b6f7082a25bc
RAIL_RADAR_BASE_URL=https://api.railradar.in/v1

# ─── SLM Model & LoRA Adapter Configuration ────────────
# Path to fine-tuned LoRA package from slm/COLAB_TRAINED_MODEL
SLM_ADAPTER_PATH=../slm/COLAB_TRAINED_MODEL/irctc_slm_lora_package/lora_model
# Path to local base model weights (or "TinyLlama/TinyLlama-1.1B-Chat-v1.0" for HF Hub)
SLM_BASE_MODEL_PATH=../slm/COLAB_TRAINED_MODEL/TinyLlama-1.1B-Chat-v1.0
SLM_DEVICE=cuda # or cpu
```

> 📖 **Complete Step-by-Step Backend Architecture & Code Blueprint:**  
> For the comprehensive production engineering plan detailing file-by-file implementation, see **[`backend/BUILD_PLAN.md`](file:///c:/Users/junai/Desktop/BE_PROJECT/backend/BUILD_PLAN.md)**.

---

## 📡 5. Complete API Endpoint Specifications

### 1. Main Chat & Natural Language Query
* **Endpoint:** `POST /api/chat`
* **Request:**
  ```json
  {
    "session_id": "sess_89f72c01",
    "query": "12951 का लाइव स्टेटस क्या है?",
    "language": "hi"
  }
  ```
* **Processing Flow:**
  1. FastAPI passes query to the trained SLM.
  2. SLM decodes tool call: `<|tool_call|>{"tool": "get_running_status", "arguments": {"train_number": "12951"}}`.
  3. FastAPI checks Upstash Redis for key `cache:train:live:12951`.
  4. If cache miss, queries RailRadar API: `GET https://api.railradar.in/v1/trains/12951/live`.
  5. Caches live location in Redis for **60 seconds**.
  6. Returns structured response with visual cards.
* **Response:**
  ```json
  {
    "success": true,
    "intent": "RUNNING_STATUS",
    "tool_executed": "get_running_status",
    "card_type": "LIVE_TRAIN_STATUS",
    "data": {
      "train_number": "12951",
      "train_name": "Tejas Rajdhani Express",
      "current_station": "Surat (ST)",
      "delay_minutes": 0,
      "status": "ON TIME",
      "next_station": "Vadodara Junction (BRC)"
    },
    "text_response": "ट्रेन 12951 (तेजस राजधानी एक्सप्रेस) सूरत स्टेशन पर समय पर है और अगला स्टॉप वडोदरा जंक्शन है।"
  }
  ```

---

### 2. Live Running Status
* **Endpoint:** `GET /api/train/{train_number}/live?date=2026-10-02`
* **Response:** Direct real-time GPS location, delay in minutes, and platform number.

### 3. Real-Time Train Search
* **Endpoint:** `GET /api/search/trains?source=MMCT&destination=NDLS&date=2026-10-03&class=3A`
* **Response:** List of operating trains, departure/arrival times, travel duration, and class availability.

### 4. Official IRCTC Deep-Link Booking Handoff
* **Endpoint:** `POST /api/booking/deeplink`
* **Request:**
  ```json
  {
    "source": "MMCT",
    "destination": "NDLS",
    "train_number": "12951",
    "travel_class": "3A",
    "journey_date": "2026-10-15",
    "quota": "GN"
  }
  ```
* **Response:**
  ```json
  {
    "success": true,
    "official_booking_url": "https://www.irctc.co.in/nget/booking/train-list?srcStn=MMCT&destStn=NDLS&jrnyDate=20261015&cls=3A&quota=GN",
    "mobile_app_intent": "irctc://booking?train=12951&date=20261015",
    "instructions": "Click to open official IRCTC e-Ticketing with pre-filled journey details."
  }
  ```

### 5. Policy RAG Search via Supabase `pgvector`
* **Endpoint:** `POST /api/policy/query`
* **Request:** `{"query": "Tatkal ticket cancellation charges for AC 3-Tier"}`
* **Response:**
  ```json
  {
    "answer": "According to Indian Railways Commercial Circular No. 42, no refund is granted on cancellation of confirmed Tatkal tickets. For waitlisted Tatkal tickets, cancellation charges are deducted as per standard clerkage rules.",
    "source_document": "tatkal_policy.txt",
    "confidence_score": 0.89
  }
  ```

---

## 🚀 6. Step-by-Step Free Cloud Deployment (Render.com)

To make your backend live on the public internet at zero cost:

1. **Push your code to GitHub:**
   ```bash
   git add .
   git commit -m "Deploy FastAPI Backend"
   git push origin main
   ```
2. **Go to [render.com](https://render.com) (Free Tier):**
   * Click **New → Web Service**.
   * Connect your GitHub repository.
   * Root Directory: `backend`
   * Runtime: **Python 3**
   * Build Command: `pip install -r requirements.txt`
   * Start Command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   * Plan: **Free ($0/month)**
3. **Add Environment Variables in Render Dashboard:**
   * Add `DATABASE_URL` (from Supabase)
   * Add `REDIS_URL` (from Upstash)
   * Add `RAIL_RADAR_API_KEY` (`rg_75495a710a984eee9d21b6f7082a25bc`)
4. **Click "Deploy Web Service":**
   * In 2 minutes, Render gives you a permanent, live HTTPS URL (e.g. `https://irctc-query-api.onrender.com`).
   * Your frontend can call this live backend from anywhere in the world!
