# 🗄️ IRCTC-Query Database & Live RAG — Complete Engineering Blueprint
## Supabase PostgreSQL 16 + pgvector + Upstash Serverless Redis

---

## 📌 1. Architecture Overview

To support a production-grade, deployed Indian Railways AI assistant, the database layer must operate **live at real scale**, handling both **structured transactional memory** and **live semantic policy retrieval (RAG)** at **$0 cloud cost**:

```
                                  ┌─────────────────────────────┐
                                  │    FastAPI Orchestrator     │
                                  └──────────────┬──────────────┘
                                                 │
                        ┌────────────────────────┴────────────────────────┐
                        │                                                 │
                        ▼                                                 ▼
        ┌───────────────────────────────┐                 ┌───────────────────────────────┐
        │       UPSTASH REDIS           │                 │      SUPABASE POSTGRESQL      │
        │    (Sub-15ms Live Cache)      │                 │     (+ pgvector Extension)    │
        ├───────────────────────────────┤                 ├───────────────────────────────┤
        │ • Live GPS Cache (60s TTL)    │                 │ • Relational Tables:          │
        │ • Master Schedules (24h TTL)  │                 │   - users, chat_sessions      │
        │ • Active Session State Machine│                 │   - chat_messages, traces     │
        │ • Working Scratchpad Memory   │                 │ • Live Vector Knowledge (RAG):│
        │ • Sliding Chat History Buffer │                 │   - railway_policy_vectors    │
        │ • Sliding-window Rate Limiter │                 │   - user_trip_memories        │
        └───────────────────────────────┘                 └───────────────────────────────┘
```

---

## 🏛️ 2. Complete Database DDL Schema (`db/schema.sql`)

The schema utilizes PostgreSQL 16 with the `pgvector` extension and `HNSW` (Hierarchical Navigable Small World) indexing for sub-10ms vector cosine similarity queries.

```sql
-- 1. Enable pgvector extension
CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- 2. Users Table
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    phone_number VARCHAR(15) UNIQUE,
    preferred_language VARCHAR(10) DEFAULT 'hi',     -- en, hi, mr, bn, te, ta, hinglish
    preferred_class VARCHAR(5) DEFAULT '3A',        -- 1A, 2A, 3A, SL, CC, 2S
    is_senior_citizen BOOLEAN DEFAULT FALSE,
    berth_preference VARCHAR(20) DEFAULT 'LOWER',   -- LOWER, UPPER, SIDE_LOWER, NO_CHOICE
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 3. Chat Sessions Table
CREATE TABLE IF NOT EXISTS chat_sessions (
    id VARCHAR(64) PRIMARY KEY,                     -- e.g. "sess_89f72c01"
    user_id UUID REFERENCES users(id) ON DELETE SET NULL,
    active_language VARCHAR(10) DEFAULT 'en',
    current_intent VARCHAR(64),
    active_train_number VARCHAR(10),
    active_source_station VARCHAR(10),
    active_dest_station VARCHAR(10),
    active_journey_date DATE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 4. Chat Messages History Table
CREATE TABLE IF NOT EXISTS chat_messages (
    id BIGSERIAL PRIMARY KEY,
    session_id VARCHAR(64) REFERENCES chat_sessions(id) ON DELETE CASCADE,
    role VARCHAR(20) NOT NULL,                      -- user, assistant, system, tool
    content TEXT NOT NULL,
    tool_call_json JSONB,                           -- Raw tool call emitted by SLM
    tool_execution_result JSONB,                    -- Structured API data returned
    language VARCHAR(10),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_chat_messages_session ON chat_messages(session_id, created_at);

-- 5. LIVE RAG KNOWLEDGE BASE: Railway Policies & Circulars Table
CREATE TABLE IF NOT EXISTS railway_policy_vectors (
    id BIGSERIAL PRIMARY KEY,
    doc_source VARCHAR(100) NOT NULL,               -- e.g. "tatkal_policy.txt", "cancellation_policy.txt"
    policy_category VARCHAR(50) NOT NULL,          -- TATKAL, CANCELLATION, REFUND, QUOTA, RULES
    chunk_index INTEGER NOT NULL,
    chunk_content TEXT NOT NULL,                    -- The actual official policy text
    token_count INTEGER,
    embedding vector(384) NOT NULL,                 -- all-MiniLM-L6-v2 (384 dim) or vector(1024) for BGE-M3
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- High-speed HNSW Cosine Distance Index for pgvector
CREATE INDEX IF NOT EXISTS idx_policy_vectors_hnsw 
ON railway_policy_vectors 
USING hnsw (embedding vector_cosine_ops)
WITH (m = 16, ef_construction = 64);

-- 6. Semantic Episodic Memory: Past User Trips
CREATE TABLE IF NOT EXISTS user_trip_memories (
    id BIGSERIAL PRIMARY KEY,
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    train_number VARCHAR(10) NOT NULL,
    train_name VARCHAR(150),
    source_code VARCHAR(10) NOT NULL,
    dest_code VARCHAR(10) NOT NULL,
    travel_class VARCHAR(5),
    trip_summary TEXT NOT NULL,                     -- "Traveled from Mumbai to Delhi on 12951 Rajdhani in 3A"
    summary_vector vector(384) NOT NULL,            -- Embedded via all-MiniLM-L6-v2
    booked_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_user_trip_vector_hnsw 
ON user_trip_memories 
USING hnsw (summary_vector vector_cosine_ops);

-- 7. Production Audit & SLM Telemetry Table
CREATE TABLE IF NOT EXISTS agent_traces (
    id BIGSERIAL PRIMARY KEY,
    session_id VARCHAR(64) NOT NULL,
    user_query TEXT NOT NULL,
    detected_language VARCHAR(10),
    slm_raw_tokens TEXT NOT NULL,                   -- Raw generation output from model
    parsed_tool JSONB,                              -- Extracted JSON schema
    api_endpoint_called VARCHAR(150),
    cache_hit BOOLEAN DEFAULT FALSE,
    latency_ms INTEGER,
    status VARCHAR(20) DEFAULT 'SUCCESS',           -- SUCCESS, TOOL_ERROR, PARSE_ERROR
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_agent_traces_session ON agent_traces(session_id);
```

