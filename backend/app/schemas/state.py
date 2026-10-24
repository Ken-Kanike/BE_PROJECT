from typing import TypedDict, Optional, Dict, Any, List


class RailwayState(TypedDict):
    """
    Standardized typed state contract passed across all agents in the swarm:
    1. Supervisor / Orchestrator Agent
    2. Guardrail & Safety Agent
    3. Multilingual SLM Dispatcher Agent
    4. Specialist Worker Agents (Live, PNR, RAG, Booking)
    5. Multilingual Synthesizer Agent
    """
    session_id: str
    user_query: str
    preferred_language: str
    detected_language: str
    is_safe: bool
    guardrail_reason: Optional[str]
    intent: Optional[str]
    entities: Dict[str, Any]
    slm_raw_tokens: str
    tool_call: Optional[Dict[str, Any]]
    active_agent: str
    agent_output: Optional[Dict[str, Any]]
    card_type: str
    card_data: Optional[Dict[str, Any]]
    final_response: str
    error_log: List[str]
    cache_hit: bool
    elapsed_ms: int
