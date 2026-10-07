"""
🚆 IRCTC Railway Tool Execution & Natural Language Generation Engine
===================================================================
Executes structured tool calls emitted by the SLM and synthesizes
fluent, contextual natural language responses in English, Hindi, and regional languages.
"""

import random
from datetime import datetime, timedelta

# Well-known trains and stations for realistic simulation
TRAIN_DIRECTORY = {
    "12951": {"name": "Mumbai Rajdhani Express", "from": "MMCT", "to": "NDLS", "speed": "130 km/h"},
    "12952": {"name": "New Delhi Rajdhani Express", "from": "NDLS", "to": "MMCT", "speed": "130 km/h"},
    "12009": {"name": "Mumbai Central - Ahmedabad Shatabdi", "from": "MMCT", "to": "ADI", "speed": "120 km/h"},
    "12261": {"name": "Mumbai CSMT - Howrah AC Duronto", "from": "CSMT", "to": "HWH", "speed": "110 km/h"},
    "12627": {"name": "Karnataka Express", "from": "SBC", "to": "NDLS", "speed": "110 km/h"},
    "12727": {"name": "Godavari Express", "from": "VSKP", "to": "HYB", "speed": "90 km/h"},
    "12301": {"name": "Howrah Rajdhani Express", "from": "HWH", "to": "NDLS", "speed": "130 km/h"},
    "12302": {"name": "New Delhi - Howrah Rajdhani", "from": "NDLS", "to": "HWH", "speed": "130 km/h"},
}

STATION_DIRECTORY = {
    "NDLS": "New Delhi",
    "MMCT": "Mumbai Central",
    "BCT": "Mumbai Central",
    "CSMT": "Mumbai CSMT",
    "HWH": "Howrah Jn",
    "SBC": "KSR Bengaluru",
    "BZA": "Vijayawada Jn",
    "MDU": "Madurai Jn",
    "PUNE": "Pune Jn",
    "NGP": "Nagpur Jn",
    "ADI": "Ahmedabad Jn",
    "BPL": "Bhopal Jn",
    "LKO": "Lucknow Charbagh",
    "MAS": "Chennai Central",
    "SC": "Secunderabad Jn",
    "HYB": "Hyderabad Deccan",
    "VSKP": "Visakhapatnam Jn",
    "PURI": "Puri Terminus",
}

def resolve_station(code_or_name):
    if not code_or_name:
        return "Unknown Station"
    code = code_or_name.upper().strip()
    return f"{STATION_DIRECTORY.get(code, code)} ({code})" if code in STATION_DIRECTORY else code_or_name

