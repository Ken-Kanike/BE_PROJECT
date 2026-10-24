from typing import Optional, Any, Dict, List
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    session_id: str = Field(default="sess_default", description="Unique conversation session ID")
    query: str = Field(..., description="User query in English, Hindi, Hinglish, Marathi, Bengali, Tamil, Telugu")
    language: Optional[str] = Field(default="en", description="User preferred language code (en, hi, mr, bn, ta, te, hinglish)")


class ChatResponse(BaseModel):
    session_id: str
    status: str
    card_type: str
    card_data: Optional[Dict[str, Any]] = None
    text_response: str
    elapsed_ms: int
    detected_language: str
    telemetry: Optional[Dict[str, Any]] = None


class PipelineStep(BaseModel):
    step: int
    agent: str
    status: str
    message: str
    data: Optional[Dict[str, Any]] = None
