# 🚀 IRCTC-Query — MASTER PLAN FOR NEXT (Full Production Roadmap)
## Step-by-Step Blueprint: Moving from Tested Prototype to Live, Production-Scale System

---

## 📌 1. Executive Context & Strategy Shift

During the initial phase of the project, we evaluated two paths:
1. **Initial Theoretical Plan:** Build a 66.7M parameter transformer from scratch.
2. **Actual Developed Deliverable:** **Fine-Tuned `TinyLlama-1.1B-Chat-v1.0` via QLoRA (Rank 16, Alpha 32)** on Google Colab T4 GPU across 7 language groups.

### Why the Pivot Succeeded:
- Training from scratch on limited compute produced high grammar errors and hallucinations.
- QLoRA fine-tuning on TinyLlama-1.1B converged to a **0.0448 loss** in 66.7 minutes, delivering:
  - **100% valid JSON tool calling**
  - **100% tool selection accuracy**
  - **88.8% argument-field extraction accuracy**
  - **87.6% intent accuracy**
  - Ultra-compact deliverable package: **50.5 MB LoRA adapter** (`slm/COLAB_TRAINED_MODEL/irctc_slm_lora_package`).
- The prototype server in `slm/COLAB_TRAINED_MODEL/terminal-chat/` proved that the model flawlessly ingests queries in English, Hindi, Hinglish, Marathi, Bengali, Tamil, and Telugu, emitting strict JSON actions.

### 🎯 The Next Mission: Scale to Real Production (No Mocks, Live Scale)
In the prototype test server, responses were generated from a static Python dictionary (`railway_engine.py`).  
**Now, we must scale the system to a 100% live, authentic, production-grade architecture:**
- Real live **RailRadar REST API** (authentic 2026 train GPS locations, delays, timetables).
- Real live **Supabase PostgreSQL** (users, sessions, persistent conversation history, audit traces).
- Real live **Supabase `pgvector` RAG** (semantic retrieval over official Indian Railways circulars for Tatkal, cancellation, refund rules).
- Real live **Upstash Serverless Redis** (sub-15ms caching and stateful multi-turn scratchpad memory).
- Real production **Next.js 14 PWA frontend** with Server-Sent Events (SSE) streaming and rich interactive visual cards.

---

## 🏛️ 2. Execution Strategy: Local-First with 100% Live Cloud Services

As requested, we build the entire system **first on your local machine, connecting directly to real live cloud services**:

```
┌────────────────────────────────────────────────────────────────────────┐
│                     DEVELOPER WORKSTATION (YOUR PC)                    │
│                                                                        │
│   ┌─────────────────────────────┐       ┌───────────────────────────┐  │
│   │    Next.js 14 PWA (Port 3000)│◄──────┤ FastAPI Backend (Port 8000)│  │
│   │   • Dual-Pane UI            │  SSE  │ • Agent Orchestrator      │  │
│   │   • Rich Railway Cards      │       │ • SLM Engine (TinyLlama)  │  │
│   │   • Voice Mic & Audio Wave  │       │ • Pydantic Schema Guard   │  │
│   └─────────────────────────────┘       └─────────────┬─────────────┘  │
└───────────────────────────────────────────────────────┼────────────────┘
                                                        │ HTTPS / TLS
                      ┌─────────────────────────────────┴─────────────────────────────────┐
                      ▼                                 ▼                                 ▼
       ┌─────────────────────────────┐   ┌─────────────────────────────┐   ┌─────────────────────────────┐
       │     SUPABASE CLOUD DB       │   │    UPSTASH CLOUD REDIS      │   │     RAILRADAR LIVE API      │
       │   (Postgres 16 + pgvector)  │   │   (Serverless Redis Cache)  │   │     (Live Train Tracking)   │
       ├─────────────────────────────┤   ├─────────────────────────────┤   ├─────────────────────────────┤
       │ • Persistent chat sessions  │   │ • Live GPS cache (60s TTL)  │   │ • Real-time GPS location    │
       │ • User profiles & habits    │   │ • Timetable cache (24h TTL) │   │ • Platform & station delays │
       │ • LIVE RAG Policy Vectors   │   │ • Active Journey State      │   │ • Seat availability & fares │
       │ • Agent execution audit logs│   │ • Sub-15ms latency response │   │ • Official PNR validation   │
       └─────────────────────────────┘   └─────────────────────────────┘   └─────────────────────────────┘
```

### Why This Strategy Is Optimal:
1. **Zero Cloud Hosting Bottlenecks During Development:** No waiting for cloud deployments, no build timeouts, no cold-start lag.
2. **Authentic Production Scale:** You are NOT using local mock databases or mock JSON. You are using the exact same live cloud databases, vector embeddings, and railway APIs that production uses.
3. **Seamless 1-Click Cloud Launch Later:** Because all secrets and connection strings are managed through standard `.env` variables, when you eventually deploy to free cloud hosts (Vercel for frontend, Render/Hugging Face Spaces for backend), **it requires 0 code rewrites**.

---

## 📋 3. Step-by-Step Implementation Roadmap (Part-by-Part)

