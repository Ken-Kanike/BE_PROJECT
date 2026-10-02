# 🖥️ IRCTC-Query Backend — Complete Build Guide
## Your Job: Build the FastAPI Server + All Services

> **READ THIS ENTIRE FILE BEFORE WRITING ANY CODE.**
> This file tells you every API endpoint, every service, every database, every config, and every integration needed. Build exactly this.

---

## 📌 What You're Building

A **FastAPI (Python) backend** that:
1. Receives chat/query requests from the frontend
2. Calls the trained SLM model to parse intent + generate tool call JSON
3. Routes tool calls to the correct service (RailRadar API, PostgreSQL, Qdrant RAG)
4. Verifies responses (prevents hallucination)
5. Returns multilingual responses back to the frontend
6. Manages sessions with Redis
7. Caches API responses to reduce RailRadar API quota usage

---

## 🗂️ Folder Structure

```
backend/
├── README.md                       ← THIS FILE
├── requirements.txt
├── .env                            ← API keys, DB credentials (never commit)
├── .env.example                    ← Template for .env
├── docker-compose.yml              ← Spin up PostgreSQL + Redis + Qdrant
│
├── app/
│   ├── main.py                     ← FastAPI app entry point
│   ├── config.py                   ← Load settings from .env
│   ├── dependencies.py             ← Shared DB/Redis/Qdrant instances
│   │
│   ├── api/
│   │   ├── __init__.py
│   │   ├── chat.py                 ← POST /api/chat (main endpoint)
│   │   ├── search.py               ← GET  /api/search/trains
│   │   ├── train.py                ← GET  /api/train/{number}/status|schedule|fare|seats
│   │   ├── station.py              ← GET  /api/station/{code}/info|live
│   │   ├── pnr.py                  ← GET  /api/pnr/{pnr}
│   │   ├── rag.py                  ← POST /api/rag/query
│   │   ├── booking.py              ← POST /api/booking (mock)
│   │   └── health.py               ← GET  /api/health
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   ├── slm_service.py          ← Load SLM model, run inference
│   │   ├── tool_router.py          ← Route SLM tool-call JSON → service
│   │   ├── railradar_service.py    ← All RailRadar API calls
│   │   ├── railway_db_service.py   ← PostgreSQL queries
│   │   ├── rag_service.py          ← Qdrant vector search + retrieval
│   │   ├── session_service.py      ← Redis session/conversation management
│   │   ├── verification_service.py ← Validate API responses before returning
│   │   └── language_service.py     ← Language detection + transliteration
│   │
│   ├── models/
│   │   ├── __init__.py
│   │   ├── db_models.py            ← SQLAlchemy ORM models
│   │   └── schemas.py              ← Pydantic request/response schemas
│   │
│   ├── db/
│   │   ├── database.py             ← SQLAlchemy engine + session
│   │   ├── migrations/             ← Alembic migration files
│   │   └── seed.py                 ← Seed PostgreSQL from cleaned CSV
│   │
│   └── rag/
│       ├── ingest.py               ← Load docs → chunk → embed → Qdrant
│       └── railway_docs/           ← Railway policy PDFs/text files
│
├── tests/
│   ├── test_api.py
│   ├── test_railradar.py
│   └── test_rag.py
│
└── scripts/
    ├── setup_db.py                 ← Run migrations + seed data
    └── ingest_rag.py               ← Load railway docs into Qdrant
```

---

## 🔧 Requirements

### `requirements.txt`

```
fastapi>=0.111.0
uvicorn[standard]>=0.29.0
pydantic>=2.7.0
pydantic-settings>=2.3.0

# Database
sqlalchemy>=2.0.0
asyncpg>=0.29.0
alembic>=1.13.0

# Redis
redis>=5.0.0
aioredis>=2.0.0

# Vector DB
qdrant-client>=1.9.0

# HTTP client (for RailRadar API)
httpx>=0.27.0
aiohttp>=3.9.0

# AI/ML
torch>=2.1.0
sentencepiece>=0.2.0
transformers>=4.40.0

# Text processing
langdetect>=1.0.9
python-dotenv>=1.0.0

# Embedding model (for RAG)
sentence-transformers>=3.0.0

# PDF processing (for RAG doc ingestion)
pypdf>=4.0.0
python-docx>=1.1.0

# Utils
pandas>=2.0.0
python-multipart>=0.0.9
```

