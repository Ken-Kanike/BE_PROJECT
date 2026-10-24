"""
Verification Test Suite: Profile Management & Dynamic Conversational Booking
"""

import asyncio
import sys
import io
from pathlib import Path

# Windows console encoding fix
if sys.platform == "win32":
    if hasattr(sys.stdout, "buffer"):
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "buffer"):
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

# Add project root and backend to path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "backend"))

from app.services.db_service import db_manager
from app.agents.slm_dispatcher import slm_dispatcher
from app.agents.supervisor import RailwayOrchestratorSupervisor
from app.services.railradar_client import railradar_client


async def run_tests():
    print("=" * 60)
    print("🧪 Testing Profile Management & Conversational Booking Flow")
    print("=" * 60)

    # 1. Test Database Profile CRUD
    print("\n[TEST 1] User Profile DB CRUD")
    init_prof = db_manager.get_user_profile("default_user")
    assert init_prof is not None, "Profile should not be None"
    print(f"  Initial profile: {init_prof.get('full_name')} ({init_prof.get('age')})")

    updated = db_manager.update_user_profile("default_user", {
        "full_name": "Vikram Seth",
        "age": 34,
        "gender": "M",
        "berth_preference": "LB",
        "address": "Bangalore, Karnataka",
        "mobile": "9988776655"
    })
    assert updated["full_name"] == "Vikram Seth", f"Expected Vikram Seth, got {updated['full_name']}"
    assert updated["age"] == 34, f"Expected 34, got {updated['age']}"
    print(f"  ✅ Updated profile successfully: {updated['full_name']}, {updated['age']} yrs, {updated['address']}")

    # 2. Test SLM Intent Dispatch for Profile Queries
    print("\n[TEST 2] Profile Intent Recognition across Languages")
    queries = [
        "मुझे अपनी डिटेल्स अपडेट करनी है।",
        "मुझे अपना नाम, पता ये सब अपडेट करना है।",
        "I want to update my details",
        "Change my profile"
    ]
    for q in queries:
        res = await slm_dispatcher.dispatch(q)
        tool = res["parsed_tool"]["tool"] if res.get("parsed_tool") else None
        assert tool == "manage_user_profile", f"Query '{q}' dispatched to '{tool}' instead of 'manage_user_profile'"
        print(f"  ✅ '{q}' ➔ manage_user_profile")

    # 3. Test Route-Aware Train Search (Bangalore ➔ Chennai)
    print("\n[TEST 3] Route-Aware Train Schedule (SBC ➔ MAS)")
    search_q = "मुझे बेंगलोर से चेन्नई की ट्रेन बुक करनी है।"
    search_res = await slm_dispatcher.dispatch(search_q)
    tool = search_res["parsed_tool"]["tool"]
    args = search_res["parsed_tool"]["arguments"]
    assert tool == "search_trains", f"Expected search_trains, got {tool}"
    assert args.get("source") == "SBC", f"Expected source SBC, got {args.get('source')}"
    assert args.get("destination") == "MAS", f"Expected destination MAS, got {args.get('destination')}"
    print(f"  ✅ Dispatcher parsed: {args.get('source')} ➔ {args.get('destination')}")

    trains_res = await railradar_client.search_trains("SBC", "MAS")
    trains = trains_res.get("trains", [])
    assert len(trains) > 0, "Expected trains between SBC and MAS"
    train_names = [t["train_name"] for t in trains]
    assert any("Lalbagh" in n or "Shatabdi" in n or "Mail" in n or "Vande Bharat" in n for n in train_names), f"Incorrect trains: {train_names}"
    print(f"  ✅ Retrieved authentic SBC ➔ MAS trains: {train_names}")

    # 4. Test Supervisor Execution for Profile Query
    print("\n[TEST 4] Supervisor Execution for 'मुझे अपनी डिटेल्स अपडेट करनी है।'")
    sup = RailwayOrchestratorSupervisor()
    sess_id = "test_profile_sess_1"

    final_card = None
    final_text = ""
    async for event in sup.execute_query_stream(sess_id, "मुझे अपनी डिटेल्स अपडेट करनी है।", language="hi"):
        if event.get("status") == "COMPLETED":
            final_card = event.get("card_type")
            final_text = event.get("text_response")

    assert final_card == "INLINE_PROFILE_CARD", f"Expected INLINE_PROFILE_CARD, got {final_card}"
    assert "प्रोफ़ाइल" in final_text or "विवरण" in final_text, f"Unexpected response text: {final_text}"
    print(f"  ✅ Supervisor returned INLINE_PROFILE_CARD with response: {final_text[:60]}...")

    # 5. Test Supervisor Execution for Train Search (No static passenger injection!)
    print("\n[TEST 5] Supervisor Execution for 'मुझे बेंगलोर से चेन्नई की ट्रेन बुक करनी है।'")
    sess_id_journey = "test_journey_sess_2"
    final_card = None
    final_text = ""
    async for event in sup.execute_query_stream(sess_id_journey, "मुझे बेंगलोर से चेन्नई की ट्रेन बुक करनी है।", language="hi"):
        if event.get("status") == "COMPLETED":
            final_card = event.get("card_type")
            final_text = event.get("text_response")

    assert final_card == "INLINE_TRAIN_SELECTION", f"Expected INLINE_TRAIN_SELECTION, got {final_card}"
    assert "Rahul Sharma" not in final_text, "Rahul Sharma was statically injected without asking!"
    print(f"  ✅ Search returned INLINE_TRAIN_SELECTION without premature booking: {final_text[:60]}...")

    # 6. Test Supervisor Awaiting Passengers Prompt when Train is selected
    print("\n[TEST 6] Selecting Train #12608 -> Prompt for Passengers")
    final_card = None
    final_text = ""
    async for event in sup.execute_query_stream(sess_id_journey, "ट्रेन #12608 बुक करें", language="hi"):
        if event.get("status") == "COMPLETED":
            final_card = event.get("card_type")
            final_text = event.get("text_response")

    assert final_card == "AWAITING_PASSENGERS_PROMPT", f"Expected AWAITING_PASSENGERS_PROMPT, got {final_card}"
    assert "यात्री का नाम" in final_text or "किसके लिए" in final_text, f"Did not ask for passenger details: {final_text}"
    print(f"  ✅ Chatbot asked who is traveling: {final_text}")

    # 7. Test 'हाँ मेरे लिए बुक करो' uses saved profile (Vikram Seth, 34)
    print("\n[TEST 7] User says 'हाँ मेरे लिए बुक करो' -> Uses saved profile (Vikram Seth)")
    final_card = None
    final_card_data = None
    final_text = ""
    async for event in sup.execute_query_stream(sess_id_journey, "हाँ मेरे लिए बुक करो", language="hi"):
        if event.get("status") == "COMPLETED":
            final_card = event.get("card_type")
            final_card_data = event.get("card_data")
            final_text = event.get("text_response")

    assert final_card == "INLINE_CHECKOUT_CARD", f"Expected INLINE_CHECKOUT_CARD, got {final_card}"
    passengers = final_card_data.get("passengers", [])
    assert len(passengers) > 0 and passengers[0]["name"] == "Vikram Seth", f"Expected Vikram Seth, got {passengers}"
    print(f"  ✅ Checkout card dynamically populated with saved profile: {passengers[0]['name']} ({passengers[0]['age']} yrs)")

    print("\n🎉 ALL 7 ADVANCED TESTS PASSED PERFECTLY!")


if __name__ == "__main__":
    asyncio.run(run_tests())
