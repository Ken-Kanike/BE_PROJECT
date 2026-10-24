# 🗄️ IRCTC-Query Database & Vector RAG Engine
## Supabase PostgreSQL 16 + pgvector + Embedded Local Vector Store + Upstash Redis

> **STATUS:** **100% Ingested & Verified**  
> **KNOWLEDGE BASE:** 95 official semantic chunks embedded with `all-MiniLM-L6-v2` (384-dim).  
> **STORAGE:** Dual hybrid architecture (Cloud Supabase Postgres or local SQLite).

---

## 📌 1. Architecture Overview

To provide fast, accurate answers without hallucinations, the database layer operates across:
1. **Relational Memory Store:** Manages user sessions, conversation messages, and execution traces.
2. **Dense Vector Knowledge Base (RAG):** Ingests official Indian Railways circulars (Tatkal booking windows, cancellation refund slabs, TDR filing, concessions, quotas).
3. **Multi-Tier Caching:** Upstash Redis with in-memory TTL caching for sub-15ms latency.

---

## 🗂️ 2. Database Artifacts

```
db/
├── __init__.py                        ← Python package export (db_manager)
├── database.py                        ← Unified Database Manager (Supabase + SQLite)
├── ingest_policies.py                 ← Automated vector chunking & embedding pipeline
├── policy_vectors.json                ← 95 pre-computed dense embeddings (384-dim)
├── schema.sql                         ← PostgreSQL 16 + pgvector DDL schema
├── seed_data.sql                      ← Stations & flagship trains seed data
├── docker-compose.yml                 ← Local database & redis container config
├── README.md                          ← THIS FILE
└── BUILD_PLAN.md                      ← Engineering blueprint
```

---

## 📚 3. Policy Knowledge Ingestion (`db/ingest_policies.py`)

The ingestion pipeline reads all official circulars in `slm/datasets/rag_docs/`:
- `tatkal_policy.txt`: Tatkal booking windows (10:00 AM AC, 11:00 AM Non-AC), non-refundable rules.
- `cancellation_policy.txt`: Refund slabs based on cancellation time before departure.
- `refund_policy.txt`: TDR filing guidelines and refund percentages.
- `booking_faqs.txt`: General IRCTC e-ticketing rules.
- `chart_preparation.txt`: First chart (4h prior) and second chart (30m prior) rules.
- `pnr_guide.txt`: RAC and Waitlist berth allocations.
- `quota_guide.txt`: Ladies (LD), Senior Citizen (SS), Defence (DF) quotas.
- `seat_classes_guide.txt`: 1A, 2A, 3A, 3E, SL, CC, EC, 2S definitions.
- `senior_citizen_policy.txt`: Concession eligibility rules.
- `special_trains.txt`: Vande Bharat and Tejas special policies.
- `station_facilities.txt`: Cloak rooms, waiting rooms, executive lounges.

### Re-Running Ingestion
```bash
python db/ingest_policies.py
```
This generates `db/policy_vectors.json` and syncs with Supabase if `DATABASE_URL` is set in `.env`.

---

## ⚡ 4. Unified Database Manager (`db/database.py`)

Provides seamless access to:
- `db_manager.create_or_get_session(session_id, language)`
- `db_manager.log_message(session_id, role, content, ...)`
- `db_manager.get_session_history(session_id, limit=6)`
- `db_manager.log_agent_trace(session_id, user_query, detected_language, slm_raw_tokens, parsed_tool, agent_called, ...)`
- `db_manager.get_recent_traces(limit=15)`