---

## ⚙️ Configuration

### `.env.example`

```env
# ─── Application ─────────────────────────────────────────
APP_NAME=IRCTC-Query Backend
APP_ENV=development
DEBUG=true
PORT=8000
SECRET_KEY=change_this_to_random_secret_key_in_production

# ─── PostgreSQL ───────────────────────────────────────────
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=irctc_query_db
POSTGRES_USER=irctc_user
POSTGRES_PASSWORD=irctc_password
DATABASE_URL=postgresql+asyncpg://irctc_user:irctc_password@localhost:5432/irctc_query_db

# ─── Redis ────────────────────────────────────────────────
REDIS_URL=redis://localhost:6379/0
SESSION_TTL_SECONDS=1800
CACHE_TTL_SECONDS=300

# ─── Qdrant ───────────────────────────────────────────────
QDRANT_HOST=localhost
QDRANT_PORT=6333
QDRANT_COLLECTION=railway_docs

# ─── RailRadar API ────────────────────────────────────────
RAIL_RADAR_API_KEY=your_key_here
RAIL_RADAR_BASE_URL=https://api.railradar.in/v1

# ─── SLM Model ────────────────────────────────────────────
SLM_MODEL_PATH=../slm/outputs/final_model/model.pt
SLM_TOKENIZER_PATH=../slm/tokenizer/tokenizer_model/irctc_tokenizer.model
SLM_USE_LORA=false
SLM_LORA_PATH=../slm/outputs/lora_irctc

# ─── Embedding Model (for RAG) ────────────────────────────
EMBEDDING_MODEL=sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2
EMBEDDING_DIM=384
```

---

## 🐳 Docker Compose (Databases)

### `docker-compose.yml`

```yaml
version: "3.9"

services:
  postgres:
    image: postgres:15-alpine
    container_name: irctc_postgres
    environment:
      POSTGRES_DB: irctc_query_db
      POSTGRES_USER: irctc_user
      POSTGRES_PASSWORD: irctc_password
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U irctc_user -d irctc_query_db"]
      interval: 10s
      timeout: 5s
      retries: 5

  redis:
    image: redis:7-alpine
    container_name: irctc_redis
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    command: redis-server --appendonly yes
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5

  qdrant:
    image: qdrant/qdrant:latest
    container_name: irctc_qdrant
    ports:
      - "6333:6333"
      - "6334:6334"
    volumes:
      - qdrant_data:/qdrant/storage
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:6333/health"]
      interval: 10s
      timeout: 5s
      retries: 5

volumes:
  postgres_data:
  redis_data:
  qdrant_data:
```

**Start all databases:**
```bash
docker-compose up -d
```

---

## 🗄️ Database Schema (PostgreSQL)

### `app/models/db_models.py`

