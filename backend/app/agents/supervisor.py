import time
import json
import logging
from typing import AsyncGenerator, Dict, Any

from app.schemas.state import RailwayState
from app.agents.guardrail import guardrail_agent
from app.agents.slm_dispatcher import slm_dispatcher
from app.agents.railradar_live_agent import railradar_live_agent
from app.agents.pnr_agent import pnr_agent
from app.agents.policy_agent import policy_agent
from app.agents.booking_agent import booking_agent
from app.agents.synthesizer import synthesizer_agent
from app.services.cache_service import cache_service

from app.services.db_service import db_manager

logger = logging.getLogger(__name__)


class RailwayOrchestratorSupervisor:
    """
    Supervisor / Orchestrator Agent:
    Manages the master State Graph, coordinates communication between specialist agents,
    and streams real-time telemetry over Server-Sent Events (SSE).
    """
    def __init__(self):
        self.agent_name = "RailwayOrchestratorSupervisor"

    async def execute_query_stream(
        self,
        session_id: str,
        query: str,
        language: str = "en"
    ) -> AsyncGenerator[Dict[str, Any], None]:
        start_time = time.time()
        session_id = session_id or "sess_default"
        lang = language or "en"

        # -------------------------------------------------------------
        # STEP 1: Memory & Context Recall
        # -------------------------------------------------------------
        yield {
            "step": 1,
            "agent": self.agent_name,
            "status": "MEMORY_RECALL",
            "message": "Recalling conversation scratchpad and active journey state...",
            "timestamp": time.time()
        }
        history = db_manager.get_session_history(session_id, limit=4)
        active_state = await cache_service.get(f"journey_state:{session_id}") or {}

        # -------------------------------------------------------------
        # STEP 2: Safety & Guardrail Boundary Evaluation
        # -------------------------------------------------------------
        yield {
            "step": 2,
            "agent": guardrail_agent.agent_name,
            "status": "GUARDRAIL_CHECK",
            "message": "Evaluating query safety and domain boundaries...",
            "timestamp": time.time()
        }
        is_safe, reason, deflection_text = await guardrail_agent.evaluate(query, language=lang)
        if not is_safe:
            elapsed = int((time.time() - start_time) * 1000)
            db_manager.log_agent_trace(
                session_id=session_id,
                user_query=query,
                detected_language=lang,
                slm_raw_tokens="",
                parsed_tool={"guardrail_deflection": reason},
                agent_called=guardrail_agent.agent_name,
                api_endpoint_called="guardrail",
                cache_hit=False,
                latency_ms=elapsed,
                status="DEFLECTED"
            )
            yield {
                "step": 5,
                "agent": guardrail_agent.agent_name,
                "status": "COMPLETED",
                "card_type": "TEXT",
                "card_data": None,
                "text_response": deflection_text,
                "elapsed_ms": elapsed
            }
            return

        # -------------------------------------------------------------
        # STEP 3: SLM Neural Reasoning & Tool Planning
        # -------------------------------------------------------------
        yield {
            "step": 3,
            "agent": slm_dispatcher.agent_name,
            "status": "SLM_REASONING",
            "message": "Reasoning with fine-tuned TinyLlama-1.1B QLoRA action model...",
            "timestamp": time.time()
        }
        slm_result = await slm_dispatcher.dispatch(query, session_history=history)
        raw_output = slm_result["raw_output"]
        parsed_tool = slm_result["parsed_tool"]

        yield {
            "step": 3,
            "agent": slm_dispatcher.agent_name,
            "status": "TOOL_PLANNED",
            "message": "Action schema extracted and validated.",
            "raw_output": raw_output,
            "parsed_tool": parsed_tool,
            "is_neural": slm_result.get("is_neural", False),
            "timestamp": time.time()
        }

        # -------------------------------------------------------------
        # STEP 4: Specialist Worker Agent Routing & Execution
        # -------------------------------------------------------------
        active_agent = "GeneralAssistant"
        card_type = "TEXT"
        card_data = None
        api_endpoint = "none"

        if parsed_tool and "tool" in parsed_tool:
            tool_name = parsed_tool["tool"]
            args = parsed_tool.get("arguments", {})

            if tool_name == "get_running_status":
                active_agent = railradar_live_agent.agent_name
                yield {
                    "step": 4,
                    "agent": active_agent,
                    "status": "AGENT_EXECUTION",
                    "message": "RailRadarLiveAgent interrogating live GPS tracking feeds...",
                    "timestamp": time.time()
                }
                train_no = args.get("train_number") or active_state.get("train_number", "12951")
                res = await railradar_live_agent.get_running_status(train_no)
                card_type = res["card_type"]
                card_data = res["card_data"]
                api_endpoint = res["api_endpoint"]
                # Update scratchpad journey state
                active_state["train_number"] = train_no
                await cache_service.set(f"journey_state:{session_id}", active_state, ttl=1800)

            elif tool_name in ("search_trains", "get_train_between_stations"):
                active_agent = railradar_live_agent.agent_name
                yield {
                    "step": 4,
                    "agent": active_agent,
                    "status": "AGENT_EXECUTION",
                    "message": "RailRadarLiveAgent querying timetable schedules between stations...",
                    "timestamp": time.time()
                }
                src = args.get("source") or active_state.get("source", "MMCT")
                dst = args.get("destination") or active_state.get("destination", "NDLS")
                date = args.get("journey_date")
                res = await railradar_live_agent.search_trains(src, dst, date)
                card_type = res["card_type"]
                card_data = res["card_data"]
                api_endpoint = res["api_endpoint"]
                active_state["source"] = src
                active_state["destination"] = dst
                await cache_service.set(f"journey_state:{session_id}", active_state, ttl=1800)

            elif tool_name == "get_pnr_status":
                active_agent = pnr_agent.agent_name
                yield {
                    "step": 4,
                    "agent": active_agent,
                    "status": "AGENT_EXECUTION",
                    "message": "PNRPredictiveAgent fetching PNR allocation & running confirmation probabilities...",
                    "timestamp": time.time()
                }
                pnr_no = args.get("pnr_number", "4521896325")
                res = await pnr_agent.get_pnr_status(pnr_no)
                card_type = res["card_type"]
                card_data = res["card_data"]
                api_endpoint = res["api_endpoint"]

            elif tool_name in ("query_policy", "irctc_rules"):
                active_agent = policy_agent.agent_name
                yield {
                    "step": 4,
                    "agent": active_agent,
                    "status": "AGENT_EXECUTION",
                    "message": "PolicyRAGAgent computing dense vector similarity over official IRCTC circulars...",
                    "timestamp": time.time()
                }
                policy_q = args.get("query", query)
                res = await policy_agent.query_policy(policy_q)
                card_type = res["card_type"]
                card_data = res["card_data"]
                api_endpoint = res["api_endpoint"]

            elif tool_name in ("book_ticket", "create_booking_deeplink"):
                active_agent = booking_agent.agent_name
                yield {
                    "step": 4,
                    "agent": active_agent,
                    "status": "AGENT_EXECUTION",
                    "message": "IRCTCBookingAgent synthesizing official pre-filled booking deep-link...",
                    "timestamp": time.time()
                }
                train_no = args.get("train_number", "12951")
                src = args.get("source", "MMCT")
                dst = args.get("destination", "NDLS")
                date = args.get("journey_date", "2026-11-10")
                cls_ = args.get("travel_class", "3A")
                quota = args.get("quota", "GN")
                res = await booking_agent.generate_booking_card(train_no, src, dst, date, cls_, quota)
                card_type = res["card_type"]
                card_data = res["card_data"]
                api_endpoint = res["api_endpoint"]

            elif tool_name == "get_seat_availability":
                active_agent = railradar_live_agent.agent_name
                train_no = args.get("train_number", "12951")
                quota = args.get("quota", "GN")
                res = await railradar_client.get_seat_availability(train_no, quota)
                card_type = "SEAT_AVAILABILITY"
                card_data = res
                api_endpoint = f"/trains/{train_no}/seats"

            elif tool_name == "get_fare_breakdown":
                active_agent = railradar_live_agent.agent_name
                train_no = args.get("train_number", "12951")
                src = args.get("source", "MMCT")
                dst = args.get("destination", "NDLS")
                cls_ = args.get("travel_class", "3A")
                res = await railradar_client.get_fare_breakdown(train_no, src, dst, cls_)
                card_type = "FARE_BREAKDOWN"
                card_data = res
                api_endpoint = f"/trains/{train_no}/fare"

            elif tool_name == "get_coach_position":
                active_agent = railradar_live_agent.agent_name
                train_no = args.get("train_number", "12951")
                stn = args.get("station_code", "NDLS")
                res = await railradar_client.get_coach_position(train_no, stn)
                card_type = "COACH_POSITION"
                card_data = res
                api_endpoint = f"/trains/{train_no}/coaches/{stn}"

            elif tool_name == "get_station_live_board":
                active_agent = railradar_live_agent.agent_name
                stn = args.get("station_code", "NDLS")
                res = await railradar_client.get_station_live_board(stn, 4)
                card_type = "STATION_LIVE_BOARD"
                card_data = res
                api_endpoint = f"/stations/{stn}/live"

            elif tool_name == "request_document_drop":
                active_agent = "SaarthiDocumentAgent"
                card_type = "DOCUMENT_DROP_REQUEST"
                card_data = {
                    "doc_type": args.get("document_type", "CONCESSION_PROOF"),
                    "title": args.get("title", "Concession Certificate / ID Required"),
                    "description": args.get("description", "Please drop your document in the box below.")
                }
                api_endpoint = "ui_action"

        else:
            # Fallback: check RAG similarity for policy questions
            res = await policy_agent.query_policy(query)
            if res.get("card_data", {}).get("matched", False):
                active_agent = policy_agent.agent_name
                card_type = res["card_type"]
                card_data = res["card_data"]
                api_endpoint = res["api_endpoint"]

        # Compute UI remote control actions
        ui_actions = []
        if card_type == "TRAIN_SEARCH_RESULTS" and card_data:
            src = card_data.get("source_station", "MMCT")
            dst = card_data.get("destination_station", "NDLS")
            ui_actions.append({"action": "FORM_AUTOFILL", "form_id": "reservation_card", "fields": {"source": src, "destination": dst}})
            ui_actions.append({"action": "NAVIGATE", "target_url": f"/trains?from={src}&to={dst}"})
        elif card_type == "DOCUMENT_DROP_REQUEST":
            ui_actions.append({"action": "POPUP_DOCUMENT_DROP", "doc_type": card_data.get("doc_type", "CONCESSION_PROOF")})
        elif card_type == "IRCTC_BOOKING":
            ui_actions.append({"action": "TRIGGER_CHECKOUT_MODAL", "train_number": card_data.get("train_number")})

        # -------------------------------------------------------------
        # STEP 5: Multilingual Response Synthesis & Card Packaging
        # -------------------------------------------------------------
        yield {
            "step": 5,
            "agent": synthesizer_agent.agent_name,
            "status": "SYNTHESIZING",
            "message": f"Synthesizing response in native dialect ({lang})...",
            "timestamp": time.time()
        }
        text_response = synthesizer_agent.synthesize(
            card_type=card_type,
            card_data=card_data,
            language=lang,
            original_query=query
        )

        elapsed = int((time.time() - start_time) * 1000)

        # Log trace and message history into database
        db_manager.log_agent_trace(
            session_id=session_id,
            user_query=query,
            detected_language=lang,
            slm_raw_tokens=raw_output,
            parsed_tool=parsed_tool or {},
            agent_called=active_agent,
            api_endpoint_called=api_endpoint,
            cache_hit=bool(card_data and card_data.get("from_cache")),
            latency_ms=elapsed,
            status="SUCCESS"
        )
        db_manager.log_message(
            session_id=session_id,
            role="user",
            content=query,
            intent=parsed_tool.get("tool") if parsed_tool else "chat",
            latency_ms=elapsed
        )
        db_manager.log_message(
            session_id=session_id,
            role="assistant",
            content=text_response,
            tool_called=parsed_tool.get("tool") if parsed_tool else None,
            tool_output=card_data,
            latency_ms=elapsed
        )

        # Final completed event
        yield {
            "step": 5,
            "agent": synthesizer_agent.agent_name,
            "status": "COMPLETED",
            "card_type": card_type,
            "card_data": card_data,
            "text_response": text_response,
            "ui_actions": ui_actions,
            "elapsed_ms": elapsed,
            "timestamp": time.time()
        }



supervisor_orchestrator = RailwayOrchestratorSupervisor()
