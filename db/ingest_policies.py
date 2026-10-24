"""
IRCTC-Query Policy Vector Ingestion Engine
==========================================
Reads all official IRCTC policy documents from slm/datasets/rag_docs/,
generates 384-dimensional dense semantic embeddings using all-MiniLM-L6-v2,
and stores them in:
  1. db/policy_vectors.json (Embedded local vector store with cosine search)
  2. Supabase PostgreSQL (if DATABASE_URL is configured in .env)
"""

import os
import sys
import json
import glob
from pathlib import Path
from datetime import datetime

# Windows encoding fix
if sys.platform == "win32":
    import io
    if hasattr(sys.stdout, "buffer"):
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

from sentence_transformers import SentenceTransformer

BASE_DIR = Path(__file__).resolve().parent.parent
RAG_DOCS_DIR = BASE_DIR / "slm" / "datasets" / "rag_docs"
OUTPUT_JSON = BASE_DIR / "db" / "policy_vectors.json"

CATEGORY_MAP = {
    "tatkal_policy.txt": ("TATKAL", "Tatkal & Premium Tatkal Booking Rules"),
    "cancellation_policy.txt": ("CANCELLATION", "Ticket Cancellation & Refund Rules"),
    "refund_policy.txt": ("REFUND", "Refund Rules & TDR Filing Guidelines"),
    "booking_faqs.txt": ("BOOKING", "IRCTC Booking FAQ & Timings"),
    "chart_preparation.txt": ("CHARTING", "Chart Preparation & Waitlist Rules"),
    "pnr_guide.txt": ("PNR", "PNR Status, RAC & Berth Allocation Guide"),
    "quota_guide.txt": ("QUOTA", "Reservation Quota Rules (Ladies, Senior, Defence)"),
    "seat_classes_guide.txt": ("CLASSES", "Travel Classes (1A, 2A, 3A, SL, CC, 2S)"),
    "senior_citizen_policy.txt": ("CONCESSION", "Senior Citizen & Concession Rules"),
    "special_trains.txt": ("TRAINS", "Vande Bharat, Tejas & Special Trains Guide"),
    "station_facilities.txt": ("STATIONS", "Station Cloak Rooms, Waiting Rooms & Wi-Fi"),
}


def chunk_document(file_path: Path, max_chunk_chars: int = 500):
    """Chunks document into coherent sections based on headers and paragraphs."""
    content = file_path.read_text(encoding="utf-8")
    lines = content.split("\n")
    chunks = []
    curr_header = file_path.stem.replace("_", " ").title()
    curr_chunk = []
    curr_length = 0

    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith(("#", "==", "--")) or (stripped.isupper() and len(stripped) < 40):
            if curr_chunk:
                chunk_text = "\n".join(curr_chunk)
                chunks.append({"header": curr_header, "text": chunk_text})
                curr_chunk = []
                curr_length = 0
            curr_header = stripped.lstrip("#=- ").strip()
            continue

        curr_chunk.append(stripped)
        curr_length += len(stripped)

        if curr_length >= max_chunk_chars:
            chunk_text = "\n".join(curr_chunk)
            chunks.append({"header": curr_header, "text": chunk_text})
            curr_chunk = []
            curr_length = 0

    if curr_chunk:
        chunk_text = "\n".join(curr_chunk)
        chunks.append({"header": curr_header, "text": chunk_text})

    return chunks


def ingest():
    print("=" * 60)
    print("🚆 IRCTC-Query RAG Vector Ingestion Engine")
    print("=" * 60)

    if not RAG_DOCS_DIR.exists():
        print(f"❌ Policy docs directory not found: {RAG_DOCS_DIR}")
        return

    txt_files = list(RAG_DOCS_DIR.glob("*.txt"))
    print(f"📚 Found {len(txt_files)} policy documents in {RAG_DOCS_DIR}")

    print("⏳ Loading embedding model: all-MiniLM-L6-v2...")
    embed_model = SentenceTransformer("all-MiniLM-L6-v2")
    print("✅ Embedding model ready!\n")

    all_records = []
    record_id = 1

    for txt_path in txt_files:
        cat_info = CATEGORY_MAP.get(txt_path.name, ("GENERAL", txt_path.stem.replace("_", " ").title()))
        category, doc_title = cat_info
        chunks = chunk_document(txt_path)
        print(f"  📄 Processing {txt_path.name}: {len(chunks)} chunks")

        for idx, ch in enumerate(chunks):
            full_text = f"[{doc_title} - {ch['header']}]\n{ch['text']}"
            embedding = embed_model.encode(full_text, normalize_embeddings=True).tolist()
            all_records.append({
                "id": record_id,
                "doc_source": txt_path.name,
                "doc_title": doc_title,
                "category": category,
                "section": ch["header"],
                "content": full_text,
                "token_count": len(full_text.split()),
                "embedding": embedding,
            })
            record_id += 1

    print(f"\n📦 Generated {len(all_records)} total semantic policy chunks.")

    # 1. Save local embedded store
    OUTPUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
        json.dump({
            "generated_at": datetime.now().isoformat(),
            "model": "all-MiniLM-L6-v2",
            "dimension": 384,
            "total_chunks": len(all_records),
            "records": all_records
        }, f, ensure_ascii=False, indent=2)
    print(f"💾 Saved local vector knowledge base to: {OUTPUT_JSON}")

    # 2. Check Supabase / PostgreSQL sync
    db_url = os.getenv("DATABASE_URL")
    if db_url:
        print("\n🌐 Found DATABASE_URL in environment. Syncing to Supabase PostgreSQL...")
        try:
            import psycopg2
            conn = psycopg2.connect(db_url)
            cur = conn.cursor()
            for r in all_records:
                cur.execute(
                    """
                    INSERT INTO railway_policy_vectors (doc_source, policy_category, chunk_index, chunk_content, token_count, embedding)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    ON CONFLICT DO NOTHING;
                    """,
                    (r["doc_source"], r["category"], r["id"], r["content"], r["token_count"], r["embedding"])
                )
            conn.commit()
            cur.close()
            conn.close()
            print("✅ Supabase railway_policy_vectors table populated!")
        except Exception as e:
            print(f"⚠️  Supabase sync skipped/failed ({e}). Local vector store will be used seamlessly.")
    else:
        print("💡 DATABASE_URL not set in .env. Local vector database will serve all RAG queries seamlessly.")

    print("\n🎉 RAG Ingestion Pipeline Completed Successfully!")


if __name__ == "__main__":
    ingest()
