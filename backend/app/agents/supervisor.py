import time
import json
import logging
import uuid
import random
from datetime import datetime, timedelta
from typing import AsyncGenerator, Dict, Any

from app.schemas.state import RailwayState
from app.agents.guardrail import guardrail_agent
from app.agents.slm_dispatcher import slm_dispatcher
from app.agents.railradar_live_agent import railradar_live_agent
from app.agents.pnr_agent import pnr_agent
from app.agents.policy_agent import policy_agent
from app.agents.booking_agent import booking_agent
from app.agents.synthesizer import synthesizer_agent
from app.agents.passenger_parser import (
    is_passenger_info_query,
    extract_passenger_details,
    is_book_for_me_query,
    extract_profile_fields
)
from app.services.railradar_client import railradar_client, KNOWN_TRAINS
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

        # Check if user wants to view or update their profile
        if parsed_tool and parsed_tool.get("tool") == "manage_user_profile":
            active_agent = "SaarthiUserProfileAgent"
            yield {
                "step": 4,
                "agent": active_agent,
                "status": "AGENT_EXECUTION",
                "message": "Retrieving and updating user account details & preferences...",
                "timestamp": time.time()
            }
            extracted_fields = extract_profile_fields(query)
            if extracted_fields:
                prof = db_manager.update_user_profile("default_user", extracted_fields)
            else:
                prof = db_manager.get_user_profile("default_user")

            card_type = "INLINE_PROFILE_CARD"
            card_data = prof
            api_endpoint = "/api/profile"

        # Check if user says "book for me" using saved profile
        elif is_book_for_me_query(query):
            active_agent = "SaarthiPassengerBookingAgent"
            yield {
                "step": 4,
                "agent": active_agent,
                "status": "AGENT_EXECUTION",
                "message": "Retrieving passenger info from saved user profile...",
                "timestamp": time.time()
            }
            prof = db_manager.get_user_profile("default_user")
            p_details = {
                "name": prof.get("full_name") or "Self Passenger",
                "age": prof.get("age", 28),
                "gender": prof.get("gender", "M"),
                "berth_preference": prof.get("berth_preference", "LB")
            }
            active_state["passengers"] = [p_details]

            src = active_state.get("source", "MMCT")
            dst = active_state.get("destination", "NDLS")
            train_no = active_state.get("train_number", "12951")
            train_name = active_state.get("train_name", "Tejas Rajdhani Express")
            cls_ = active_state.get("travel_class", "3A")
            fare_res = await railradar_client.get_fare_breakdown(train_no, src, dst, cls_)
            unit_fare = fare_res.get("fare_components", {}).get("total_fare", 1820)

            card_type = "INLINE_CHECKOUT_CARD"
            tentative_pnr = f"452{random.randint(1000000, 9999999)}"
            booking_id = f"BK_{datetime.now().strftime('%Y%m%d%H%M')}_{uuid.uuid4().hex[:6].upper()}"
            card_data = {
                "booking_id": booking_id,
                "train_number": train_no,
                "train_name": train_name,
                "source": src,
                "destination": dst,
                "journey_date": active_state.get("journey_date") or (datetime.now() + timedelta(days=2)).strftime("%Y-%m-%d"),
                "travel_class": cls_,
                "quota": "GN",
                "passengers": [p_details],
                "total_fare": float(unit_fare),
                "amount_paisa": int(unit_fare * 100),
                "currency": "INR",
                "pnr_number": tentative_pnr
            }
            active_state["booking_record"] = card_data
            active_state["stage"] = "READY_TO_PAY"
            await cache_service.set(f"journey_state:{session_id}", active_state, ttl=1800)

        # Check if user query contains passenger details (conversational slot-filling)
        elif is_passenger_info_query(query):
            active_agent = "SaarthiPassengerBookingAgent"
            yield {
                "step": 4,
                "agent": active_agent,
                "status": "AGENT_EXECUTION",
                "message": "Extracting and validating passenger details across Indic languages...",
                "timestamp": time.time()
            }
            p_details = extract_passenger_details(query)
            active_state["passengers"] = [p_details]

            # Check if concession or disability was mentioned
            doc_keywords = ["concession", "certificate", "aadhaar", "senior citizen", "divyangjan", "handicap", "disability", "रियायत", "प्रमाण", "आधार", "दिव्यांग", "சான்றிதழ்", "முதியோர்"]
            is_concession = any(k in query.lower() for k in doc_keywords)

            if is_concession:
                card_type = "INLINE_DOCUMENT_DROP"
                card_data = {
                    "doc_type": "CONCESSION_PROOF",
                    "title": "Concession Certificate / ID Required",
                    "passenger": p_details,
                    "description": "Please drop your Divyangjan / Senior Citizen concession certificate or Aadhaar card."
                }
                active_state["stage"] = "AWAITING_DOCS"
            else:
                src = active_state.get("source", "MMCT")
                dst = active_state.get("destination", "NDLS")
                train_no = active_state.get("train_number", "12951")
                train_name = active_state.get("train_name", "Tejas Rajdhani Express")
                cls_ = active_state.get("travel_class", "3A")
                fare_res = await railradar_client.get_fare_breakdown(train_no, src, dst, cls_)
                unit_fare = fare_res.get("fare_components", {}).get("total_fare", 1820)

                card_type = "INLINE_CHECKOUT_CARD"
                tentative_pnr = f"452{random.randint(1000000, 9999999)}"
                booking_id = f"BK_{datetime.now().strftime('%Y%m%d%H%M')}_{uuid.uuid4().hex[:6].upper()}"
                card_data = {
                    "booking_id": booking_id,
                    "train_number": train_no,
                    "train_name": train_name,
                    "source": src,
                    "destination": dst,
                    "journey_date": active_state.get("journey_date") or (datetime.now() + timedelta(days=2)).strftime("%Y-%m-%d"),
                    "travel_class": cls_,
                    "quota": "SS" if is_concession else "GN",
                    "passengers": [p_details],
                    "total_fare": float(unit_fare),
                    "amount_paisa": int(unit_fare * 100),
                    "currency": "INR",
                    "pnr_number": tentative_pnr
                }
                active_state["booking_record"] = card_data
                active_state["stage"] = "READY_TO_PAY"

            await cache_service.set(f"journey_state:{session_id}", active_state, ttl=1800)

        elif parsed_tool and "tool" in parsed_tool:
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
                # Clear previous session passengers on new search
                active_state.pop("passengers", None)
                active_state.pop("booking_record", None)

                src = args.get("source") or active_state.get("source", "MMCT")
                dst = args.get("destination") or active_state.get("destination", "NDLS")
                date = args.get("journey_date")
                res = await railradar_live_agent.search_trains(src, dst, date)
                card_type = "INLINE_TRAIN_SELECTION"
                card_data = res["card_data"]
                api_endpoint = res["api_endpoint"]
                active_state["source"] = src
                active_state["destination"] = dst
                if card_data and card_data.get("trains"):
                    top_t = card_data["trains"][0]
                    active_state["train_number"] = top_t.get("train_number")
                    active_state["train_name"] = top_t.get("train_name")
                active_state["stage"] = "AWAITING_TRAIN_AND_PASSENGERS"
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
                    "message": "IRCTCBookingAgent synthesizing booking card...",
                    "timestamp": time.time()
                }
                train_no = args.get("train_number") or active_state.get("train_number") or "12951"
                active_state["train_number"] = train_no
                if train_no in KNOWN_TRAINS:
                    active_state["train_name"] = KNOWN_TRAINS[train_no]["name"]

                src = args.get("source") or active_state.get("source", "MMCT")
                dst = args.get("destination") or active_state.get("destination", "NDLS")
                active_state["source"] = src
                active_state["destination"] = dst

                # If passengers already provided in state, jump to inline checkout
                if active_state.get("passengers"):
                    p_details = active_state["passengers"][0]
                    fare_res = await railradar_client.get_fare_breakdown(train_no, src, dst, "3A")
                    unit_fare = fare_res.get("fare_components", {}).get("total_fare", 1820)
                    card_type = "INLINE_CHECKOUT_CARD"
                    tentative_pnr = f"452{random.randint(1000000, 9999999)}"
                    card_data = {
                        "booking_id": f"BK_{datetime.now().strftime('%Y%m%d%H%M')}_{uuid.uuid4().hex[:6].upper()}",
                        "train_number": train_no,
                        "train_name": active_state.get("train_name", f"Train #{train_no}"),
                        "source": src,
                        "destination": dst,
                        "journey_date": (datetime.now() + timedelta(days=2)).strftime("%Y-%m-%d"),
                        "travel_class": "3A",
                        "quota": "GN",
                        "passengers": [p_details],
                        "total_fare": float(unit_fare),
                        "amount_paisa": int(unit_fare * 100),
                        "currency": "INR",
                        "pnr_number": tentative_pnr
                    }
                    active_state["booking_record"] = card_data
                    active_state["stage"] = "READY_TO_PAY"
                else:
                    card_type = "AWAITING_PASSENGERS_PROMPT"
                    card_data = {
                        "train_number": train_no,
                        "train_name": active_state.get("train_name", f"Train #{train_no}"),
                        "source": src,
                        "destination": dst
                    }
                    active_state["stage"] = "AWAITING_PASSENGERS"
                await cache_service.set(f"journey_state:{session_id}", active_state, ttl=1800)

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
        # (Notice: NEVER navigate or open external modals over the chat window)
        ui_actions = []
        if card_type in ("TRAIN_SEARCH_RESULTS", "INLINE_TRAIN_SELECTION") and card_data:
            src = card_data.get("source_station", "MMCT")
            dst = card_data.get("destination_station", "NDLS")
            ui_actions.append({"action": "FORM_AUTOFILL", "form_id": "reservation_card", "fields": {"source": src, "destination": dst}})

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
