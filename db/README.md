# 🗄️ IRCTC-Query Database Architecture & Setup Guide

This document specifies the complete database architecture for the **IRCTC-Query** system:
1. **Relational Database**: PostgreSQL 16 (Sessions, Messages, Users, Search History, Mock Bookings, Stations, Trains)
2. **In-Memory Cache & Session Store**: Redis 7.2 (Real-time token caching, RailRadar API response caching, rate limiting)
3. **Vector Database**: Qdrant (Semantic search & RAG over railway policy documents, Tatkal rules, cancellation FAQs)

---

## 🏗️ High-Level Storage Architecture

```
                               ┌────────────────────────────────┐
                               │       FastAPI Application      │
                               └───────┬──────────┬───────────┬─┘
                                       │          │           │
                     Read/Write Models │          │ Realtime  │ Dense Embeddings
                                       │          │ Cache     │ (Cosine Distance)
                                       ▼          ▼           ▼
                      ┌──────────────────┐  ┌───────────┐  ┌───────────────┐
                      │  PostgreSQL 16   │  │ Redis 7.2 │  │    Qdrant     │
                      │ Relational Store │  │ Session & │  │ Vector Search │
                      │  (ACID Engine)   │  │ API Cache │  │ (RAG Policies)│
                      └──────────────────┘  └───────────┘  └───────────────┘
```

---

## 🚀 Quick Start with Docker Compose

To start the entire database infrastructure with a single command:

```bash
cd db
docker compose up -d
```

Verify that all services are healthy:
```bash
docker compose ps
```

| Service | Port | Default Credentials | Purpose |
|---|---|---|---|
| **PostgreSQL** | `5432` | User: `irctc_user`, Pass: `irctc_password`, DB: `irctc_query_db` | Relational Core |
| **Redis** | `6379` | No password (dev), DB: `0` | Caching & Sessions |
| **Qdrant** | `6333` | REST: `6333`, gRPC: `6334` | Vector Database |
| **Adminer (Optional)** | `8080` | Web UI for PostgreSQL | DB Inspection |

---

## 📊 Relational Database Schema (PostgreSQL)

### Entity Relationship Diagram (ERD)

```mermaid
erDiagram
    USERS ||--o{ CONVERSATION_SESSIONS : owns
    CONVERSATION_SESSIONS ||--|{ CONVERSATION_MESSAGES : contains
    CONVERSATION_SESSIONS ||--o{ SEARCH_HISTORY : records
    CONVERSATION_SESSIONS ||--o{ MOCK_BOOKINGS : creates
    TRAINS ||--o{ TRAIN_SCHEDULES : has
    STATIONS ||--o{ TRAIN_SCHEDULES : visits
    CONVERSATION_MESSAGES ||--o{ MESSAGE_FEEDBACK : receives

    USERS {
        uuid id PK
        string email UK
        string phone
        string preferred_language
        timestamp created_at
    }

    CONVERSATION_SESSIONS {
        string session_id PK
        uuid user_id FK
        string language
        string device_info
        timestamp created_at
        timestamp last_active_at
    }

    CONVERSATION_MESSAGES {
        bigserial id PK
        string session_id FK
        string role
        text content
        string intent
        jsonb entities
        string tool_called
        jsonb tool_input
        jsonb tool_output
        int latency_ms
        timestamp created_at
    }

    MOCK_BOOKINGS {
        string booking_id PK
        string session_id FK
        string train_number
        string source_code
        string destination_code
        date journey_date
        string travel_class
        int passengers
        string mock_pnr UK
        string status
        boolean is_mock
        timestamp created_at
    }
```

---

## 🗃️ Complete Table Specifications

### 1. `users`
Optional registered users or anonymous identity linkage.
```sql
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE,
    phone VARCHAR(20),
    preferred_language VARCHAR(10) DEFAULT 'en',  -- en, hi, mr, bn, te, ta
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);
```

### 2. `conversation_sessions`
Tracks active and historical user sessions.
```sql
CREATE TABLE conversation_sessions (
    session_id VARCHAR(64) PRIMARY KEY,
    user_id UUID REFERENCES users(id) ON DELETE SET NULL,
    language VARCHAR(10) DEFAULT 'en',
    client_ip VARCHAR(45),
    user_agent TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    last_active_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_sessions_user_id ON conversation_sessions(user_id);
CREATE INDEX idx_sessions_last_active ON conversation_sessions(last_active_at DESC);
```