```python
from sqlalchemy import Column, String, Integer, Float, Time, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()

class Train(Base):
    __tablename__ = "trains"
    train_number   = Column(String(10), primary_key=True)
    train_name     = Column(String(200), nullable=False)
    source_code    = Column(String(10), ForeignKey("stations.station_code"))
    destination_code = Column(String(10), ForeignKey("stations.station_code"))
    train_type     = Column(String(50))   # EXP, SUF, RAJ, SHT, etc.
    running_days   = Column(String(20))   # e.g. "SMTWTFS" bitmask
    created_at     = Column(DateTime, default=datetime.utcnow)
    stops          = relationship("TrainStop", back_populates="train")

class Station(Base):
    __tablename__ = "stations"
    station_code  = Column(String(10), primary_key=True)
    station_name  = Column(String(200), nullable=False)
    city          = Column(String(100))
    state         = Column(String(100))
    zone          = Column(String(20))   # WR, CR, NR, etc.
    latitude      = Column(Float)
    longitude     = Column(Float)
    is_major      = Column(Boolean, default=False)

class TrainStop(Base):
    __tablename__ = "train_stops"
    id            = Column(Integer, primary_key=True, autoincrement=True)
    train_number  = Column(String(10), ForeignKey("trains.train_number"), nullable=False)
    station_code  = Column(String(10), ForeignKey("stations.station_code"), nullable=False)
    stop_sequence = Column(Integer, nullable=False)
    arrival       = Column(String(5))   # "HH:MM"
    departure     = Column(String(5))   # "HH:MM"
    distance_km   = Column(Float)
    halt_minutes  = Column(Integer, default=2)
    train         = relationship("Train", back_populates="stops")

class ConversationSession(Base):
    __tablename__ = "conversation_sessions"
    session_id    = Column(String(64), primary_key=True)
    user_id       = Column(String(64))
    language      = Column(String(5), default="en")
    created_at    = Column(DateTime, default=datetime.utcnow)
    updated_at    = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    messages      = relationship("ConversationMessage", back_populates="session")

class ConversationMessage(Base):
    __tablename__ = "conversation_messages"
    id            = Column(Integer, primary_key=True, autoincrement=True)
    session_id    = Column(String(64), ForeignKey("conversation_sessions.session_id"))
    role          = Column(String(20))   # "user" | "assistant"
    content       = Column(Text)
    intent        = Column(String(50))
    tool_called   = Column(String(50))
    created_at    = Column(DateTime, default=datetime.utcnow)
    session       = relationship("ConversationSession", back_populates="messages")

class MockBooking(Base):
    """Simulated booking for demo purposes."""
    __tablename__ = "mock_bookings"
    booking_id    = Column(String(20), primary_key=True)
    session_id    = Column(String(64))
    train_number  = Column(String(10))
    source_code   = Column(String(10))
    destination_code = Column(String(10))
    journey_date  = Column(String(20))
    travel_class  = Column(String(5))
    passengers    = Column(Integer, default=1)
    mock_pnr      = Column(String(15))
    status        = Column(String(20), default="CONFIRMED")  # Always CONFIRMED in demo
    is_mock       = Column(Boolean, default=True)
    created_at    = Column(DateTime, default=datetime.utcnow)
```

---

## 📡 API Endpoints

### All Endpoints Overview

| Method | Path | Description | Auth Required |
|---|---|---|---|
| `POST` | `/api/chat` | Main chat endpoint | No |
| `GET` | `/api/search/trains` | Search trains between stations | No |
| `GET` | `/api/train/{number}` | Train schedule/timetable | No |
| `GET` | `/api/train/{number}/live` | Live running status | No |
| `GET` | `/api/train/{number}/fare` | Fare between stations | No |
| `GET` | `/api/train/{number}/seats` | Seat availability | No |
| `GET` | `/api/station/{code}` | Station information | No |
| `GET` | `/api/station/{code}/live` | Station live board | No |
| `GET` | `/api/pnr/{pnr}` | PNR status | No |
| `POST` | `/api/rag/query` | Query railway knowledge base | No |
| `POST` | `/api/booking` | Mock booking (demo) | Session |
| `GET` | `/api/health` | Health check | No |
| `GET` | `/api/lookup/stations` | Station autocomplete | No |
| `GET` | `/api/lookup/trains` | Train autocomplete | No |

---

### `app/main.py`

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import uvicorn

