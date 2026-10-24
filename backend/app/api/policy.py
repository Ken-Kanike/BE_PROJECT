from fastapi import APIRouter
from pydantic import BaseModel
from app.services.rag_service import rag_service

router = APIRouter(prefix="/policy", tags=["IRCTC Policy RAG"])


class PolicyQueryRequest(BaseModel):
    query: str
    top_k: int = 2


@router.post("/query", summary="Semantic RAG query over official IRCTC circulars")
async def query_policy_rag(payload: PolicyQueryRequest):
    return await rag_service.search_policies(payload.query, top_k=payload.top_k)
