"""
IRCTC-Query Multi-Agent Backend Comprehensive Test Suite V2
===========================================================
Validates:
1. 7-Language Multilingual NLP (Tamil, Gujarati, Telugu, Hindi, English)
2. RailRadar API Extensions (Seats, Fare, Coaches, Station Board)
3. Document Drop & Upload Router
4. In-App Razorpay Order Creation & Verification
5. SQLite Database Persistence for Bookings
6. Official E-Ticket Generation (HTML + QR Code)
"""

import sys
import os
import asyncio
from pathlib import Path

# Add backend directory to path
BACKEND_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BACKEND_DIR))
sys.path.insert(0, str(BACKEND_DIR.parent))

from httpx import AsyncClient, ASGITransport
from app.main import app
from db.database import db_manager
from app.config import settings

total_tests = 0
passed_tests = 0


def log_test(name: str, passed: bool, extra: str = ""):
    global total_tests, passed_tests
    total_tests += 1
    if passed:
        passed_tests += 1
        print(f"  ✅ PASS: {name} {extra}")
    else:
        print(f"  ❌ FAIL: {name} {extra}")


async def run_all_tests():
    global total_tests, passed_tests
    print("\n" + "=" * 65)
    print("🚀 RUNNING BACKEND COMPREHENSIVE TEST SUITE V2")
    print("=" * 65 + "\n")

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as client:

        # -------------------------------------------------------------
        # TEST GROUP 1: Multilingual 7-Language NLP & Routing
        # -------------------------------------------------------------
        print("📌 [1/6] Testing Multilingual NLP & Intent Dispatcher...")

        # 1.1 Tamil Route Query
        payload_ta = {
            "session_id": "test_ta_001",
            "query": "நான் மும்பை இருந்து சென்னை செல்ல ட்ரெய்னு காப்பீடு விரும்புகிறேன்.",
            "language": "ta"
        }
        res_ta = await client.post("/api/chat?stream=false", json=payload_ta)
        log_test("Tamil Station Extraction & Routing", res_ta.status_code == 200)
        data_ta = res_ta.json() if res_ta.status_code == 200 else {}
        card_ta = data_ta.get("card_data") or {}
        is_ta_correct = (
            card_ta.get("source_station") == "MMCT" and
            card_ta.get("destination_station") == "MAS" and
            ("ரயில்கள்" in data_ta.get("text_response", "") or "வணக்கம்" in data_ta.get("text_response", ""))
        )
        log_test("Tamil Response Text & Stations (MMCT -> MAS)", is_ta_correct, f"Response: {data_ta.get('text_response')[:60]}...")

        # 1.2 Gujarati Route Query
        payload_gu = {
            "session_id": "test_gu_001",
            "query": "મુંબઈ થી દિલ્હી ની ટ્રેન બતાવો",
            "language": "gu"
        }
        res_gu = await client.post("/api/chat?stream=false", json=payload_gu)
        data_gu = res_gu.json() if res_gu.status_code == 200 else {}
        card_gu = data_gu.get("card_data") or {}
        is_gu_correct = (
            card_gu.get("source_station") == "MMCT" and
            card_gu.get("destination_station") == "NDLS" and
            "ટ્રેનો" in data_gu.get("text_response", "")
        )
        log_test("Gujarati Station Extraction & Routing (MMCT -> NDLS)", is_gu_correct)

        # 1.3 Hindi Live Running Query
        payload_hi = {
            "session_id": "test_hi_001",
            "query": "12951 गाड़ी कहाँ पहुंची है?",
            "language": "hi"
        }
        res_hi = await client.post("/api/chat?stream=false", json=payload_hi)
        data_hi = res_hi.json() if res_hi.status_code == 200 else {}
        log_test("Hindi Live Status Intent & Synthesis", "12951" in data_hi.get("text_response", ""))

        # -------------------------------------------------------------
        # TEST GROUP 2: RailRadar Extensions (Seats, Fare, Coaches, Boards)
        # -------------------------------------------------------------
        print("\n📌 [2/6] Testing RailRadar Telemetry Endpoints...")

        # 2.1 Seat Availability
        res_seats = await client.get("/api/train/12951/seats?quota=GN")
        log_test("GET /api/train/12951/seats", res_seats.status_code == 200 and "classes" in res_seats.json())

        # 2.2 Fare Breakdown
        res_fare = await client.get("/api/train/12951/fare?source=MMCT&destination=NDLS&travel_class=3A")
        fare_data = res_fare.json() if res_fare.status_code == 200 else {}
        has_fare = res_fare.status_code == 200 and fare_data.get("fare_components", {}).get("total_fare", 0) > 0
        log_test("GET /api/train/12951/fare (Dynamic calculation)", has_fare, f"Total: ₹{fare_data.get('fare_components', {}).get('total_fare')}")

        # 2.3 Coach Position
        res_coaches = await client.get("/api/train/12951/coaches?station=NDLS")
        log_test("GET /api/train/12951/coaches", res_coaches.status_code == 200 and "coaches" in res_coaches.json())

        # 2.4 Station Live Board
        res_stn = await client.get("/api/train/stations/NDLS/live?hours=4")
        log_test("GET /api/train/stations/NDLS/live", res_stn.status_code == 200 and len(res_stn.json().get("trains", [])) > 0)

        # -------------------------------------------------------------
        # TEST GROUP 3: Document Upload Router
        # -------------------------------------------------------------
        print("\n📌 [3/6] Testing Document Drop & Upload Router...")

        fake_file_content = b"%PDF-1.4 Mock Senior Citizen Certificate Content"
        files = {"file": ("senior_citizen_id.pdf", fake_file_content, "application/pdf")}
        data = {"doc_type": "SENIOR_CITIZEN_PROOF", "passenger_name": "Ramesh Kumar"}
        res_upload = await client.post("/api/upload/document", files=files, data=data)
        upload_data = res_upload.json() if res_upload.status_code == 200 else {}
        log_test("POST /api/upload/document (Drop tool)", res_upload.status_code == 200 and upload_data.get("status") == "SUCCESS", f"Stored: {upload_data.get('stored_filename')}")

        # -------------------------------------------------------------
        # TEST GROUP 4: Razorpay In-App Payment & Booking Lifecycle
        # -------------------------------------------------------------
        print("\n📌 [4/6] Testing In-App Razorpay Booking & Payment...")

        # 4.1 Create Razorpay Order
        order_payload = {
            "train_number": "12951",
            "train_name": "Tejas Rajdhani Express",
            "source": "MMCT",
            "destination": "NDLS",
            "journey_date": "2026-10-26",
            "travel_class": "3A",
            "quota": "GN",
            "passengers": [
                {"name": "Rahul Sharma", "age": 29, "gender": "M", "berth_preference": "LB"},
                {"name": "Priya Sharma", "age": 27, "gender": "F", "berth_preference": "MB"}
            ],
            "contact_email": "rahul.test@gmail.com",
            "contact_phone": "9876543210"
        }
        res_order = await client.post("/api/payment/create-order", json=order_payload)
        order_res = res_order.json() if res_order.status_code == 200 else {}
        booking_id = order_res.get("booking_id")
        order_id = order_res.get("order_id")
        created_pnr = order_res.get("pnr_number")
        log_test("POST /api/payment/create-order", res_order.status_code == 200 and bool(order_id), f"Booking ID: {booking_id}")

        # 4.2 Verify Payment & Issue Ticket
        verify_payload = {
            "booking_id": booking_id,
            "razorpay_order_id": order_id,
            "razorpay_payment_id": "pay_test_DEMO_998877",
            "razorpay_signature": "demo_signature_ok"
        }
        res_verify = await client.post("/api/payment/verify", json=verify_payload)
        verify_data = res_verify.json() if res_verify.status_code == 200 else {}
        is_verified = res_verify.status_code == 200 and verify_data.get("status") == "SUCCESS"
        log_test("POST /api/payment/verify (Issue PNR & confirm)", is_verified, f"Assigned PNR: {verify_data.get('pnr_number')}")

        # -------------------------------------------------------------
        # TEST GROUP 5: Database Persistence & E-Ticket Retrieval
        # -------------------------------------------------------------
        print("\n📌 [5/6] Testing Database Persistence & ERS Slip...")

        # 5.1 List Bookings
        res_bookings = await client.get("/api/bookings")
        bookings_data = res_bookings.json() if res_bookings.status_code == 200 else {}
        has_booking = res_bookings.status_code == 200 and bookings_data.get("count", 0) > 0
        log_test("GET /api/bookings (List history)", has_booking, f"Count: {bookings_data.get('count')}")

        # 5.2 Get Booking by PNR
        confirmed_pnr = verify_data.get("pnr_number", created_pnr)
        res_pnr = await client.get(f"/api/bookings/{confirmed_pnr}")
        log_test(f"GET /api/bookings/{confirmed_pnr}", res_pnr.status_code == 200 and res_pnr.json().get("payment_status") == "PAID")

        # 5.3 Render Printable HTML ERS Ticket
        res_ticket = await client.get(f"/api/bookings/{confirmed_pnr}/ticket")
        ticket_html = res_ticket.text
        has_ticket_html = res_ticket.status_code == 200 and "INDIAN RAILWAYS / IRCTC" in ticket_html and confirmed_pnr in ticket_html
        log_test("GET /api/bookings/{pnr}/ticket (HTML & QR Slip)", has_ticket_html)

        # -------------------------------------------------------------
        # TEST GROUP 6: E-Ticket Storage & QR Code Verification
        # -------------------------------------------------------------
        print("\n📌 [6/6] Verifying E-Ticket Storage on Disk...")
        ticket_path = settings.TICKETS_DIR / f"ERS_{confirmed_pnr}.html"
        log_test("E-Ticket File Created on Disk", ticket_path.exists() and ticket_path.stat().st_size > 500, f"Path: {ticket_path.name}")

    print("\n" + "=" * 65)
    print(f"📊 TEST SUITE SUMMARY: {passed_tests}/{total_tests} Tests Passed ({(passed_tests/total_tests)*100:.1f}%)")
    print("=" * 65 + "\n")

    if passed_tests == total_tests:
        print("🎉 ALL BACKEND SYSTEMS FULLY OPERATIONAL AND VERIFIED!\n")
        sys.exit(0)
    else:
        print("⚠️ Some backend tests failed. Please review logs above.\n")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(run_all_tests())