---

## ⚡ 3. Supabase RPC Function for Live Semantic Policy Search

To execute vector search with zero client-side overhead, create this stored procedure in Supabase SQL Editor:

```sql
CREATE OR REPLACE FUNCTION match_railway_policies (
    query_embedding vector(384),
    match_threshold float DEFAULT 0.65,
    match_count int DEFAULT 3,
    filter_category varchar DEFAULT NULL
)
RETURNS TABLE (
    id bigint,
    doc_source varchar,
    policy_category varchar,
    chunk_content text,
    similarity float
)
LANGUAGE plpgsql
AS $$
BEGIN
    RETURN QUERY
    SELECT
        rpv.id,
        rpv.doc_source,
        rpv.policy_category,
        rpv.chunk_content,
        1 - (rpv.embedding <=> query_embedding) AS similarity
    FROM railway_policy_vectors rpv
    WHERE 
        (filter_category IS NULL OR rpv.policy_category = filter_category)
        AND (1 - (rpv.embedding <=> query_embedding)) > match_threshold
    ORDER BY rpv.embedding <=> query_embedding
    LIMIT match_count;
END;
$$;
```

---

## 🚀 4. Live RAG Document Ingestion Pipeline (`db/ingest_policies.py`)

This automated script ingests all official railway circulars from `slm/datasets/rag_docs/`, splits them into semantically coherent chunks, computes 384-dimensional dense vectors using `sentence-transformers/all-MiniLM-L6-v2`, and upserts them directly into Supabase PostgreSQL.