### 3. `conversation_messages`
Stores all multi-turn dialogue between users and the AI assistant.
```sql
CREATE TABLE conversation_messages (
    id BIGSERIAL PRIMARY KEY,
    session_id VARCHAR(64) NOT NULL REFERENCES conversation_sessions(session_id) ON DELETE CASCADE,
    role VARCHAR(20) NOT NULL CHECK (role IN ('system', 'user', 'assistant', 'tool')),
    content TEXT NOT NULL,
    intent VARCHAR(64),                        -- e.g. SEARCH_TRAINS, PNR_STATUS
    entities JSONB DEFAULT '{}'::jsonb,        -- extracted slots: {source, destination, date}
    tool_called VARCHAR(64),                   -- e.g. search_trains, get_running_status
    tool_input JSONB,                          -- parameters sent to API
    tool_output JSONB,                         -- response from RailRadar / internal DB
    latency_ms INTEGER,                        -- generation latency in milliseconds
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_messages_session_id ON conversation_messages(session_id);
CREATE INDEX idx_messages_intent ON conversation_messages(intent);
CREATE INDEX idx_messages_created_at ON conversation_messages(created_at DESC);
```

### 4. `mock_bookings`
Stores simulated bookings generated by user demo flows (with disclaimer).
```sql
CREATE TABLE mock_bookings (
    booking_id VARCHAR(32) PRIMARY KEY,
    session_id VARCHAR(64) REFERENCES conversation_sessions(session_id) ON DELETE CASCADE,
    user_id UUID REFERENCES users(id) ON DELETE SET NULL,
    train_number VARCHAR(10) NOT NULL,
    train_name VARCHAR(150),
    source_code VARCHAR(10) NOT NULL,
    destination_code VARCHAR(10) NOT NULL,
    journey_date DATE NOT NULL,
    travel_class VARCHAR(5) NOT NULL,          -- 1A, 2A, 3A, SL, CC, 2S
    quota VARCHAR(10) DEFAULT 'GN',            -- GN, TQ, PT, LD
    passengers INTEGER NOT NULL CHECK (passengers BETWEEN 1 AND 6),
    passenger_details JSONB NOT NULL DEFAULT '[]'::jsonb,
    mock_pnr VARCHAR(12) NOT NULL UNIQUE,
    status VARCHAR(20) DEFAULT 'CONFIRMED',    -- CONFIRMED, CANCELLED
    fare_paid NUMERIC(10, 2) NOT NULL DEFAULT 0.00,
    is_mock BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_mock_bookings_pnr ON mock_bookings(mock_pnr);
CREATE INDEX idx_mock_bookings_session ON mock_bookings(session_id);
```

### 5. `stations`
Master station lookup table with multilingual names and geolocation.
```sql
CREATE TABLE stations (
    code VARCHAR(10) PRIMARY KEY,              -- MMCT, NDLS, HWH
    name_en VARCHAR(150) NOT NULL,
    name_hi VARCHAR(150),
    name_mr VARCHAR(150),
    name_bn VARCHAR(150),
    name_te VARCHAR(150),
    name_ta VARCHAR(150),
    city VARCHAR(100),
    state VARCHAR(100),
    zone VARCHAR(10),                          -- CR, WR, NR, ER, SR, SCR
    latitude NUMERIC(9, 6),
    longitude NUMERIC(9, 6),
    is_major BOOLEAN DEFAULT FALSE,
    aliases TEXT[] DEFAULT ARRAY[]::TEXT[],
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_stations_name_en ON stations(name_en);
CREATE INDEX idx_stations_city ON stations(city);
CREATE INDEX idx_stations_is_major ON stations(is_major) WHERE is_major = TRUE;
```

### 6. `trains`
Master trains repository.
```sql
CREATE TABLE trains (
    number VARCHAR(10) PRIMARY KEY,            -- 12951, 12301
    name VARCHAR(150) NOT NULL,
    type VARCHAR(50),                          -- Rajdhani, Shatabdi, Superfast, Mail/Express
    source_code VARCHAR(10) REFERENCES stations(code),
    destination_code VARCHAR(10) REFERENCES stations(code),
    departure_time TIME NOT NULL,
    arrival_time TIME NOT NULL,
    duration_minutes INTEGER,
    distance_km NUMERIC(7, 2),
    running_days BOOLEAN[] DEFAULT '{true,true,true,true,true,true,true}', -- Sun..Sat
    classes_available VARCHAR(5)[] DEFAULT ARRAY['SL','3A','2A','1A']::VARCHAR(5)[],
    is_active BOOLEAN DEFAULT TRUE
);

CREATE INDEX idx_trains_src_dst ON trains(source_code, destination_code);
CREATE INDEX idx_trains_name ON trains(name);
```