def execute_tool(tool_name: str, args: dict) -> dict:
    """Executes the requested tool call and returns structured execution payload."""
    args = args or {}
    
    if tool_name == "get_running_status":
        train_no = str(args.get("train_number", "12951")).strip()
        train_info = TRAIN_DIRECTORY.get(train_no, {"name": f"Express Train {train_no}", "from": "Origin", "to": "Destination"})
        
        stations_path = ["Ratlam Jn (RTM)", "Nagda Jn (NAD)", "Kota Jn (KOTA)", "Sawai Madhopur (SWM)", "Mathura Jn (MTJ)"]
        current_stn = stations_path[0]
        next_stn = stations_path[1]
        delay_minutes = 12
        
        return {
            "status": "success",
            "train_number": train_no,
            "train_name": train_info["name"],
            "current_station": current_stn,
            "next_station": next_stn,
            "delay": f"{delay_minutes} mins late",
            "delay_minutes": delay_minutes,
            "distance_covered_km": 652,
            "eta_next_station": "19:45 IST",
            "journey_date": args.get("journey_date", datetime.now().strftime("%Y-%m-%d")),
            "last_updated": datetime.now().strftime("%H:%M IST")
        }

    elif tool_name in ("get_train_between_stations", "search_trains"):
        src = args.get("source", "MMCT")
        dst = args.get("destination", "NDLS")
        src_name = resolve_station(src)
        dst_name = resolve_station(dst)
        date = args.get("journey_date", (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d"))

        return {
            "status": "success",
            "source": src_name,
            "destination": dst_name,
            "journey_date": date,
            "available_trains": [
                {
                    "train_number": "12951",
                    "train_name": "Tejas Rajdhani Express",
                    "departure": "17:00",
                    "arrival": "08:32 (+1 day)",
                    "duration": "15h 32m",
                    "classes": ["3A", "2A", "1A"]
                },
                {
                    "train_number": "12953",
                    "train_name": "August Kranti Tejas Rajdhani",
                    "departure": "17:10",
                    "arrival": "09:43 (+1 day)",
                    "duration": "16h 33m",
                    "classes": ["3A", "2A", "1A"]
                },
                {
                    "train_number": "12925",
                    "train_name": "Paschim SF Express",
                    "departure": "11:25",
                    "arrival": "10:40 (+1 day)",
                    "duration": "23h 15m",
                    "classes": ["SL", "3A", "2A"]
                }
            ]
        }

    elif tool_name == "get_seat_availability":
        train_no = str(args.get("train_number", "12951")).strip()
        t_class = args.get("travel_class", "3A")
        quota = args.get("quota", "GN")
        date = args.get("journey_date", (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d"))
        
        return {
            "status": "success",
            "train_number": train_no,
            "train_name": TRAIN_DIRECTORY.get(train_no, {}).get("name", f"Train {train_no}"),
            "travel_class": t_class,
            "quota": quota,
            "journey_date": date,
            "availability_status": "AVAILABLE - 42 seats",
            "fare_inr": 2180 if t_class in ("3A", "3E") else (3450 if t_class == "2A" else 580),
            "updated_at": "Just now"
        }

    elif tool_name == "get_pnr_status":
        pnr = str(args.get("pnr_number", "4521896325")).strip()
        return {
            "status": "success",
            "pnr_number": pnr,
            "train_number": "12951",
            "train_name": "Mumbai Rajdhani Express",
            "date_of_journey": "2026-10-12",
            "boarding_point": "MMCT",
            "destination": "NDLS",
            "class": "3A",
            "chart_status": "CHART NOT PREPARED",
            "passengers": [
                {"number": 1, "booking_status": "CNF", "current_status": "CNF / B3 / 42 (MB)"},
                {"number": 2, "booking_status": "CNF", "current_status": "CNF / B3 / 43 (UB)"}
            ]
        }

    elif tool_name == "create_irctc_deeplink":
        src = args.get("source", "NDLS")
        dst = args.get("destination", "MMCT")
        train_no = args.get("train_number", "")
        date = args.get("journey_date", "")
        deeplink = f"https://www.irctc.co.in/nget/booking?src={src}&dst={dst}&date={date}&train={train_no}"
        return {
            "status": "success",
            "deeplink_url": deeplink,
            "booking_portal": "IRCTC eTicketing Website",
            "parameters": args
        }

    else:
        return {
            "status": "executed",
            "tool": tool_name,
            "arguments": args,
            "message": "Tool executed successfully."
        }


def synthesize_nlp_response(user_query: str, tool_name: str, tool_args: dict, tool_result: dict, raw_slm_text: str = "") -> str:
    """Generates a conversational, polite, and clear natural language response for the user."""
    # Detect query language / style heuristic
    is_hindi_hinglish = any(word in user_query.lower() for word in [
        "kahan", "batao", "kya", "kab", "hai", "train", "status", "kitne", "chahiye", "dekho", "chal", "kaise"
    ]) or any('\u0900' <= char <= '\u097F' for char in user_query)
    
    is_bengali = any('\u0980' <= char <= '\u09FF' for char in user_query)
    is_tamil = any('\u0B80' <= char <= '\u0BFF' for char in user_query)

    if not tool_name:
        # Non-tool conversational output
        if raw_slm_text:
            clean = raw_slm_text.replace("<|assistant|>", "").replace("<|tool_call|>", "").strip()
            if clean:
                return clean
        return "I am your IRCTC rail assistant. You can check live train running status, search trains between stations, inspect seat availability, or verify PNR status!"

    if tool_name == "get_running_status":
        t_no = tool_result.get("train_number", "")
        t_name = tool_result.get("train_name", "")
        curr = tool_result.get("current_station", "")
        nxt = tool_result.get("next_station", "")
        delay = tool_result.get("delay", "on time")
        eta = tool_result.get("eta_next_station", "")

        if is_hindi_hinglish:
            return f"🚆 **ट्रेन {t_no} ({t_name})** अभी **{curr}** के पास है और लगभग **{delay}** चल रही है।\n\nअगला स्टेशन **{nxt}** है (अनुमानित समय: {eta})।"
        elif is_bengali:
            return f"🚆 **ট্রেন {t_no} ({t_name})** বর্তমানে **{curr}** অতিক্রম করছে এবং প্রায় **{delay}** চলছে। পরবর্তী স্টেশন **{nxt}** (সময়: {eta})।"
        elif is_tamil:
            return f"🚆 **ரயில் {t_no} ({t_name})** தற்போது **{curr}** அருகில் உள்ளது ({delay}). அடுத்த நிறுத்தம்: **{nxt}** ({eta})."
        else:
            return f"🚆 **Train {t_no} ({t_name})** is currently crossing **{curr}**, running **{delay}**.\n\nNext scheduled station is **{nxt}** with expected arrival at **{eta}**."

    elif tool_name in ("get_train_between_stations", "search_trains"):
        src = tool_result.get("source", "")
        dst = tool_result.get("destination", "")
        date = tool_result.get("journey_date", "")
        trains = tool_result.get("available_trains", [])

        if is_hindi_hinglish:
            res = f"🛤️ **{src}** से **{dst}** के लिए ({date}) को प्रमुख ट्रेनें उपलब्ध हैं:\n\n"
            for t in trains[:3]:
                res += f"• **{t['train_name']} ({t['train_number']})** — प्रस्थान: {t['departure']}, आगमन: {t['arrival']} ({t['duration']})\n"
            res += "\nआप किसी भी ट्रेन की सीट उपलब्धता या किराया चेक कर सकते हैं!"
            return res
        else:
            res = f"🛤️ Found active trains running between **{src}** and **{dst}** for **{date}**:\n\n"
            for t in trains[:3]:
                res += f"• **{t['train_name']} ({t['train_number']})** — Departs: {t['departure']} | Arrives: {t['arrival']} ({t['duration']})\n"
            res += "\n*Ask me to check seat availability or fare for any of these trains!*"
            return res

    elif tool_name == "get_seat_availability":
        t_no = tool_result.get("train_number", "")
        t_name = tool_result.get("train_name", "")
        cls = tool_result.get("travel_class", "")
        status = tool_result.get("availability_status", "")
        fare = tool_result.get("fare_inr", "")

        if is_hindi_hinglish:
            return f"🎫 **ट्रेन {t_no} ({t_name})** में **{cls}** क्लास के लिए सीट स्थिति:\n\n• **उपलब्धता:** {status}\n• **किराया:** ₹{fare}\n\nक्या आप इस टिकट को बुक करने के लिए डायरेक्ट लिंक चाहते हैं?"
        else:
            return f"🎫 Seat availability for **{t_name} ({t_no})** in **{cls}** class:\n\n• **Status:** {status}\n• **Base Fare:** ₹{fare}\n\nWould you like an IRCTC booking link for this journey?"

    elif tool_name == "get_pnr_status":
        pnr = tool_result.get("pnr_number", "")
        t_name = tool_result.get("train_name", "")
        chart = tool_result.get("chart_status", "")
        passengers = tool_result.get("passengers", [])

        msg = f"🎟️ **PNR: {pnr}** ({t_name})\n**Charting:** {chart}\n\n**Passenger Details:**\n"
        for p in passengers:
            msg += f"• Passenger {p['number']}: **{p['current_status']}**\n"
        return msg

    elif tool_name == "create_irctc_deeplink":
        link = tool_result.get("deeplink_url", "")
        return f"🔗 Here is your direct IRCTC booking link:\n\n[**Click here to open IRCTC Booking Portal**]({link})\n\nAll your station details and dates have been pre-filled."

    return f"Processed query using `{tool_name}`: {tool_result}"