from app.api import chat, search, train, station, pnr, rag, booking, health
from app.config import settings
from app.db.database import create_all_tables

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events."""
    print("🚀 Starting IRCTC-Query Backend...")
    await create_all_tables()
    yield
    print("🛑 Shutting down...")

app = FastAPI(
    title="IRCTC-Query API",
    description="Multilingual Indian Railway AI Assistant Backend",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS - allow frontend on port 3000
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(health.router, prefix="/api")
app.include_router(chat.router, prefix="/api")
app.include_router(search.router, prefix="/api")
app.include_router(train.router, prefix="/api")
app.include_router(station.router, prefix="/api")
app.include_router(pnr.router, prefix="/api")
app.include_router(rag.router, prefix="/api")
app.include_router(booking.router, prefix="/api")

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
```

---

### `app/api/chat.py` — Main Chat Endpoint

```python
"""
POST /api/chat
The main endpoint. Takes a user message, runs it through:
  1. Language detection
  2. SLM (intent + tool call generation)
  3. Tool Router (calls appropriate service)
  4. Verification
  5. Response generation
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional
import json

from app.services.slm_service import SLMService
from app.services.tool_router import ToolRouter
from app.services.session_service import SessionService
from app.services.language_service import LanguageService
from app.services.verification_service import VerificationService

router = APIRouter()

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None
    language_hint: Optional[str] = None   # "en", "hi", "mr", "bn", "te", "ta"

class ChatResponse(BaseModel):
    response: str
    session_id: str
    detected_language: str
    intent: Optional[str] = None
    tool_called: Optional[str] = None
    source: str   # "slm" | "api" | "rag" | "db" | "mock"
    is_mock: bool = False

@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Main conversational endpoint."""
    # 1. Language detection
    lang = LanguageService.detect(request.message) or request.language_hint or "en"
    
    # 2. Get/create session
    session_id = request.session_id or SessionService.create_session(lang)
    history = SessionService.get_history(session_id)
    
    # 3. Run SLM inference: get intent + tool call JSON
    slm_output = SLMService.infer(request.message, history=history, lang=lang)
    
    # 4. Parse SLM output
    intent = slm_output.get("intent")
    tool_call = slm_output.get("tool_call")  # dict: {"tool": "...", "arguments": {...}}
    
    # 5. Route tool call to appropriate service
    tool_result = None
    tool_name = None
    source = "slm"
    
    if tool_call:
        tool_name = tool_call.get("tool")
        args = tool_call.get("arguments", {})
        try:
            tool_result = await ToolRouter.execute(tool_name, args)
            source = "api" if "live" in tool_name else "db"
        except Exception as e:
            tool_result = {"error": str(e)}
    
    # 6. Check RAG for policy questions
    rag_context = None
    if intent in ["CANCELLATION_INFO", "TATKAL_INFO", "QUOTA_INFO", "REFUND_INFO"]:
        rag_context = await RagService.query(request.message)
        source = "rag"
    
    # 7. Generate final response
    response_text = SLMService.generate_response(
        query=request.message,
        intent=intent,
        tool_result=tool_result,
        rag_context=rag_context,
        lang=lang,
    )
    
    # 8. Verify response (no hallucinated facts)
    verified_response = VerificationService.verify(response_text, tool_result)
    
    # 9. Save to session
    SessionService.append(session_id, "user", request.message)
    SessionService.append(session_id, "assistant", verified_response)
    
    return ChatResponse(
        response=verified_response,
        session_id=session_id,
        detected_language=lang,
        intent=intent,
        tool_called=tool_name,
        source=source,
        is_mock=False,
    )
```

---

### `app/services/railradar_service.py` — RailRadar API Integration

```python
"""
All RailRadar API calls.
Base URL: https://api.railradar.in/v1
Auth: Authorization: Bearer {API_KEY}

