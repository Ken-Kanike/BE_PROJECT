import json
from fastapi import APIRouter, Request, Query
from fastapi.responses import StreamingResponse, JSONResponse
from sse_starlette.sse import EventSourceResponse

from app.schemas.chat import ChatRequest, ChatResponse
from app.agents.supervisor import supervisor_orchestrator

router = APIRouter(prefix="/chat", tags=["Chat & Multi-Agent Swarm"])


@router.post("", summary="Process user query through Multi-Agent System (Supports JSON & SSE Streaming)")
async def chat_endpoint(payload: ChatRequest, request: Request, stream: bool = Query(default=True)):
    """
    Primary endpoint for voice or text queries across 7 languages.
    Streams real-time multi-agent execution pipeline over Server-Sent Events (SSE).
    """
    accept_header = request.headers.get("accept", "")
    wants_stream = stream or "text/event-stream" in accept_header

    if wants_stream:
        async def event_generator():
            async for step_event in supervisor_orchestrator.execute_query_stream(
                session_id=payload.session_id,
                query=payload.query,
                language=payload.language
            ):
                if await request.is_disconnected():
                    break
                yield {
                    "event": "pipeline_step",
                    "data": json.dumps(step_event, ensure_ascii=False)
                }

        return EventSourceResponse(event_generator())

    # Non-streaming JSON fallback
    last_event = None
    async for step_event in supervisor_orchestrator.execute_query_stream(
        session_id=payload.session_id,
        query=payload.query,
        language=payload.language
    ):
        last_event = step_event

    return JSONResponse(content=last_event)
