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

        # 2. TRAIN SEARCH RESULTS & INLINE SELECTION SYNTHESIS
        elif card_type in ("TRAIN_SEARCH_RESULTS", "INLINE_TRAIN_SELECTION") and card_data:
            src = card_data.get("source_station", "")
            dst = card_data.get("destination_station", "")
            trains = card_data.get("trains", [])
            count = len(trains)

            if lang in ("hi", "hindi", "hinglish"):
                return f"{src} से {dst} के बीच {count} ट्रेनें मिलीं। नीचे दिए गए कार्ड से ट्रेन चुनें या बताएं कौन यात्रा कर रहा है (उदा. 'राहुल, २८ वर्ष, पुरुष, लोअर बर्थ')।"
            elif lang in ("mr", "marathi"):
                return f"{src} ते {dst} दरम्यान {count} गाड्या उपलब्ध आहेत. खालील यादीतून गाडी निवडा किंवा प्रवाशाचे नाव, वय आणि बर्थ सांगा:"
            elif lang in ("bn", "bengali"):
                return f"{src} থেকে {dst}-এর জন্য {count}টি ট্রেন পাওয়া গেছে। ট্রেন বেছে নিন অথবা যাত্রীর নাম, বয়স এবং বার্থ জানান:"
            elif lang in ("ta", "tamil"):
                return f"{src} முதல் {dst} வரை {count} ரயில்கள் கிடைக்கின்றன. கீழே ரயிலைத் தேர்ந்தெடுக்கவும் அல்லது பயணியின் விவரங்களைக் கூறவும் (எ.கா. 'தினேஷ், 25 வயது, ஆண், கீழ் படுக்கை'):"
            elif lang in ("te", "telugu"):
                return f"{src} నుండి {dst} వరకు {count} రైళ్లు ఉన్నాయి. రైలును ఎంచుకోండి లేదా ప్రయాణీకుల వివరాలను తెలియజేయండి:"
            elif lang in ("gu", "gujarati"):
                return f"{src} થી {dst} વચ્ચે {count} ટ્રેનો ઉપલબ્ધ છે. ટ્રેન પસંદ કરો અથવા મુસાફરનું નામ, ઉંમર અને બર્થ જણાવો:"
            else:
                return f"Found {count} scheduled trains between {src} and {dst}. Select a train below or tell me who is traveling (e.g. 'Rahul, 28, male, lower berth'):"

        # 2B. AWAITING PASSENGERS PROMPT
        elif card_type == "AWAITING_PASSENGERS_PROMPT":
            train_no = card_data.get("train_number", "12951") if card_data else "12951"
            train_name = card_data.get("train_name", "") if card_data else ""
            t_label = f"#{train_no} ({train_name})" if train_name else f"#{train_no}"
            if lang in ("hi", "hindi", "hinglish"):
                return f"आपने ट्रेन {t_label} चुनी है। कृपया बताएं कि टिकट किसके लिए बुक करना है? यात्री का नाम, उम्र, लिंग और बर्थ पसंद बताएं (उदा. 'अमित कुमार, ३२ साल, पुरुष, लोअर बर्थ')। यदि आप अपने लिए बुक करना चाहते हैं, तो 'हाँ, मेरे लिए' कहें।"
            elif lang in ("ta", "tamil"):
                return f"நீங்கள் ரயில் {t_label} தேர்ந்தெடுத்துள்ளீர்கள். யாருக்கு டிக்கெட் பதிவு செய்ய வேண்டும்? பெயர், வயது, பாலினம், படுக்கை விருப்பத்தைக் கூறவும் (அல்லது உங்கள் சுயவிவரத்தைப் பயன்படுத்த 'எனக்காக' எனக் கூறவும்)."
            elif lang in ("te", "telugu"):
                return f"మీరు రైలు {t_label} ఎంచుకున్నారు. టికెట్ ఎవరి కోసం బుక్ చేయాలి? పేరు, వయస్సు, లింగం, బెర్త్ తెలపండి (లేదా 'నా కోసం' అని చెప్పండి)."
            elif lang in ("gu", "gujarati"):
                return f"તમે ટ્રેન {t_label} પસંદ કરી છે. ટિકિટ કોના માટે બુક કરવી છે? મુસાફરનું નામ, ઉંમર, લિંગ અને બર્થ જણાવો (અથવા 'મારા માટે' કહો)."
            elif lang in ("bn", "bengali"):
                return f"আপনি ট্রেন {t_label} বেছে নিয়েছেন। টিকিট কার জন্য বুক করতে চান? নাম, বয়স, লিঙ্গ এবং বার্থ জানান (অথবা 'আমার জন্য' বলুন)।"
            elif lang in ("mr", "marathi"):
                return f"तुम्ही गाडी {t_label} निवडली आहे. तिकीट कोणासाठी बुक करायचे आहे? प्रवाशाचे नाव, वय, लिंग आणि बर्थ सांगा (किंवा 'माझ्यासाठी' म्हणा)."
            else:
                return f"You selected Train {t_label}. Who is traveling? Please provide passenger details: Name, Age, Gender, and Berth preference (or say 'For me' to use your saved profile)."

        # 2B-2. INLINE USER PROFILE CARD
        elif card_type == "INLINE_PROFILE_CARD":
            p_name = card_data.get("full_name") or "यात्री" if card_data else "यात्री"
            p_age = card_data.get("age", 28) if card_data else 28
            p_berth = card_data.get("berth_preference", "LB") if card_data else "LB"
            if lang in ("hi", "hindi", "hinglish"):
                return f"मैंने आपकी प्रोफ़ाइल में विवरण ({p_name}, {p_age} वर्ष, {p_berth} बर्थ) दर्ज कर दिया है। आप नीचे दिए गए कार्ड से अन्य विवरण भी जांच या बदल सकते हैं:"
            elif lang in ("ta", "tamil"):
                return f"உங்கள் சுயவிவரம் ({p_name}, {p_age} வயது) புதுப்பிக்கப்பட்டது. கூடுதல் விவரங்களை கீழே உள்ள கார்டில் மாற்றலாம்:"
            elif lang in ("te", "telugu"):
                return f"మీ ప్రొఫైల్ ({p_name}, {p_age} సం.) అప్‌డేట్ చేయబడింది. క్రింది కార్డ్‌లో మరిన్ని వివరాలను మార్చవచ్చు:"
            elif lang in ("gu", "gujarati"):
                return f"તમારી પ્રોફાઇલ ({p_name}, {p_age} વર્ષ) અપડેટ થઈ ગઈ છે. નીચેના કાર્ડમાંથી વધુ વિગતો બદલી શકો છો:"
            elif lang in ("bn", "bengali"):
                return f"আপনার প্রোফাইল ({p_name}, {p_age} বছর) আপডেট করা হয়েছে। নিচের কার্ড থেকে আরও তথ্য পরিবর্তন করতে পারেন:"
            elif lang in ("mr", "marathi"):
                return f"तुमचे प्रोफाईल ({p_name}, {p_age} वर्षे) अपडेट केले आहे. खालील कार्डमधून अधिक तपशील बदलू शकता:"
            else:
                return f"I have updated your profile with {p_name} ({p_age} yrs, {p_berth} berth). You can review or edit additional details in the card below:"

        # 2C. INLINE CHECKOUT READY
        elif card_type == "INLINE_CHECKOUT_CARD" and card_data:
            p_list = card_data.get("passengers", [])
            p_name = p_list[0].get("name", "Passenger") if p_list else "Passenger"
            p_age = p_list[0].get("age", 28) if p_list else 28
            p_berth = p_list[0].get("berth_preference", "LB") if p_list else "LB"
            fare = card_data.get("total_fare", 1820)
            train_no = card_data.get("train_number", "12951")

            if lang in ("hi", "hindi", "hinglish"):
                return f"मैंने {p_name} ({p_age} वर्ष, {p_berth} बर्थ) के लिए ट्रेन #{train_no} का टिकट तैयार कर दिया है। कुल किराया ₹{fare} है। बुकिंग पूरी करने के लिए नीचे 'पेमेंट करें' पर क्लिक करें।"
            elif lang in ("ta", "tamil"):
                return f"{p_name} ({p_age} வயது, {p_berth} படுக்கை) பயணியின் விவரங்கள் தயார்! கட்டணம் ₹{fare}. பணம் செலுத்தி உறுதிப்படுத்த கீழே உள்ள பொத்தானைக் கிளிக் செய்யவும்."
            elif lang in ("te", "telugu"):
                return f"{p_name} ({p_age} సం., {p_berth} బెర్త్) కోసం టిక్కెట్ సిద్ధంగా ఉంది. మొత్తం ఛార్జ్ ₹{fare}. క్రింది బటన్ ద్వారా పేమెంట్ పూర్తి చేయండి."
            elif lang in ("gu", "gujarati"):
                return f"{p_name} ({p_age} વર્ષ, {p_berth} બર્થ) માટે ટિકિટ તૈયાર છે. કુલ ભાડું ₹{fare} છે. નીચે આપેલા બટનથી પેમેન્ટ કરો."
            elif lang in ("bn", "bengali"):
                return f"{p_name} ({p_age} বছর, {p_berth} বার্থ)-এর জন্য টিকিট প্রস্তুত। মোট ভাড়া ₹{fare}। নিচের বোতামে ক্লিক করে পেমেন্ট সম্পূর্ণ করুন।"
            elif lang in ("mr", "marathi"):
                return f"{p_name} ({p_age} वर्षे, {p_berth} बर्थ) साठी तिकीट तयार आहे. एकूण भाडे ₹{fare}. खालील बटनावर क्लिक करून पेमेंट पूर्ण करा."
            else:
                return f"I have prepared the booking for {p_name} ({p_age} yrs, {p_berth} Berth) on Train #{train_no}. Total fare is ₹{fare}. Click Pay Now below to confirm via Razorpay."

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
                return f"PNR {pnr} நிலை: {first_status} ({train_name}). சார்ட் நிலை: {chart} (உறுதிப்படுத்தல் வாய்ப்பு: {prob})."
            elif lang in ("te", "telugu"):
                return f"PNR {pnr} స్థితి: {first_status} ({train_name}). చార్ట్: {chart} (కన్ఫర్మేషన్ అవకాశం: {prob})."
            elif lang in ("gu", "gujarati"):
                return f"PNR {pnr} સ્થિતિ: {first_status} ({train_name}). ચાર્ટ: {chart} (કન્ફર્મેશન સંભાવના: {prob})."
            else:
                return f"PNR {pnr} for {train_name}: Current status is {first_status}. Chart status: {chart} (Confirmation probability: {prob})."

        # 4. SEAT AVAILABILITY SYNTHESIS
        elif card_type == "SEAT_AVAILABILITY" and card_data:
            train_no = card_data.get("train_number", "")
            train_name = card_data.get("train_name", "")
            if lang in ("ta", "tamil"):
                return f"ரயில் {train_no} ({train_name}) க்கான இருக்கை லభ్యత விவரங்கள் தயாராக உள்ளன:"
            elif lang in ("te", "telugu"):
                return f"రైలు {train_no} ({train_name}) కోసం సీట్ల లభ్యత వివరాలు క్రింద ఇవ్వబడ్డాయి:"
            elif lang in ("gu", "gujarati"):
                return f"ટ્રેન {train_no} ({train_name}) માટે સીટ ઉપલબ્ધતા વિગતો નીચે મુજબ છે:"
            elif lang in ("bn", "bengali"):
                return f"ট্রেন {train_no} ({train_name})-এর আসন লভ্যতার বিবরণ নিচে দেওয়া হলো:"
            elif lang in ("mr", "marathi"):
                return f"गाडी {train_no} ({train_name}) साठी आसन उपलब्धता तपशील खालीलप्रमाणे आहेत:"
            elif lang in ("hi", "hindi", "hinglish"):
                return f"ट्रेन {train_no} ({train_name}) के लिए सीट उपलब्धता विवरण नीचे दिया गया है:"
            else:
                return f"Live seat availability forecast for Train {train_no} ({train_name}) is detailed below:"

        # 5. FARE BREAKDOWN SYNTHESIS
        elif card_type == "FARE_BREAKDOWN" and card_data:
            train_no = card_data.get("train_number", "")
            total = card_data.get("fare_components", {}).get("total_fare", 0)
            cls_ = card_data.get("travel_class", "3A")
            if lang in ("ta", "tamil"):
                return f"ரயில் {train_no} ({cls_}) வகுப்புக்கான மொத்த கட்டணம் ₹{total} ஆகும் (அனைத்து வரிகளும் உட்பட):"
            elif lang in ("te", "telugu"):
                return f"రైలు {train_no} ({cls_}) తరగతికి మొత్తం ఛార్జీ ₹{total} (పన్నులతో సహా):"
            elif lang in ("gu", "gujarati"):
                return f"ટ્રેન {train_no} ({cls_}) માટે કુલ ભાડું ₹{total} થાય છે:"
            elif lang in ("bn", "bengali"):
                return f"ট্রেন {train_no} ({cls_}) ক্লাসের জন্য মোট ভাড়া ₹{total}:"
            elif lang in ("mr", "marathi"):
                return f"गाडी {train_no} ({cls_}) वर्गासाठी एकूण भाडे ₹{total} आहे:"
            elif lang in ("hi", "hindi", "hinglish"):
                return f"ट्रेन {train_no} ({cls_}) का कुल किराया ₹{total} है (जीएसटी सहित):"
            else:
                return f"Estimated distance-based fare for Train {train_no} ({cls_}) is ₹{total} (inclusive of GST):"

        # 6. DOCUMENT DROP REQUEST SYNTHESIS
        elif card_type == "DOCUMENT_DROP_REQUEST":
            if lang in ("ta", "tamil"):
                return "தயவுசெய்து உங்கள் மாற்றுத்திறனாளி / முதியோர் சலுகை சான்றிதழ் அல்லது ஆதார் அட்டையை கீழே உள்ள பெட்டியில் பதிவேற்றவும்."
            elif lang in ("te", "telugu"):
                return "దయచేసి మీ వికలాంగుల / సీనియర్ సిటిజన్ సర్టిఫికెట్ లేదా ఆధార్ కార్డును క్రింది బాక్స్‌లో అప్‌లోడ్ చేయండి."
            elif lang in ("gu", "gujarati"):
                return "કૃપા કરીને તમારું દિવ્યાંગ / સિનિયર સિટિઝન પ્રમાણપત્ર અથવા આધાર કાર્ડ નીચે અપલોડ કરો."
            elif lang in ("bn", "bengali"):
                return "অনুগ্রহ করে আপনার প্রতিবন্ধী / প্রবীণ নাগরিক শংসাপত্র বা আধার কার্ড নিচে আপলোড করুন।"
            elif lang in ("mr", "marathi"):
                return "कृपया आपले दिव्यांग / ज्येष्ठ नागरिक सवलत प्रमाणपत्र किंवा आधार कार्ड खाली अपलोड करा."
            elif lang in ("hi", "hindi", "hinglish"):
                return "कृपया अपना दिव्यांग / वरिष्ठ नागरिक रियायत प्रमाण पत्र या आधार कार्ड नीचे दिए गए बॉक्स में अपलोड करें।"
            else:
                return "Please upload your concession certificate (Divyangjan / Senior Citizen) or Aadhaar card in the drop zone below."

        # 7. POLICY / RAG ANSWER SYNTHESIS
        elif card_type == "POLICY_ANSWER" and card_data:
            summary = card_data.get("official_rule_summary", "")
            title = card_data.get("title", "IRCTC Policy")
            if lang in ("ta", "tamil"):
                return f"ரயில்வே அதிகாரப்பூர்வ விதி ({title}): {summary}"
            elif lang in ("te", "telugu"):
                return f"రైల్వే అధికారిక నిబంధన ({title}): {summary}"
            elif lang in ("gu", "gujarati"):
                return f"રેલ્વે સત્તાવાર નિયમ ({title}): {summary}"
            elif lang in ("bn", "bengali"):
                return f"রেলওয়ে অফিসিয়াল নিয়ম ({title}): {summary}"
            elif lang in ("mr", "marathi"):
                return f"रेल्वे अधिकृत नियम ({title}): {summary}"
            elif lang in ("hi", "hindi", "hinglish"):
                return f"रेलवे आधिकारिक नियम ({title}): {summary}"
            else:
                return f"Official Indian Railways Rule ({title}): {summary}"

        # 8. IRCTC BOOKING SYNTHESIS
        elif card_type == "IRCTC_BOOKING" and card_data:
            train_no = card_data.get("train_number", "")
            src = card_data.get("source_code", "")
            dst = card_data.get("destination_code", "")
            if lang in ("ta", "tamil"):
                return f"ரயில் {train_no} ({src} -> {dst}) முன்பதிவு செய்வதற்கு கீழே உள்ள தொடரவும் பொத்தானைக் கிளிக் செய்யவும்."
            elif lang in ("te", "telugu"):
                return f"రైలు {train_no} ({src} -> {dst}) టిక్కెట్ బుకింగ్ కోసం క్రింది బటన్‌పై క్లిక్ చేయండి."
            elif lang in ("gu", "gujarati"):
                return f"ટ્રેન {train_no} ({src} -> {dst}) ની ટિકિટ બુકિંગ માટે નીચેના બટન પર ક્લિક કરો."
            elif lang in ("bn", "bengali"):
                return f"ট্রেন {train_no} ({src} -> {dst}) টিকিট বুকিং করতে নিচের বাটনে ক্লিক করুন।"
            elif lang in ("mr", "marathi"):
                return f"गाडी {train_no} ({src} -> {dst}) चे तिकीट बुक करण्यासाठी खालील बटनावर क्लिक करा."
            elif lang in ("hi", "hindi", "hinglish"):
                return f"ट्रेन {train_no} ({src} -> {dst}) की टिकट बुकिंग के लिए आधिकारिक लिंक तैयार है। आगे बढ़ने के लिए बटन पर क्लिक करें।"
            else:
                return f"Official IRCTC booking checkout for Train {train_no} ({src} to {dst}) is ready. Click the button below to proceed."

        # Default conversational native greetings
        if lang in ("ta", "tamil"):
            return "வணக்கம்! நான் உங்கள் IRCTC ரயில்வே உதவியாளர். ரயில் இயங்கும் நிலை, PNR நிலை, டிக்கெட் முன்பதிவு அல்லது ரயில்வே விதிகள் பற்றி கேட்கலாம்."
        elif lang in ("te", "telugu"):
            return "నమస్కారం! నేను మీ IRCTC రైల్వే అసిస్టెంట్‌ని. రైలు స్థితి, PNR లేదా టిక్కెట్ నిబంధనల గురించి నన్ను అడగవచ్చు."
        elif lang in ("gu", "gujarati"):
            return "નમસ્તે! હું તમારો IRCTC રેલ્વે સહાયક છું. તમે ટ્રેનની સ્થિતિ, PNR અથવા ટિકિટ નિયમો વિશે પૂછી શકો છો."
        elif lang in ("bn", "bengali"):
            return "নমস্কার! আমি আপনার IRCTC রেলওয়ে সহকারী। আপনি ট্রেনের স্থিতি, PNR বা টিকিট নিয়ম সম্পর্কে জিজ্ঞাসা করতে পারেন।"
        elif lang in ("mr", "marathi"):
            return "नमस्कार! मी आपला IRCTC रेल्वे सहाय्यक आहे. आपण ट्रेन स्थिती, PNR किंवा तिकीट नियमांबद्दल विचारू शकता."
        elif lang in ("hi", "hindi", "hinglish"):
            return "नमस्ते! मैं आपका IRCTC रेलवे सहायक हूँ। आप ट्रेन की स्थिति, PNR, या टिकट नियमों के बारे में पूछ सकते हैं।"
        else:
            return "Hello! I am your IRCTC Railway Assistant. Ask me about train running status, PNR enquiry, seat availability, or booking rules."



synthesizer_agent = MultilingualSynthesizerAgent()
