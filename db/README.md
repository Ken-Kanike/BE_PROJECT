# 🗄️ IRCTC-Query — Complete Agentic Memory & Caching Architecture
## 100% Free Cloud Infrastructure: Supabase (PostgreSQL 16 + pgvector) + Upstash (Serverless Redis)

> **FOR THE DATA & BACKEND ARCHITECTS:**
> **How to build a true Autonomous Agent over a Small Language Model (SLM) without hallucination or memory loss.**
> This document details the 4-tier Agentic Memory system and 2-tier intelligent caching engine, running 100% in the cloud at **$0 cost**.

---

## 🧠 The 4-Tier Agentic Memory System

A domain-specific SLM becomes a true **Agent** when it has structured memory. Our architecture divides memory into 4 operational tiers:

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                                 4-TIER AGENTIC MEMORY                                 │
├────────────────────┬──────────────┬──────────────┬─────────────────────────────────────┤
│ Memory Tier        │ Storage      │ Life / TTL   │ What It Stores                      │
├────────────────────┼──────────────┼──────────────┼─────────────────────────────────────┤
│ 1. Working Memory  │ Redis In-Mem │ Single Turn  │ • Agent thought scratchpad          │
│    (Scratchpad)    │ (Upstash)    │ (~10-30 sec) │ • Multi-step tool execution queue   │
│                    │              │              │ • Intermediate API JSON outputs     │
├────────────────────┼──────────────┼──────────────┼─────────────────────────────────────┤
│ 2. Session Slot    │ Redis Hash   │ 30 Minutes   │ • Active Journey State Machine      │
│    Memory (State)  │ (Upstash)    │ (Sliding)    │ • Resolved slots: {src, dst, date}  │
│                    │              │              │ • Last 6 conversation turns         │
├────────────────────┼──────────────┼──────────────┼─────────────────────────────────────┤
│ 3. Semantic Memory │ Supabase     │ Permanent    │ • Past conversation summaries       │
│    (Recall)        │ pgvector     │              │ • Vector search over past user trips│
│                    │              │              │ • "Book same train as last time"    │
├────────────────────┼──────────────┼──────────────┼─────────────────────────────────────┤
│ 4. Episodic Memory │ Supabase     │ Permanent    │ • User profile & preferences        │
│    (Profile)       │ PostgreSQL   │              │ • Senior citizen / lower berth tag  │
│                    │              │              │ • Co-passengers & favorite routes   │
└────────────────────┴──────────────┴──────────────┴─────────────────────────────────────┘
```

---

## ⚡ 1. Tier 1 & Tier 2: Realtime Agent Memory in Upstash Redis

### A. Active Journey State Machine (`session:{id}:state`)
When an agent converses across multiple turns, it must maintain a **Slot State Machine** in Redis so the user doesn't have to repeat themselves:

```redis
# Redis Hash: session:sess_9823a:state
HSET session:sess_9823a:state \
    current_intent "SEARCH_TRAIN" \
    source_code "MMCT" \
    source_name "Mumbai Central" \
    dest_code "NDLS" \
    dest_name "New Delhi" \
    travel_date "2026-10-15" \
    travel_class "3A" \
    selected_train "12951" \
    booking_step "CONFIRM_PASSENGERS" \
    language "hi"

