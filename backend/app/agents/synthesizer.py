from typing import Dict, Any, Optional


class MultilingualSynthesizerAgent:
    """
    Multilingual Response Synthesizer Agent:
    Translates structured railway card data into fluent, natural language responses
    in Hindi, English, Hinglish, Marathi, Bengali, Tamil, and Telugu.
    """
    def __init__(self):
        self.agent_name = "MultilingualSynthesizerAgent"

    def synthesize(self, card_type: str, card_data: Optional[Dict[str, Any]], language: str = "en", original_query: str = "") -> str:
        lang = (language or "en").lower().strip()

        # 1. LIVE RUNNING STATUS SYNTHESIS
        if card_type == "LIVE_TRAIN_STATUS" and card_data:
            train_no = card_data.get("train_number", "")
            train_name = card_data.get("train_name", "")
            stn = card_data.get("current_station", "")
            next_stn = card_data.get("next_station", "")
            delay = card_data.get("delay_minutes", 0)
            delay_text = card_data.get("delay_text", "On Time")
            eta = card_data.get("eta_next_station", "")

            if lang in ("hi", "hindi"):
                delay_str = "समय पर चल रही है" if delay == 0 else f"{delay} मिनट देरी से चल रही है"
                return f"ट्रेन {train_no} ({train_name}) वर्तमान में {stn} पर है और {delay_str}। अगला स्टेशन {next_stn} (आगमन: {eta}) है।"
            elif lang in ("hinglish", "hi-en"):
                delay_str = "Right time par hai" if delay == 0 else f"{delay} mins late chal rahi hai"
                return f"Train {train_no} ({train_name}) abhi {stn} par pahunchi hai aur {delay_str}. Agla station {next_stn} ({eta}) aayega."
            elif lang in ("mr", "marathi"):
                delay_str = "वेळेवर धावत आहे" if delay == 0 else f"{delay} मिनिटे उशिराने धावत आहे"
                return f"गाडी क्रमांक {train_no} ({train_name}) सध्या {stn} येथे असून {delay_str}. पुढील स्थानक {next_stn} आहे."
            elif lang in ("bn", "bengali"):
                delay_str = "সঠিক সময়ে চলছে" if delay == 0 else f"{delay} মিনিট দেরিতে চলছে"
                return f"ট্রেন {train_no} ({train_name}) বর্তমানে {stn}-এ রয়েছে এবং {delay_str}। পরবর্তী স্টেশন {next_stn}।"
            elif lang in ("ta", "tamil"):
                delay_str = "சரியான நேரத்தில் இயங்குகிறது" if delay == 0 else f"{delay} நிமிடங்கள் தாமதமாக இயங்குகிறது"
                return f"ரயில் {train_no} ({train_name}) தற்போது {stn} நிலையத்தில் உள்ளது ({delay_str}). அடுத்த நிலையம் {next_stn}."
            elif lang in ("te", "telugu"):
                delay_str = "సమయానికి నడుస్తోంది" if delay == 0 else f"{delay} నిమిషాల ఆలస్యంగా నడుస్తోంది"
                return f"రైలు {train_no} ({train_name}) ప్రస్తుతం {stn} వద్ద ఉంది ({delay_str}). తదుపరి స్టేషన్ {next_stn}."
            else: # English default
                delay_str = "running on schedule" if delay == 0 else f"running {delay} minutes behind schedule"
                return f"Train {train_no} ({train_name}) is currently at {stn} and is {delay_str}. Next expected halt is {next_stn} at {eta}."

        # 2. TRAIN SEARCH RESULTS SYNTHESIS
        elif card_type == "TRAIN_SEARCH_RESULTS" and card_data:
            src = card_data.get("source_station", "")
            dst = card_data.get("destination_station", "")
            trains = card_data.get("trains", [])
            count = len(trains)

            if lang in ("hi", "hindi"):
                return f"{src} से {dst} के बीच {count} प्रमुख ट्रेनें उपलब्ध हैं। विवरण नीचे दिया गया है:"
            elif lang in ("hinglish", "hi-en"):
                return f"{src} se {dst} ke liye {count} popular trains available hain. Details neeche card me dekhein:"
            elif lang in ("mr", "marathi"):
                return f"{src} ते {dst} दरम्यान {count} मुख्य गाड्या उपलब्ध आहेत:"
            elif lang in ("bn", "bengali"):
                return f"{src} থেকে {dst}-এর জন্য {count}টি প্রধান ট্রেন পাওয়া গেছে:"
            elif lang in ("ta", "tamil"):
                return f"{src} முதல் {dst} வரை {count} ரயில்கள் கிடைக்கின்றன:"
            elif lang in ("te", "telugu"):
                return f"{src} నుండి {dst} వరకు {count} రైళ్లు అందుబాటులో ఉన్నాయి:"
            else:
                return f"Found {count} scheduled trains operating between {src} and {dst}. View options below:"

        # 3. PNR STATUS SYNTHESIS
        elif card_type == "PNR_STATUS" and card_data:
            pnr = card_data.get("pnr_number", "")
            train_name = card_data.get("train_name", "")
            chart = card_data.get("chart_status", "")
            prob = card_data.get("confirmation_probability", "High")
            passengers = card_data.get("passengers", [])
            first_status = passengers[0].get("current_status", "CNF") if passengers else "CNF"

            if lang in ("hi", "hindi"):
                return f"PNR {pnr} ({train_name}) की स्थिति: {first_status}। चार्ट स्थिति: {chart} (पुष्टि संभावना: {prob})।"
            elif lang in ("hinglish", "hi-en"):
                return f"PNR {pnr} ({train_name}) ka status: {first_status}. Chart status: {chart}. Confirmation chance: {prob}."
            elif lang in ("mr", "marathi"):
                return f"PNR {pnr} स्थिती: {first_status} ({train_name}). चार्ट: {chart}."
            elif lang in ("bn", "bengali"):
                return f"PNR {pnr} স্ট্যাটাস: {first_status} ({train_name})। কনফার্মেশনের সম্ভাবনা: {prob}।"
            elif lang in ("ta", "tamil"):
                return f"PNR {pnr} நிலை: {first_status} ({train_name}). உறுதிப்படுத்தல் வாய்ப்பு: {prob}."
            elif lang in ("te", "telugu"):
                return f"PNR {pnr} స్థితి: {first_status} ({train_name}). కన్ఫర్మేషన్ అవకాశం: {prob}."
            else:
                return f"PNR {pnr} for {train_name}: Current status is {first_status}. Chart status: {chart} (Confirmation probability: {prob})."

        # 4. POLICY / RAG ANSWER SYNTHESIS
        elif card_type == "POLICY_ANSWER" and card_data:
            summary = card_data.get("official_rule_summary", "")
            title = card_data.get("title", "IRCTC Policy")
            if lang in ("hi", "hindi", "hinglish"):
                return f"रेलवे आधिकारिक नियम ({title}): {summary}"
            else:
                return f"Official Indian Railways Rule ({title}): {summary}"

        # 5. IRCTC BOOKING SYNTHESIS
        elif card_type == "IRCTC_BOOKING" and card_data:
            train_no = card_data.get("train_number", "")
            src = card_data.get("source_code", "")
            dst = card_data.get("destination_code", "")
            if lang in ("hi", "hindi", "hinglish"):
                return f"ट्रेन {train_no} ({src} -> {dst}) की टिकट बुकिंग के लिए आधिकारिक IRCTC लिंक तैयार है। आगे बढ़ने के लिए बटन पर क्लिक करें।"
            else:
                return f"Official IRCTC booking deep-link for Train {train_no} ({src} to {dst}) is ready. Click the button below to proceed."

        # Default conversational reply
        return "मैं आपकी रेलवे सहायता के लिए उपस्थित हूँ। आप ट्रेन की स्थिति, PNR, या टिकट नियमों के बारे में पूछ सकते हैं।"


synthesizer_agent = MultilingualSynthesizerAgent()