All results are cached in Redis for 5 minutes to save API quota.
"""

import httpx
from app.config import settings
from app.services.session_service import cache_get, cache_set
import json

BASE_URL = settings.RAIL_RADAR_BASE_URL
HEADERS  = {
    "Authorization": f"Bearer {settings.RAIL_RADAR_API_KEY}",
    "Content-Type": "application/json",
}
CACHE_TTL = 300   # 5 minutes

async def _get(path: str, params: dict = None) -> dict:
    """Make GET request with caching."""
    cache_key = f"rr:{path}:{json.dumps(params or {}, sort_keys=True)}"
    
    # Check cache first
    cached = await cache_get(cache_key)
    if cached:
        return cached
    
    # Make request with retry logic
    for attempt in range(3):
        try:
            async with httpx.AsyncClient(timeout=15) as client:
                resp = await client.get(f"{BASE_URL}{path}", headers=HEADERS, params=params)
            if resp.status_code == 429:
                import asyncio
                await asyncio.sleep(6 * (attempt + 1))  # Exponential backoff
                continue
            resp.raise_for_status()
            data = resp.json()
            
            if data.get("success"):
                await cache_set(cache_key, data, CACHE_TTL)
                return data
            else:
                raise ValueError(f"RailRadar error: {data}")
        except Exception as e:
            if attempt == 2:
                raise e
    raise RuntimeError("RailRadar API failed after 3 attempts")


# ─── Endpoint Wrappers ──────────────────────────────────────

async def get_train_details(train_number: str) -> dict:
    """GET /v1/trains/{number} — Full timetable."""
    return await _get(f"/trains/{train_number}")

async def get_live_status(train_number: str) -> dict:
    """GET /v1/trains/{number}/live — Real-time location + delays."""
    return await _get(f"/trains/{train_number}/live")

async def get_fare(train_number: str, source: str, destination: str,
                   travel_class: str = "SL", quota: str = "GN") -> dict:
    """GET /v1/trains/{number}/fare — Fare calculator."""
    return await _get(f"/trains/{train_number}/fare", {
        "source": source, "destination": destination,
        "class": travel_class, "quota": quota
    })

async def get_seat_availability(train_number: str, source: str, destination: str,
                                 date: str, travel_class: str = "SL", quota: str = "GN") -> dict:
    """GET /v1/trains/{number}/seats — Seat availability."""
    return await _get(f"/trains/{train_number}/seats", {
        "source": source, "destination": destination,
        "date": date, "class": travel_class, "quota": quota
    })

async def search_trains(source: str, destination: str) -> dict:
    """GET /v1/trains/between/{from}/{to} — Train search."""
    return await _get(f"/trains/between/{source}/{destination}")

async def get_station_live(station_code: str, hours: int = 4) -> dict:
    """GET /v1/stations/{code}/live — Live arrivals/departures."""
    return await _get(f"/stations/{station_code}/live", {"hours": hours})

async def get_pnr_status(pnr_number: str) -> dict:
    """GET /v1/pnr/{pnr} — PNR status."""
    return await _get(f"/pnr/{pnr_number}")

async def get_coach_position(train_number: str, station_code: str) -> dict:
    """GET /v1/trains/{number}/coaches/{station} — Coach positions on platform."""
    return await _get(f"/trains/{train_number}/coaches/{station_code}")

async def search_stations(query: str) -> dict:
    """GET /v1/lookup/search/stations — Station autocomplete."""
    return await _get("/lookup/search/stations", {"q": query})

async def search_train_names(query: str) -> dict:
    """GET /v1/lookup/search/trains — Train autocomplete."""
    return await _get("/lookup/search/trains", {"q": query})
```

---

### `app/services/tool_router.py` — Routes SLM Tool Calls

```python
"""
Tool Router.
Receives a tool name + arguments dict from the SLM,
routes to the correct service, and returns the result.
"""

from app.services import railradar_service, railway_db_service, rag_service

TOOL_MAP = {
    # Live API tools (RailRadar)
    "search_trains":        railradar_service.search_trains,
    "get_train_status":     railradar_service.get_live_status,
    "get_fare":             railradar_service.get_fare,
    "get_seat_availability":railradar_service.get_seat_availability,
    "get_pnr_status":       railradar_service.get_pnr_status,
    "get_station_live":     railradar_service.get_station_live,
    "get_coach_position":   railradar_service.get_coach_position,
    
    # Database tools (PostgreSQL)
    "get_train_schedule":   railway_db_service.get_train_schedule,
    "get_station_info":     railway_db_service.get_station_info,
    "get_trains_at_station":railway_db_service.get_trains_at_station,
    
    # RAG tools (Qdrant)
    "get_railway_policy":   rag_service.query,
}

async def execute(tool_name: str, arguments: dict) -> dict:
    """Execute a tool call and return the result."""
    if tool_name not in TOOL_MAP:
        return {"error": f"Unknown tool: {tool_name}"}
    
    func = TOOL_MAP[tool_name]
    try:
        result = await func(**arguments)
        return {"success": True, "data": result}
    except Exception as e:
        return {"success": False, "error": str(e), "tool": tool_name}
```

---

### `app/services/rag_service.py` — RAG Pipeline

```python
"""
RAG (Retrieval-Augmented Generation) service.
Uses Qdrant for vector similarity search.
Documents: Railway policies, FAQs, Tatkal rules, cancellation rules, etc.
"""

from qdrant_client import AsyncQdrantClient
from sentence_transformers import SentenceTransformer
from app.config import settings
import json

client = AsyncQdrantClient(host=settings.QDRANT_HOST, port=settings.QDRANT_PORT)
embedder = SentenceTransformer(settings.EMBEDDING_MODEL)
COLLECTION = settings.QDRANT_COLLECTION

async def query(question: str, top_k: int = 3) -> str:
    """
    Embed question, search Qdrant, return relevant text chunks.
    Used for policy/FAQ queries.
    """
    embedding = embedder.encode(question).tolist()
    
    results = await client.search(
        collection_name=COLLECTION,
        query_vector=embedding,
        limit=top_k,
    )
    
    if not results:
        return ""
    
    # Join retrieved chunks
    chunks = [r.payload.get("text", "") for r in results]
    return "\n\n---\n\n".join(chunks)


async def ingest_documents(doc_dir: str = "app/rag/railway_docs"):
    """
    Load all .txt and .pdf files, chunk them, embed, and store in Qdrant.
    Run ONCE during setup.
    """
    import os, glob
    
    # Ensure collection exists
    try:
        await client.create_collection(
            collection_name=COLLECTION,
            vectors_config={"size": settings.EMBEDDING_DIM, "distance": "Cosine"}
        )
        print(f"✅ Created Qdrant collection: {COLLECTION}")
    except Exception:
        print(f"Collection {COLLECTION} already exists")
    
    all_chunks = []
    
    for filepath in glob.glob(f"{doc_dir}/**/*.txt", recursive=True):
        with open(filepath, encoding="utf-8") as f:
            text = f.read()
        # Simple chunking: 500 chars with 100 overlap
        chunks = [text[i:i+500] for i in range(0, len(text), 400) if text[i:i+500].strip()]
        for i, chunk in enumerate(chunks):
            all_chunks.append({
                "text": chunk,
                "source": os.path.basename(filepath),
                "chunk_id": i
            })
    
    print(f"Embedding {len(all_chunks)} chunks...")
    embeddings = embedder.encode([c["text"] for c in all_chunks])
    
    points = []
    from qdrant_client.models import PointStruct
    for i, (chunk, emb) in enumerate(zip(all_chunks, embeddings)):
        points.append(PointStruct(id=i, vector=emb.tolist(), payload=chunk))
    
    await client.upsert(collection_name=COLLECTION, points=points)
    print(f"✅ Ingested {len(points)} chunks into Qdrant")
```

---

### `app/services/session_service.py` — Redis Session Management

```python
"""
Redis-based session and caching service.
Sessions: conversation history, language preference
Cache: RailRadar API responses (5 min TTL)
"""

import redis.asyncio as aioredis
import json, uuid
from app.config import settings

_redis = None

async def get_redis():
    global _redis
    if _redis is None:
        _redis = await aioredis.from_url(settings.REDIS_URL)
    return _redis

def create_session(language: str = "en") -> str:
    session_id = str(uuid.uuid4())
    # Session init will be done on first append
    return session_id

async def get_history(session_id: str, max_messages: int = 10) -> list:
    r = await get_redis()
    raw = await r.get(f"session:{session_id}:history")
    if not raw:
        return []
    history = json.loads(raw)
    return history[-max_messages:]   # Last N messages for context

async def append(session_id: str, role: str, content: str):
    r = await get_redis()
    raw = await r.get(f"session:{session_id}:history")
    history = json.loads(raw) if raw else []
    history.append({"role": role, "content": content})
    await r.setex(
        f"session:{session_id}:history",
        settings.SESSION_TTL_SECONDS,
        json.dumps(history, ensure_ascii=False)
    )

async def cache_get(key: str):
    r = await get_redis()
    raw = await r.get(f"cache:{key}")
    return json.loads(raw) if raw else None

async def cache_set(key: str, value, ttl: int = 300):
    r = await get_redis()
    await r.setex(f"cache:{key}", ttl, json.dumps(value, ensure_ascii=False))
```

---

### `app/db/seed.py` — Seed PostgreSQL from Cleaned CSV

```python
"""
Seeds PostgreSQL trains + stations tables from the cleaned CSV.
Run ONCE after creating tables.
"""

import pandas as pd, asyncio
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.database import engine, AsyncSessionLocal
from app.models.db_models import Base, Train, Station, TrainStop

CSV_PATH = "../../data/railway_domain/railway_clean.csv"   # Adjust path

async def seed():
    print("Seeding database...")
    df = pd.read_csv(CSV_PATH)
    
    async with AsyncSessionLocal() as session:
        # Seed stations
        stations = df[["station_code","station_name"]].drop_duplicates()
        for _, row in stations.iterrows():
            s = Station(station_code=row["station_code"], station_name=row["station_name"])
            session.add(s)
        
        # Seed trains
        trains_df = df.groupby("train_number").first().reset_index()
        for _, row in trains_df.iterrows():
            t = Train(train_number=row["train_number"], train_name=row["train_name"],
                      source_code=row["source_code"], destination_code=row["dest_code"])
            session.add(t)
        
        # Seed train stops
        for _, row in df.iterrows():
            stop = TrainStop(
                train_number=row["train_number"], station_code=row["station_code"],
                stop_sequence=int(row["stop_seq"]), arrival=str(row["arrival"]),
                departure=str(row["departure"]),
                distance_km=float(row["distance_km"]) if str(row["distance_km"]).replace(".","").isdigit() else 0
            )
            session.add(stop)
        
        await session.commit()
    
    print(f"✅ Seeded {len(stations):,} stations, {len(trains_df):,} trains")

if __name__ == "__main__":
    asyncio.run(seed())
```

---

## 🚀 Running the Server

```bash
# 1. Start databases
docker-compose up -d

# 2. Install dependencies
pip install -r requirements.txt

# 3. Copy .env
cp .env.example .env
# Edit .env with your values

# 4. Create database tables + seed data
python scripts/setup_db.py

# 5. Ingest RAG documents
python scripts/ingest_rag.py

# 6. Start the FastAPI server
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Server will be at: **http://localhost:8000**
API docs at: **http://localhost:8000/docs** (Swagger UI auto-generated by FastAPI)

---

## 🧪 Testing

```bash
# Run all tests
pytest tests/ -v

# Test only RailRadar integration
pytest tests/test_railradar.py -v

# Test chat endpoint
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Show trains from Mumbai to Delhi tomorrow"}'
```

---

## ⚠️ Important Rules

1. **NEVER hardcode API keys** — always use `.env`
2. **NEVER return unverified data** — always pass through VerificationService
3. **NEVER invent booking confirmations** — mock bookings must be clearly labeled `is_mock: true`
4. **ALWAYS cache RailRadar responses** — free tier is 10 req/min
5. **ALWAYS handle RailRadar 429 (rate limit)** — use exponential backoff
6. **NEVER skip CORS** — frontend must be in allowed origins list

---

## 📬 Contact
Send questions to lead (Junaid). Don't guess on tool routing or verification logic.