# Automatically expires after 30 minutes of inactivity
EXPIRE session:sess_9823a:state 1800
```

### B. Sliding Window Dialogue Buffer (`session:{id}:history`)
Keeps the last 6 turns formatted in ChatML tokens for feeding into the SLM prompt:
```redis
# Push latest turn and keep only last 6 turns (LPUSH + LTRIM)
LPUSH session:sess_9823a:history '{"role":"user","content":"कल की 3A की ट्रेन बताओ"}'
LPUSH session:sess_9823a:history '{"role":"assistant","content":"मुंबई से दिल्ली के लिए तेजस राजधानी (12951) में 3A उपलब्ध है।"}'
LTRIM session:sess_9823a:history 0 5
EXPIRE session:sess_9823a:history 1800
```

---

## 🔍 2. Tier 3 & Tier 4: Long-Term Memory in Supabase (Postgres + pgvector)

### A. Semantic Memory for Past Trip Recall (`user_trip_memories`)
When a user returns weeks later and asks: *"Last time jo train li thi wahi book karo"* (*"Book the same train I took last time"*), the SLM cannot recall this from Redis because the session has expired.

**The Solution:** Past booked trips and preferences are embedded into Supabase `pgvector`:

```sql
CREATE TABLE user_trip_memories (
    id BIGSERIAL PRIMARY KEY,
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    train_number VARCHAR(10) NOT NULL,
    train_name VARCHAR(150),
    source_code VARCHAR(10),
    dest_code VARCHAR(10),
    travel_class VARCHAR(5),
    trip_summary TEXT NOT NULL,                  -- "Traveled from Mumbai to Delhi on 12951 Rajdhani in 3A"
    summary_vector vector(384),                  -- Embedded via all-MiniLM-L6-v2
    booked_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_user_trip_vector ON user_trip_memories USING hnsw (summary_vector vector_cosine_ops);
```

When the user mentions "last time train", the agent embeds the query and runs:
```sql
SELECT train_number, train_name, source_code, dest_code, travel_class 
FROM user_trip_memories 
WHERE user_id = $1 
ORDER BY summary_vector <=> $2::vector 
LIMIT 1;
```
The agent instantly recalls: *"You took the 12951 Tejas Rajdhani from Mumbai Central to New Delhi. Shall I search for the same train?"*

---

### B. Episodic User Preferences (`user_preferences`)
Stores explicit passenger preferences:
```sql
CREATE TABLE user_preferences (
    user_id UUID PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    preferred_language VARCHAR(10) DEFAULT 'hi',
    preferred_class VARCHAR(5) DEFAULT '3A',     -- 1A, 2A, 3A, SL
    berth_preference VARCHAR(10) DEFAULT 'LB',   -- LB (Lower Berth), SL (Side Lower)
    has_senior_citizen BOOLEAN DEFAULT FALSE,
    saved_passengers JSONB DEFAULT '[]'::jsonb,  -- [{name: "Aarav", age: 34, gender: "M"}]
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);
```

---

## ⚡ 3. The 2-Tier Intelligent Caching Engine

To avoid exhausting the free RailRadar API quota and to achieve **sub-15ms response times**, we use a two-tier caching strategy in Upstash Redis:

```
  [User Query]
       │
       ▼
  ┌────────────────────────────────────────────────────────┐
  │ TIER 1: SEMANTIC QUERY CACHE                           │
  │ • Has someone asked this exact semantic question?      │
  │ • e.g. "tatkal cancellation rules for 3a"              │
  │   → Hit: Returns cached verified policy instantly!     │
  └────────────────────────┬───────────────────────────────┘
                           │ (Cache Miss)
                           ▼
  ┌────────────────────────────────────────────────────────┐
  │ TIER 2: ATOMIC TOOL RESULT CACHE                       │
  │ • Prevents duplicate external API calls                │
  │ • cache:train:live:{no}:{date}  (TTL: 60 seconds)      │
  │ • cache:train:schedule:{no}     (TTL: 24 hours)        │
  │ • cache:search:{src}:{dst}      (TTL: 10 minutes)      │
  │ • cache:station:live:{code}     (TTL: 3 minutes)       │
  └────────────────────────────────────────────────────────┘
```

### Exact Cache Keys, TTLs & Eviction Policies

| Key Format | Storage Engine | TTL | Data Type | Why This Exact TTL? |
|---|---|---|---|---|
| `cache:live:{train_no}:{date}` | Upstash Redis | **60 sec** | JSON | Live train GPS updates every 1–2 mins from NTES. |
| `cache:sched:{train_no}` | Upstash Redis | **24 hours** | JSON | Railway timetables rarely change mid-day. |
| `cache:search:{src}:{dst}:{date}` | Upstash Redis | **10 mins** | JSON | Available trains between cities remain static. |
| `cache:station:board:{code}` | Upstash Redis | **3 mins** | JSON | Platform arrivals/departures shift dynamically. |
| `cache:policy:{hash}` | Upstash Redis | **7 days** | JSON | Official IRCTC policy rules stay constant. |
| `ratelimit:{ip}` | Upstash Redis | **60 sec** | Integer | Sliding window limit: 60 req/min per IP. |

---

## 🕵️ 4. Agent Traceability & Audit Logs (`agent_traces`)

Every decision made by the agentic SLM is logged to Supabase for debugging and project viva inspection:

```sql
CREATE TABLE agent_traces (
    id BIGSERIAL PRIMARY KEY,
    session_id VARCHAR(64) NOT NULL,
    user_query TEXT NOT NULL,
    slm_raw_output TEXT NOT NULL,                -- Exact tokens generated by model
    intent_detected VARCHAR(64),
    tools_planned JSONB NOT NULL,                -- ["search_trains", "get_running_status"]
    tools_executed JSONB NOT NULL,               -- Actual arguments and execution status
    intermediate_memory JSONB,                  -- State of scratchpad during step
    execution_time_ms INTEGER,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_agent_traces_session ON agent_traces(session_id);
```

---

## 🔒 5. Resource Limits & Cost: 100% Free Forever

* **Upstash Redis:** 10,000 commands/day allows ~1,500 full multi-turn agent turns every day.
* **Supabase PostgreSQL & pgvector:** 500 MB is enough to store 250,000 user memory records and 50,000 agent execution traces.
* **Cost:** **$0.00 / month forever** (No credit cards needed).

---

## 📖 6. Implementation Blueprint & Build Guide

For the exact SQL scripts, embedding ingestion pipeline for railway policy documents, and step-by-step database setup instructions:

👉 **See the complete [`db/BUILD_PLAN.md`](file:///c:/Users/junai/Desktop/BE_PROJECT/db/BUILD_PLAN.md)**

