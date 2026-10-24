import json
import numpy as np
from pathlib import Path
from typing import Dict, Any, List, Optional
from sentence_transformers import SentenceTransformer
from app.config import settings

_embed_model = None
_vector_store = None


def get_embedding_model():
    global _embed_model
    if _embed_model is None:
        _embed_model = SentenceTransformer("all-MiniLM-L6-v2")
    return _embed_model


def load_vector_store():
    global _vector_store
    if _vector_store is None:
        path = settings.POLICY_VECTORS_JSON
        if path.exists():
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
                records = data.get("records", [])
                embeddings = np.array([r["embedding"] for r in records], dtype=np.float32)
                _vector_store = {
                    "records": records,
                    "embeddings": embeddings
                }
        else:
            _vector_store = {"records": [], "embeddings": np.array([])}
    return _vector_store


class RAGService:
    def __init__(self):
        pass

    async def search_policies(self, query: str, top_k: int = 2) -> Dict[str, Any]:
        """
        Embeds the query and computes cosine similarity against the 95 indexed official railway policy chunks.
        """
        model = get_embedding_model()
        store = load_vector_store()

        if len(store["records"]) == 0:
            return {
                "matched": False,
                "answer": "Official IRCTC policy database is currently loading.",
                "similarity": 0.0,
                "sources": []
            }

        # Compute normalized query vector
        query_vec = model.encode(query, normalize_embeddings=True)
        query_vec = np.array(query_vec, dtype=np.float32)

        # Cosine similarity (dot product on normalized vectors)
        scores = np.dot(store["embeddings"], query_vec)
        top_indices = np.argsort(scores)[::-1][:top_k]

        best_idx = top_indices[0]
        best_score = float(scores[best_idx])
        best_record = store["records"][best_idx]

        # Extract cleaner summary from content
        content = best_record["content"]
        lines = [line.strip() for line in content.split("\n") if line.strip() and not line.startswith("[")]
        summary = " ".join(lines[:3])

        return {
            "matched": best_score >= 0.35,
            "query": query,
            "similarity": round(best_score, 4),
            "policy_category": best_record["category"],
            "title": best_record["doc_title"],
            "section": best_record["section"],
            "document_source": best_record["doc_source"],
            "official_rule_summary": summary,
            "full_clause": content,
        }


rag_service = RAGService()
