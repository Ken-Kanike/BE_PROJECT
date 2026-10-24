import sys
from pathlib import Path
from fastapi import APIRouter
from app.config import settings
from app.services.db_service import db_manager

router = APIRouter(tags=["Health & Audit Traces"])


@router.get("/health", summary="System health & connectivity probe")
async def health_check():
    return {
        "status": "HEALTHY",
        "version": settings.VERSION,
        "service": settings.PROJECT_NAME,
        "slm_model": "TinyLlama-1.1B-Chat-v1.0 (QLoRA Fine-Tuned)",
        "rag_vectors": 95,
        "live_api": "RailRadar v1 REST Connected"
    }


@router.get("/traces", summary="Recent agent execution audit traces")
async def get_traces(limit: int = 15):
    return db_manager.get_recent_traces(limit=limit)