```python
"""
🚆 IRCTC Live Policy RAG Ingestion Pipeline
===========================================
Reads official policy documents, creates embeddings, and writes to Supabase pgvector.
"""

import os
import glob
from sentence_transformers import SentenceTransformer
import psycopg2
from psycopg2.extras import execute_values
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"
DOCS_DIR = os.path.join(os.path.dirname(__file__), "..", "slm", "datasets", "rag_docs")

CATEGORY_MAP = {
    "tatkal_policy.txt": "TATKAL",
    "cancellation_policy.txt": "CANCELLATION",
    "refund_policy.txt": "REFUND",
    "booking_faqs.txt": "FAQS",
    "quota_guide.txt": "QUOTA",
    "seat_classes_guide.txt": "CLASSES",
    "senior_citizen_policy.txt": "CONCESSIONS",
    "chart_preparation.txt": "CHART_PREP",
    "station_facilities.txt": "FACILITIES",
    "special_trains.txt": "SPECIAL_TRAINS",
}

def chunk_text(text: str, chunk_size: int = 400, overlap: int = 80) -> list:
    """Chunks policy documents while preserving sentence boundaries."""
    paragraphs = text.split("\n\n")
    chunks = []
    current_chunk = ""
    for para in paragraphs:
        para = para.strip()
        if not para:
            continue
        if len(current_chunk) + len(para) <= chunk_size:
            current_chunk += " " + para
        else:
            if current_chunk:
                chunks.append(current_chunk.strip())
            current_chunk = para
    if current_chunk:
        chunks.append(current_chunk.strip())
    return chunks

def main():
    print(f"Loading embedding model: {EMBEDDING_MODEL_NAME}...")
    model = SentenceTransformer(EMBEDDING_MODEL_NAME)
    
    txt_files = glob.glob(os.path.join(DOCS_DIR, "*.txt"))
    if not txt_files:
        raise FileNotFoundError(f"No policy documents found in {DOCS_DIR}")

    print(f"Found {len(txt_files)} official policy documents.")
    
    records_to_insert = []
    for file_path in txt_files:
        filename = os.path.basename(file_path)
        category = CATEGORY_MAP.get(filename, "GENERAL")
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
        
        chunks = chunk_text(content)
        print(f"📄 {filename} -> {len(chunks)} chunks")
        
        embeddings = model.encode(chunks, show_progress_bar=False, normalize_embeddings=True)
        
        for idx, (chunk, emb) in enumerate(zip(chunks, embeddings)):
            records_to_insert.append((
                filename,
                category,
                idx,
                chunk,
                len(chunk.split()),
                emb.tolist()
            ))

    print(f"\nConnecting to Supabase PostgreSQL at:\n{DATABASE_URL[:40]}...")
    conn = psycopg2.connect(DATABASE_URL)
    cur = conn.cursor()

    # Clear existing vectors
    cur.execute("TRUNCATE TABLE railway_policy_vectors RESTART IDENTITY;")
    
    # Bulk insert
    insert_sql = """
        INSERT INTO railway_policy_vectors 
        (doc_source, policy_category, chunk_index, chunk_content, token_count, embedding)
        VALUES %s
    """
    execute_values(cur, insert_sql, records_to_insert)
    conn.commit()
    cur.close()
    conn.close()
    
    print(f"✅ Successfully ingested {len(records_to_insert)} policy vector chunks into Supabase!")

if __name__ == "__main__":
    main()
```

---

## ⚡ 5. Upstash Redis Caching & Memory Key Specification

Every key format in Upstash Redis is tuned with explicit TTL policies to guarantee live fresh data while maximizing response speed:

| Key Pattern | Redis Type | TTL | Purpose |
|---|---|---|---|
| `session:{session_id}:state` | Hash (`HSET`) | **30 mins** (Sliding) | Active user journey state (origin, destination, date, selected train). |
| `session:{session_id}:history` | List (`LPUSH`) | **30 mins** (Sliding) | Last 6 turns in ChatML format for prompt context injection. |
| `cache:live:{train_no}:{date}` | String (JSON) | **60 seconds** | Live train GPS location & current delay from RailRadar API. |
| `cache:sched:{train_no}` | String (JSON) | **24 hours** | Train timetable halt schedule (stations, arrival, departure). |
| `cache:search:{src}:{dst}:{date}` | String (JSON) | **10 minutes** | List of trains operating between two stations on a date. |
| `cache:policy:{md5_query}` | String (JSON) | **7 days** | RAG semantic policy answers for frequently asked questions. |
| `ratelimit:{client_ip}` | String (Integer) | **60 seconds** | Sliding-window request counter (limit: 60 requests/min). |

---

## 📋 6. Setup & Verification Steps

1. **Create Supabase Account:**
   - Sign up at [supabase.com](https://supabase.com).
   - Create a free project (Region: `ap-south-1` AWS Mumbai).
   - Open **SQL Editor** and paste the entire DDL from Section 2.
   - Paste the RPC function from Section 3.
2. **Create Upstash Redis Database:**
   - Sign up at [upstash.com](https://upstash.com).
   - Create a free database (Region: `ap-south-1` Mumbai).
   - Copy the `rediss://...` connection string.
3. **Run Policy Ingestion:**
   - Place credentials into `.env`:
     ```env
     DATABASE_URL=postgresql://postgres.[REF]:[PASS]@aws-0-ap-south-1.pooler.supabase.com:6543/postgres
     REDIS_URL=rediss://default:[TOKEN]@[ENDPOINT].upstash.io:6379
     ```
   - Execute:
     ```bash
     pip install sentence-transformers psycopg2-binary python-dotenv
     python db/ingest_policies.py
     ```
4. **Test Vector Similarity:**
   Run a test query in Supabase SQL editor:
   ```sql
   SELECT doc_source, policy_category, chunk_content 
   FROM railway_policy_vectors 
   LIMIT 3;
   ```