### 7. `search_history`
Aggregates search queries for autocomplete and analytics.
```sql
CREATE TABLE search_history (
    id BIGSERIAL PRIMARY KEY,
    session_id VARCHAR(64) REFERENCES conversation_sessions(session_id) ON DELETE SET NULL,
    source_station VARCHAR(10) NOT NULL,
    destination_station VARCHAR(10) NOT NULL,
    journey_date DATE,
    travel_class VARCHAR(5),
    language VARCHAR(10) DEFAULT 'en',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_search_history_pair ON search_history(source_station, destination_station);
CREATE INDEX idx_search_history_date ON search_history(created_at DESC);
```

### 8. `message_feedback`
User feedback for evaluating model accuracy in production.
```sql
CREATE TABLE message_feedback (
    id BIGSERIAL PRIMARY KEY,
    message_id BIGINT REFERENCES conversation_messages(id) ON DELETE CASCADE,
    rating INTEGER CHECK (rating IN (1, -1)),   -- 1 = thumbs up, -1 = thumbs down
    category VARCHAR(50),                      -- incorrect_tool, wrong_language, hallucination
    comment TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);
```

---

## ⚡ Redis Key-Value & Caching Strategy

Redis is used to prevent redundant calls to the external RailRadar API and ensure sub-10ms response times for common queries.

| Key Pattern | Data Type | TTL | Purpose |
|---|---|---|---|
| `session:{session_id}:meta` | Hash | 30 mins | Stores active session language, state, last query |
| `session:{session_id}:context` | List (JSON) | 30 mins | Rolling last 5 turns of conversation for SLM context |
| `cache:train:schedule:{number}` | String (JSON) | 24 hours | Train schedule & route stations |
| `cache:train:live:{number}:{date}` | String (JSON) | 60 seconds | Live running location and delay |
| `cache:search:{src}:{dst}:{date}` | String (JSON) | 10 minutes | Train search results between station pair |
| `cache:fare:{number}:{src}:{dst}:{class}` | String (JSON) | 12 hours | Calculated fare |
| `ratelimit:{client_ip}` | Int | 60 seconds | Sliding window rate limiting (e.g. max 60 req/min) |

---

## 🔍 Qdrant Vector DB Collection Schema

Qdrant stores embedded chunks of Indian Railways policy manuals, Tatkal reservation rules, cancellation fees, and refund instructions.

### Collection Configuration
```json
{
  "collection_name": "irctc_policy_docs",
  "vectors": {
    "size": 384,
    "distance": "Cosine"
  },
  "optimizers_config": {
    "default_segment_number": 2
  }
}
```

### Vector Payload Schema
```json
{
  "id": "uuid-v4",
  "vector": [0.0124, -0.0452, "... 384 dimensions from all-MiniLM-L6-v2 ..."],
  "payload": {
    "doc_id": "tatkal_rules_2026",
    "category": "TATKAL_RESERVATION",
    "title": "Tatkal Scheme Rules and Timings",
    "chunk_index": 2,
    "content": "Tatkal booking opens at 10:00 AM for AC classes and 11:00 AM for Non-AC classes on the previous day of journey from train originating station.",
    "language": "en",
    "source_url": "https://www.irctc.co.in/eticketing/tatkalRules.jsf",
    "last_updated": "2026-01-15"
  }
}
```

---

## 🛠️ Maintenance & Migration Commands

### Running Alembic Migrations
```bash
# In backend directory
alembic init alembic
alembic revision --autogenerate -m "Initial schema"
alembic upgrade head
```

### Direct Database Seeding
```bash
# Seed master stations and trains
psql -h localhost -U irctc_user -d irctc_query_db -f db/schema.sql
psql -h localhost -U irctc_user -d irctc_query_db -f db/seed_data.sql
```

### Database Backup & Restore
```bash
# Backup
docker exec -t irctc-postgres pg_dump -U irctc_user irctc_query_db > db/backup_$(date +%Y%m%d).sql

# Restore
cat db/backup_20261002.sql | docker exec -i irctc-postgres psql -U irctc_user -d irctc_query_db
```