---

### 🟢 PART 1: Cloud Database & Live RAG Setup (The Knowledge Foundation)
*Responsible Handbook:* **[`db/BUILD_PLAN.md`](file:///c:/Users/junai/Desktop/BE_PROJECT/db/BUILD_PLAN.md)**

#### Step 1.1: Initialize Supabase Cloud Database (Free Forever)
1. Sign up at [supabase.com](https://supabase.com).
2. Create a new project: `irctc-query-db` in AWS Mumbai (`ap-south-1`).
3. Open the **SQL Editor** in Supabase dashboard.
4. Execute the complete DDL script from [`db/BUILD_PLAN.md`](file:///c:/Users/junai/Desktop/BE_PROJECT/db/BUILD_PLAN.md#2-complete-database-ddl-schema-dbschemasql):
   - Enables `vector` extension.
   - Creates `users`, `chat_sessions`, `chat_messages`.
   - Creates `railway_policy_vectors` with **HNSW index** (`vector_cosine_ops`).
   - Creates `agent_traces` audit table.
5. Create the stored procedure `match_railway_policies` in Supabase SQL editor for vector similarity matching.
6. Copy your connection URI from **Project Settings → Database → Connection Pooling**.

#### Step 1.2: Initialize Upstash Cloud Redis (Free Forever)
1. Sign up at [upstash.com](https://upstash.com).
2. Create a Redis database in `ap-south-1` (Mumbai).
3. Copy the `rediss://...` connection URL.

#### Step 1.3: Run Live Policy RAG Ingestion Pipeline
1. In your local terminal, navigate to the project directory:
   ```bash
   pip install sentence-transformers psycopg2-binary python-dotenv
   ```
2. Populate `.env` with your `DATABASE_URL` and `REDIS_URL`.
3. Run the automated ingestion script:
   ```bash
   python db/ingest_policies.py
   ```
4. Verify that chunks from `tatkal_policy.txt`, `cancellation_policy.txt`, `refund_policy.txt`, etc., are embedded and inserted into Supabase `railway_policy_vectors`.

---

### 🟢 PART 2: Production Backend Service (The Intelligent Orchestrator)
*Responsible Handbooks:* **[`backend/BUILD_PLAN.md`](file:///c:/Users/junai/Desktop/BE_PROJECT/backend/BUILD_PLAN.md)** & **[`slm/BUILD_PLAN.md`](file:///c:/Users/junai/Desktop/BE_PROJECT/slm/BUILD_PLAN.md)**

#### Step 2.1: Setup Backend Environment
```bash
cd backend
python -m venv venv
# Windows:
.\venv\Scripts\activate
pip install -r requirements.txt
```

#### Step 2.2: Implement SLM Production Engine (`app/services/slm_engine.py`)
- Load `TinyLlama-1.1B-Chat-v1.0` base weights and attach `slm/COLAB_TRAINED_MODEL/irctc_slm_lora_package/lora_model`.
- Implement ChatML prompt construction `<|user|>\n{query}\n<|assistant|>\n`.
- Implement deterministic greedy decoding with JSON schema extraction.

#### Step 2.3: Implement Live RailRadar Client (`app/services/railradar_client.py`)
- Authenticate with `RAIL_RADAR_API_KEY=rg_75495a710a984eee9d21b6f7082a25bc`.
- Connect to `https://api.railradar.in/v1`:
  - `GET /trains/{number}/live` (Real-time GPS running location, delay).
  - `GET /trains/between` (Real-time train search between stations).
  - `GET /pnr/{pnr}` (Real-time PNR confirmation status).
- Wrap responses in Upstash Redis cache (TTL: 60s for live running status, 10m for search).

#### Step 2.4: Implement Live pgvector RAG Service (`app/services/pgvector_rag.py`)
- Ingest user query and compute 384-dimensional dense vector using `all-MiniLM-L6-v2`.
- Execute Supabase stored procedure `match_railway_policies` with threshold `0.65`.
- Retrieve official Indian Railways policy rules with citations.

#### Step 2.5: Implement Agent Orchestrator & SSE Streaming Endpoint (`POST /api/chat`)
- Build the 4-step pipeline:
  1. **Step 1:** Recall multi-turn state from Upstash Redis.
  2. **Step 2:** Execute SLM reasoning to emit tool call JSON.
  3. **Step 3:** Route and execute live cloud tools (RailRadar or Supabase RAG).
  4. **Step 4:** Format structured cards + multilingual explanation and log trace to Supabase.
- Stream events over `text/event-stream` for live frontend telemetry.

#### Step 2.6: Verify Backend Locally
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```
Open `http://localhost:8000/docs` to test endpoints with live parameters.

---

### 🟢 PART 3: Production Frontend (The Interactive User Canvas)
*Responsible Handbook:* **[`frontend/BUILD_PLAN.md`](file:///c:/Users/junai/Desktop/BE_PROJECT/frontend/BUILD_PLAN.md)**

#### Step 3.1: Initialize Next.js 14 PWA
```bash
cd frontend
npm install next react react-dom lucide-react next-pwa
```

#### Step 3.2: Implement Dual-Pane Layout & Streaming Hook
- **Left Pane:** Chat timeline with native Indic typography and autoscroll.
- **Right Pane:** Expandable real-time 4-step execution stepper (Memory → Neural Inference → Tool Call → Final Answer).
- Implement `useChatStream.ts` hook consuming `http://localhost:8000/api/chat`.

#### Step 3.3: Implement Rich Embedded Railway Action Cards
- `LiveStatusCard.tsx`: Train delay tag, current location, next station ETA, live GPS sync indicator.
- `TrainSearchCard.tsx`: Departure/arrival times, travel duration, available classes (1A, 2A, 3A, SL).
- `PNRStatusCard.tsx`: RAC/CNF badge, coach and berth allocation.
- `PolicyCard.tsx`: Official IRCTC rules with citation badge and refund slabs.
- `IRCTCBookingCard.tsx`: Pre-filled deep-link button opening official IRCTC website.

#### Step 3.4: Implement Regional Voice Ingestion
- Web Audio API waveform visualizer.
- SpeechRecognition integration supporting Hindi, Marathi, Bengali, Tamil, Telugu, and English.

#### Step 3.5: Run Frontend Locally
```bash
npm run dev
```
Open `http://localhost:3000` to interact with your complete system.

---

### 🟢 PART 4: End-to-End System Integration Testing

Verify the complete system end-to-end on your local workstation across all real-world use cases:

| Test Case | Example Query | Language | Expected Action | Expected Card |
|---|---|---|---|---|
| **1. Live Status** | *"Train 12951 abhi kahan pahunchi hai?"* | Hinglish | SLM emits `get_running_status` → RailRadar live API called | `LiveStatusCard` (Delay, Current Station) |
| **2. Train Search** | *"मुंबई से नई दिल्ली की ट्रेन बताओ कल"* | Hindi | SLM emits `search_trains` → RailRadar timetables called | `TrainSearchCard` (List of Rajdhani, Tejas) |
| **3. PNR Enquiry** | *"What is the status of PNR 4521896325?"* | English | SLM emits `get_pnr_status` → RailRadar PNR tracker | `PNRStatusCard` (Berth, Coach, RAC status) |
| **4. Live Policy RAG** | *"Tatkal ticket cancel karne par kitna refund milta hai?"* | Hindi / Hinglish | SLM triggers RAG → Supabase `pgvector` retrieves official circular | `PolicyCard` ("No refund on confirmed Tatkal") |
| **5. Deep-Link Booking** | *"Book 3A ticket for 12951 on 15th October"* | English | SLM emits `create_booking_deeplink` → Generates URL | `IRCTCBookingCard` (Direct IRCTC checkout link) |

---

### 🟢 PART 5: Zero-Cost Cloud Deployment (Future Final Step)

When you are ready to present or host the project publicly on the web for your professors:

1. **Frontend Hosting (Vercel — Free):**
   - Push repository to GitHub.
   - Import `frontend` project on [vercel.com](https://vercel.com).
   - Set environment variable: `NEXT_PUBLIC_BACKEND_URL=https://your-backend.onrender.com`.
   - Click Deploy (instant permanent global HTTPS URL).

2. **Backend Hosting (Render.com or Hugging Face Spaces — Free):**
   - Import repository on [render.com](https://render.com).
   - Root directory: `backend`.
   - Build command: `pip install -r requirements.txt`.
   - Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`.
   - Add environment variables: `DATABASE_URL`, `REDIS_URL`, `RAIL_RADAR_API_KEY`.
   - Click Deploy.

---

## 📚 4. Directory Component Reference Matrix

| Component | Detailed Build Plan File | Core Responsibility |
|---|---|---|
| **SLM Inference & Serving** | [`slm/BUILD_PLAN.md`](file:///c:/Users/junai/Desktop/BE_PROJECT/slm/BUILD_PLAN.md) | TinyLlama-1.1B + QLoRA model loading, deterministic tool JSON extraction, GPU/CPU optimization |
| **Backend Orchestrator** | [`backend/BUILD_PLAN.md`](file:///c:/Users/junai/Desktop/BE_PROJECT/backend/BUILD_PLAN.md) | FastAPI agentic loop, RailRadar API client, SSE streaming endpoints, memory orchestration |
| **Database & Live RAG** | [`db/BUILD_PLAN.md`](file:///c:/Users/junai/Desktop/BE_PROJECT/db/BUILD_PLAN.md) | Supabase Postgres DDL, pgvector HNSW indexing, policy ingestion pipeline, Upstash Redis caching |
| **Frontend Web / PWA** | [`frontend/BUILD_PLAN.md`](file:///c:/Users/junai/Desktop/BE_PROJECT/frontend/BUILD_PLAN.md) | Next.js 14 App Router, dual-pane streaming layout, interactive train widgets, voice recording |
| **Local Model Setup** | [`slm/SETUP.MD`](file:///c:/Users/junai/Desktop/BE_PROJECT/slm/SETUP.MD) | Downloading base weights, local CLI testing, and terminal benchmark demo |
