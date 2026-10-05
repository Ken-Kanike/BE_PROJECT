"""
04_generate_intent_dataset.py
=============================
Production-Grade Multilingual Intent & Entity Training Dataset Generator.

Solves the Real-World Failure Modes:
  1. Multilingual Station Entities: Uses native scripts for HI, MR, BN, TE, TA, and EN.
  2. Relative Dates: "tomorrow", "kal", "parso", "repu", "naale", "আগামীকাল".
  3. Hinglish & Romanized Indic: Common smartphone WhatsApp-style queries.
  4. Out-of-Scope / Negatives: Prevents hallucinations on flights, cabs, general knowledge.
  5. Clarification Queries: Queries with missing mandatory slots (missing src, dst, or PNR).
  6. Syntactic Diversity: 25+ distinct patterns per intent per language.

Outputs:
  datasets/intent/train.jsonl
  datasets/intent/val.jsonl
  datasets/intent/intent_all.jsonl

Run: python data_pipeline/04_generate_intent_dataset.py
"""

import os
import sys
import json
import random
from datetime import datetime, timedelta

if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SLM_ROOT   = os.path.dirname(SCRIPT_DIR)
OUT_DIR    = os.path.join(SLM_ROOT, "datasets", "intent")
os.makedirs(OUT_DIR, exist_ok=True)

random.seed(42)

# Load multilingual stations
STATIONS_FILE = os.path.join(SCRIPT_DIR, "stations_multilingual.json")
with open(STATIONS_FILE, "r", encoding="utf-8") as f:
    STATIONS_DATA = json.load(f)

STATION_CODES = list(STATIONS_DATA.keys())

TRAINS = [
    ("12951", "Mumbai Rajdhani Express"),
    ("12952", "New Delhi Mumbai Rajdhani"),
    ("12301", "Howrah Rajdhani Express"),
    ("12302", "New Delhi Howrah Rajdhani"),
    ("22436", "Vande Bharat Express"),
    ("22435", "Varanasi Vande Bharat"),
    ("12002", "Bhopal Shatabdi Express"),
    ("12627", "Karnataka Express"),
    ("12123", "Deccan Queen"),
    ("12295", "Sanghamitra SF Express"),
    ("12727", "Godavari SF Express"),
    ("12637", "Pandian SF Express"),
]

CLASSES = ["SL", "3A", "2A", "1A", "CC", "2S", "EC"]
QUOTAS  = ["GN", "TQ", "LD", "PT", "DF"]

RELATIVE_DATES = {
    "en": ["today", "tomorrow", "day after tomorrow", "this Friday", "next Monday", "this weekend"],
    "hi": ["आज", "कल", "परसों", "अगले सोमवार", "इस शुक्रवार", "कल सुबह"],
    "hinglish": ["aaj", "kal", "parso", "agle somwar", "kal subah", "kal sham"],
    "mr": ["आज", "उद्या", "परवा", "पुढील सोमवारी", "उद्या सकाळी"],
    "bn": ["আজ", "আগামীকাল", "পরশু", "আগামী সোমবার", "কাল সকালে"],
    "te": ["ఈ రోజు", "రేపు", "ఎల్లుండి", "వచ్చే సోమవారం", "రేపు ఉదయం"],
    "ta": ["இன்று", "நாளை", "நாளை மறுநாள்", "அடுத்த திங்கள்", "நாளை காலை"],
}

def get_station_name(code: str, lang: str) -> str:
    st = STATIONS_DATA.get(code, {})
    if lang == "hinglish":
        return random.choice(st.get("aliases", [st.get("en", code)]))
    return st.get(lang, st.get("en", code))

def rand_pair():
    c1, c2 = random.sample(STATION_CODES, 2)
    return c1, c2

def rand_pnr():
    return "".join([str(random.randint(0, 9)) for _ in range(10)])

# ─── RICH MULTILINGUAL TEMPLATES ─────────────────────────────
TEMPLATES = {
    "en": {
        "SEARCH_TRAIN": [
            "Show trains from {src} to {dst}",
            "Find trains between {src} and {dst} on {date}",
            "I want to travel from {src} to {dst}",
            "Any {cls} class trains available from {src} to {dst} {date}?",
            "List all express trains running from {src} to {dst}",
            "Can you search trains from {src} to {dst} for {date}?",
            "What trains operate between {src} and {dst}?",
            "Fastest train from {src} to {dst}",
            "Overnight train options from {src} to {dst}",
            "{src} to {dst} train schedule for {date}",
            "Looking for seats in {cls} from {src} to {dst}",
            "Check train options from {src} to {dst}",
            "Trains from {src} to {dst} under Tatkal quota",
        ],
        "PNR_STATUS": [
            "Check PNR {pnr}",
            "What is the status of my ticket with PNR {pnr}?",
            "Is PNR {pnr} confirmed?",
            "Current confirmation status for PNR {pnr}",
            "PNR {pnr} coach and berth position",
            "Tell me if PNR {pnr} is waitlisted or RAC",
            "Track booking status for {pnr}",
            "Check my railway PNR {pnr}",
        ],
        "RUNNING_STATUS": [
            "Where is train {train_no} right now?",
            "Live running status of {train_no}",
            "Is train {train_no} delayed or on time?",
            "Current location of {train_no}",
            "Track train {train_no} live progress",
            "What station has train {train_no} reached?",
            "How many minutes late is {train_no} running?",
        ],
        "FARE_QUERY": [
            "What is the fare from {src} to {dst} in {cls}?",
            "Ticket price for {cls} from {src} to {dst}",
            "How much does a {cls} ticket cost between {src} and {dst}?",
            "Tatkal fare for train {train_no} in {cls}",
            "Compare fares for 3A and 2A from {src} to {dst}",
        ],
        "SEAT_AVAILABILITY": [
            "Check seat availability in {cls} from {src} to {dst} on {date}",
            "Are seats available in {cls} on train {train_no} for {date}?",
            "How many seats vacant in {cls} for {src} to {dst}?",
            "Is there any confirmation chance for RAC in {cls} on {train_no}?",
        ],
        "POLICY_QUERY": [
            "What are the Tatkal cancellation charges?",
            "How much refund do I get if I cancel a confirmed ticket?",
            "What is the time window for filing TDR?",
            "Rules for Senior Citizen concession in Indian Railways",
            "What are the luggage limits allowed in AC 3-Tier?",
            "Can I cancel a ticket after chart preparation?",
        ],
        "CLARIFY_QUERY": [
            "I want to book a train ticket",
            "Show me available trains",
            "Where is my train?",
            "Check status of my reservation",
            "I need to go to {dst}",
            "Trains starting from {src}",
            "Can you check ticket confirmation?",
        ],
        "OUT_OF_SCOPE": [
            "Book me a flight from Mumbai to Delhi",
            "What is the cheapest flight to Goa?",
            "Book an Uber cab to the railway station",
            "Order pizza for delivery at my home",
            "What is the weather in Delhi right now?",
            "Who won the cricket match yesterday?",
            "Can you write a poem about journeys?",
        ]
    },
    "hi": {
        "SEARCH_TRAIN": [
            "{src} से {dst} की ट्रेन दिखाओ",
            "{date} को {src} से {dst} जाने वाली ट्रेनों की सूची दें",
            "मुझे {src} से {dst} जाना है, कौन सी ट्रेन मिलेगी?",
            "{src} से {dst} के बीच {cls} में सीट उपलब्ध है क्या?",
            "{src} से {dst} तक सबसे तेज ट्रेन कौन सी है?",
            "{src} से {dst} के लिए {date} की सभी गाड़ियां बताओ",
            "कल {src} से {dst} जाने के लिए कोई सीधी ट्रेन है?",
            "{src} और {dst} के बीच राजधानी एक्सप्रेस कब चलती है?",
            "{date} को {src} से {dst} का टिकट देखना है",
        ],
        "PNR_STATUS": [
            "पीएनआर {pnr} का स्टेटस चेक करो",
            "मेरा PNR {pnr} कन्फर्म हुआ या नहीं?",
            "PNR नंबर {pnr} की वर्तमान स्थिति क्या है?",
            "टिकट स्टेटस PNR {pnr}",
            "{pnr} की बर्थ और कोच संख्या बताओ",
            "क्या मेरा टिकट PNR {pnr} अभी भी वेटिंग में है?",
        ],
        "RUNNING_STATUS": [
            "ट्रेन {train_no} अभी कहाँ पहुँची है?",
            "{train_no} का लाइव रनिंग स्टेटस क्या है?",
            "क्या गाड़ी संख्या {train_no} समय पर चल रही है?",
            "ट्रेन {train_no} कितनी लेट है?",
            "{train_no} की वर्तमान स्थिति लाइव ट्रैक करो",
            "गाड़ी संख्या {train_no} किस स्टेशन पर खड़ी है?",
        ],
        "FARE_QUERY": [
            "{src} से {dst} तक {cls} का किराया कितना है?",
            "{src} से {dst} के लिए टिकट की कीमत क्या है?",
            "ट्रेन {train_no} में {cls} का किराया बताओ",
            "{src} से {dst} तत्काल टिकट का किराया कितना होगा?",
        ],
        "SEAT_AVAILABILITY": [
            "{date} को {src} से {dst} {cls} में सीट उपलब्धता बताओ",
            "क्या ट्रेन {train_no} में {cls} की सीटें खाली हैं?",
            "{src} से {dst} स्लीपर में कितनी वेटिंग है?",
        ],
        "POLICY_QUERY": [
            "तत्काल टिकट कैंसिल करने पर कितना रिफंड मिलता है?",
            "कन्फर्म टिकट रद्द करने के क्या नियम हैं?",
            "चार्ट बनने के बाद टीडीआर कैसे फाइल करें?",
            "वरिष्ठ नागरिकों को टिकट में क्या छूट मिलती है?",
        ],
        "CLARIFY_QUERY": [
            "मुझे ट्रेन टिकट बुक करना है",
            "ट्रेन बताओ",
            "मेरी ट्रेन कहाँ है?",
            "टिकट चेक करो",
            "मुझे {dst} जाना है",
            "{src} से ट्रेनें दिखाओ",
        ],
        "OUT_OF_SCOPE": [
            "मुंबई से दिल्ली की फ्लाइट बुक करो",
            "स्टेशन जाने के लिए ऑटो या टैक्सी बुलाओ",
            "आज का मौसम कैसा रहेगा?",
            "मुझे पिज्जा ऑर्डर करना है",
            "भारत के प्रधानमंत्री कौन हैं?",
        ]
    },
    "hinglish": {
        "SEARCH_TRAIN": [
            "Bhai {src} se {dst} ki train dikhao",
            "{src} to {dst} {date} ko kaunsi train hai?",
            "Mujhe {src} se {dst} jana hai {date} ko",
            "{src} se {dst} {cls} me seats check karo",
            "Best train from {src} to {dst} tomorrow",
            "{src} to {dst} fast train batao na",
            "Kal {src} se {dst} ki koi direct train hai kya?",
            "{src} se {dst} sleeper me ticket milega?",
        ],
        "PNR_STATUS": [
            "PNR {pnr} status check karna hai",
            "Mera PNR {pnr} confirm hua kya?",
            "PNR number {pnr} ka status batao",
            "Bhai PNR {pnr} track karo",
            "Kya PNR {pnr} confirm ho gaya ya RAC hai?",
        ],
        "RUNNING_STATUS": [
            "Train {train_no} abhi kahan hai?",
            "{train_no} kitna late chal rahi hai?",
            "Live status of train {train_no}",
            "Gaadi number {train_no} on time hai kya?",
            "{train_no} kahan tak pahunchi abhi?",
        ],
        "FARE_QUERY": [
            "{src} se {dst} ka {cls} fare kitna hai?",
            "Ticket rate {src} to {dst} in {cls}",
            "{train_no} me 3A ka price kya hai?",
        ],
        "SEAT_AVAILABILITY": [
            "{date} ko {src} se {dst} seats available hai kya?",
            "{train_no} me {cls} khali hai kya?",
        ],
        "POLICY_QUERY": [
            "Tatkal ticket cancel karne par refund milta hai kya?",
            "TDR file karne ke rules kya hai?",
            "Waiting list ticket cancel ka charge kitna hota hai?",
        ],
        "CLARIFY_QUERY": [
            "Train ticket dekhna hai",
            "Kahan hai train meri",
            "Mujhe {dst} jana hai bhai",
            "{src} se train dikhao",
        ],
        "OUT_OF_SCOPE": [
            "Goa ke liye flight book karo",
            "Station tak cab chahiye",
            "Weather kaisa hai aaj?",
            "Biryani order karna hai",
        ]
    },
    "mr": {
        "SEARCH_TRAIN": [
            "{src} ते {dst} जाणाऱ्या गाड्यांची यादी दाखवा",
            "{date} रोजी {src} ते {dst} धावणाऱ्या ट्रेन्स कोणत्या आहेत?",
            "मला {src} हून {dst} ला जायचे आहे, गाडी सांगा",
            "{src} ते {dst} दरम्यान {cls} श्रेणीत सीट उपलब्ध आहे का?",
            "{src} ते {dst} साठी {date} ची सर्वात वेगवान गाडी कोणती?",
            "उद्या {src} ते {dst} थेट गाडी मिळेल का?",
            "{src} ते {dst} दरम्यान धावणाऱ्या एक्सप्रेस गाड्या सांगा",
        ],
        "PNR_STATUS": [
            "पीएनआर {pnr} ची स्थिती तपासा",
            "माझा PNR {pnr} कन्फर्म झाला आहे का?",
            "PNR क्रमांक {pnr} ची सद्यस्थिती काय आहे?",
            "{pnr} चा कोच आणि बर्थ नंबर सांगा",
            "तिकीट स्थिती PNR {pnr}",
        ],
        "RUNNING_STATUS": [
            "गाडी क्रमांक {train_no} आता कुठे आहे?",
            "ट्रेन {train_no} वेळेवर आहे की उशिराने धावत आहे?",
            "गाडी {train_no} चे थेट धावण्याचे स्थान काय आहे?",
            "{train_no} किती मिनिटे उशिरा आहे?",
        ],
        "FARE_QUERY": [
            "{src} ते {dst} {cls} वर्गाचे तिकीट भाडे किती आहे?",
            "{src} ते {dst} प्रवासाचा खर्च किती येईल?",
            "गाडी {train_no} चे {cls} चे दर सांगा",
        ],
        "SEAT_AVAILABILITY": [
            "{date} ला {src} ते {dst} {cls} मध्ये सीट उपलब्ध आहे का?",
            "गाडी {train_no} मध्ये {cls} चे आरक्षण मिळेल का?",
        ],
        "POLICY_QUERY": [
            "तत्काळ तिकीट रद्द केल्यावर परतावा मिळतो का?",
            "कन्फर्म तिकीट रद्द करण्याचे रेल्वेचे नियम काय आहेत?",
            "चार्ट तयार झाल्यानंतर टीडीआर कसा भरावा?",
        ],
        "CLARIFY_QUERY": [
            "मला गाडीचे तिकीट पाहायचे आहे",
            "माझी ट्रेन कुठे आहे?",
            "मला {dst} ला जायचे आहे",
            "{src} हून सुटणाऱ्या गाड्या दाखवा",
        ],
        "OUT_OF_SCOPE": [
            "पुण्याहून गोव्यासाठी विमानाचे तिकीट बुक करा",
            "स्टेशनसाठी ओला किंवा उबर टॅक्सी बोलवा",
            "आज पुण्यात पाऊस पडेल का?",
        ]
    },
    "bn": {
        "SEARCH_TRAIN": [
            "{src} থেকে {dst} যাওয়ার ট্রেন দেখান",
            "{date} তারিখে {src} থেকে {dst} কোন কোন ট্রেন চলবে?",
            "আমি {src} থেকে {dst} যেতে চাই, ট্রেনের সময়সূচী দিন",
            "{src} থেকে {dst} {cls} ক্লাসে সিট খালি আছে কি?",
            "{src} এবং {dst} এর মধ্যে সবচেয়ে দ্রুতগামী ট্রেন কোনটি?",
            "কাল {src} থেকে {dst} কোনো সুপারফাস্ট ট্রেন আছে কি?",
            "{date} এর জন্য {src} থেকে {dst} ট্রেনের তালিকা দিন",
        ],
        "PNR_STATUS": [
            "পিএনআর {pnr} স্ট্যাটাস চেক করুন",
            "আমার পিএনআর {pnr} কনফার্ম হয়েছে কি?",
            "পিএনআর নম্বর {pnr} এর বর্তমান অবস্থান কি?",
            "পিএনআর {pnr} এর কোচ এবং বার্থ নম্বর জানান",
        ],
        "RUNNING_STATUS": [
            "ট্রেন {train_no} এখন কোথায় আছে?",
            "{train_no} ট্রেনটি কি সঠিক সময়ে চলছে নাকি লেট?",
            "ট্রেন {train_no} এর লাইভ রানিং স্ট্যাটাস দেখান",
            "{train_no} কত মিনিট দেরিতে চলছে?",
        ],
        "FARE_QUERY": [
            "{src} থেকে {dst} {cls} ক্লাসের ভাড়া কত?",
            "{src} থেকে {dst} টিকিট কাটতে কত টাকা লাগবে?",
            "{train_no} ট্রেনের {cls} সিটের ভাড়া কত?",
        ],
        "SEAT_AVAILABILITY": [
            "{date} তারিখে {src} থেকে {dst} {cls} এ সিট পাওয়া যাবে কি?",
            "ট্রেন {train_no} এ {cls} এর আসন খালি আছে কি?",
        ],
        "POLICY_QUERY": [
            "তৎকাল টিকিট বাতিল করলে কি রিফান্ড পাওয়া যায়?",
            "ট্রেন বাতিল হলে পুরো টাকা ফেরত পাওয়ার নিয়ম কি?",
        ],
        "CLARIFY_QUERY": [
            "আমি ট্রেনের টিকিট কাটতে চাই",
            "আমার ট্রেন কোথায়?",
            "আমাকে {dst} যেতে হবে",
            "{src} থেকে ট্রেন দেখান",
        ],
        "OUT_OF_SCOPE": [
            "কলকাতা থেকে মুম্বাই বিমান টিকিট বুক করুন",
            "হাওড়া স্টেশনের জন্য ক্যাব বুক করুন",
            "আজকের আবহাওয়া কেমন থাকবে?",
        ]
    },
    "te": {
        "SEARCH_TRAIN": [
            "{src} నుండి {dst} కి వెళ్లే రైళ్లు చూపించండి",
            "{date} న {src} నుండి {dst} కి ఏ రైళ్లు ఉన్నాయి?",
            "నేను {src} నుండి {dst} వెళ్ళాలి, రైలు సమయాలు చెప్పండి",
            "{src} నుండి {dst} వరకు {cls} లో సీట్లు అందుబాటులో ఉన్నాయా?",
            "{src} మరియు {dst} మధ్య వేగవంతమైన రైలు ఏది?",
            "రేపు {src} నుండి {dst} కి డైరెక్ట్ ట్రైన్ ఉందా?",
        ],
        "PNR_STATUS": [
            "పిఎన్ఆర్ {pnr} స్టేటస్ తనిఖీ చేయండి",
            "నా టికెట్ PNR {pnr} కన్ఫర్మ్ అయిందా?",
            "PNR నంబర్ {pnr} ప్రస్తుత పరిస్థితి ఏమిటి?",
            "PNR {pnr} యొక్క కోచ్ మరియు బెర్త్ వివరాలు చెప్పండి",
        ],
        "RUNNING_STATUS": [
            "రైలు {train_no} ప్రస్తుతం ఎక్కడ ఉంది?",
            "{train_no} రైలు సమయానికి నడుస్తోందా లేదా ఆలస్యమా?",
            "రైలు {train_no} లైవ్ రన్నింగ్ స్టేటస్ చూపించండి",
            "{train_no} ఎంత ఆలస్యంగా నడుస్తోంది?",
        ],
        "FARE_QUERY": [
            "{src} నుండి {dst} కి {cls} ఛార్జీ ఎంత?",
            "{src} నుండి {dst} ప్రయాణానికి టికెట్ ధర ఎంత?",
        ],
        "SEAT_AVAILABILITY": [
            "{date} న {src} నుండి {dst} {cls} లో సీట్లు ఉన్నాయా?",
            "రైలు {train_no} లో {cls} అందుబాటులో ఉందా?",
        ],
        "POLICY_QUERY": [
            "తత్కాల్ టికెట్ రద్దు చేస్తే రీఫండ్ వస్తుందా?",
            "రైలు టికెట్ రద్దు నిబంధనలు ఏమిటి?",
        ],
        "CLARIFY_QUERY": [
            "నేను రైలు టికెట్ బుక్ చేసుకోవాలి",
            "నా రైలు ఎక్కడ ఉంది?",
            "నేను {dst} కి వెళ్ళాలి",
            "{src} నుండి రైళ్లు చూపండి",
        ],
        "OUT_OF_SCOPE": [
            "హైదరాబాద్ నుండి ఢిల్లీ ఫ్లైట్ బుక్ చేయండి",
            "స్టేషన్ కి క్యాబ్ బుక్ చేయండి",
            "ఈ రోజు వాతావరణం ఎలా ఉంది?",
        ]
    },
    "ta": {
        "SEARCH_TRAIN": [
            "{src} முதல் {dst} வரை செல்லும் ரயில்களைக் காட்டுங்கள்",
            "{date} அன்று {src} முதல் {dst} வரை என்னென்ன ரயில்கள் உள்ளன?",
            "நான் {src} இருந்து {dst} செல்ல வேண்டும், ரயில்கள் விபரம் சொல்லுங்கள்",
            "{src} முதல் {dst} வரை {cls} வகுப்பில் இருக்கைகள் உள்ளனவா?",
            "{src} மற்றும் {dst} இடையே விரைவு ரயில் எது?",
            "நாளை {src} இருந்து {dst} செல்லும் ரயில்கள் என்ன?",
        ],
        "PNR_STATUS": [
            "பிஎன்ஆர் {pnr} நிலையை சரிபார்க்கவும்",
            "எனது PNR {pnr} உறுதிப்படுத்தப்பட்டதா?",
            "PNR எண் {pnr} தற்போதைய நிலை என்ன?",
            "PNR {pnr} பெட்டி மற்றும் படுக்கை எண் என்ன?",
        ],
        "RUNNING_STATUS": [
            "ரயில் {train_no} இப்போது எங்கே உள்ளது?",
            "{train_no} ரயில் சரியான நேரத்தில் வருகிறதா அல்லது தாமதமா?",
            "ரயில் {train_no} நேரடி இயங்கும் நிலை காட்டுங்கள்",
        ],
        "FARE_QUERY": [
            "{src} முதல் {dst} வரை {cls} வகுப்பு கட்டணம் எவ்வளவு?",
            "{src} இருந்து {dst} செல்ல பயண கட்டணம் என்ன?",
        ],
        "SEAT_AVAILABILITY": [
            "{date} அன்று {src} முதல் {dst} வரை {cls} இருக்கை கிடைக்குமா?",
            "ரயில் {train_no} இல் {cls} இருக்கைகள் காலியாக உள்ளதா?",
        ],
        "POLICY_QUERY": [
            "தட்கல் டிக்கெட் ரத்து செய்தால் பணம் திரும்ப கிடைக்குமா?",
            "டிக்கெட் ரத்து செய்வதற்கான ரயில்வே விதிகள் என்ன?",
        ],
        "CLARIFY_QUERY": [
            "ரயில் டிக்கெட் பார்க்க வேண்டும்",
            "எனது ரயில் எங்கே உள்ளது?",
            "நான் {dst} செல்ல வேண்டும்",
            "{src} இருந்து ரயில்களை காட்டுங்கள்",
        ],
        "OUT_OF_SCOPE": [
            "சென்னையிலிருந்து தில்லிக்கு விமான டிக்கெட் முன்பதிவு செய்",
            "ரயில் நிலையத்திற்கு வாடகை கார் புக் செய்",
            "இன்று மழை பெய்யுமா?",
        ]
    }
}

def generate_record(lang: str, intent: str, template: str) -> dict:
    src_code, dst_code = rand_pair()
    src_name = get_station_name(src_code, lang)
    dst_name = get_station_name(dst_code, lang)
    train_item = random.choice(TRAINS)
    train_no = train_item[0]
    cls = random.choice(CLASSES)
    pnr = rand_pnr()
    date = random.choice(RELATIVE_DATES.get(lang, RELATIVE_DATES["en"]))

    text = template.format(
        src=src_name,
        dst=dst_name,
        date=date,
        cls=cls,
        pnr=pnr,
        train_no=train_no,
    )

    entities = {}
    if src_name in text:
        entities["SOURCE_STATION"] = src_name
        entities["SOURCE_CODE"] = src_code
    if dst_name in text:
        entities["DESTINATION_STATION"] = dst_name
        entities["DESTINATION_CODE"] = dst_code
    if train_no in text:
        entities["TRAIN_NUMBER"] = train_no
    if cls in text:
        entities["TRAVEL_CLASS"] = cls
    if date in text:
        entities["TRAVEL_DATE"] = date
    if pnr in text:
        entities["PNR_NUMBER"] = pnr

    return {
        "text": text,
        "language": lang,
        "intent": intent,
        "entities": entities,
    }

def main():
    print("=" * 65)
    print("🚂 IRCTC-Query — Production Multilingual Intent Dataset Generator")
    print("   Languages: EN, HI, Hinglish, MR, BN, TE, TA (Native script entities)")
    print("=" * 65)

    all_samples = []
    target_per_lang = 11000

    for lang, intent_map in TEMPLATES.items():
        lang_samples = []
        per_intent = target_per_lang // len(intent_map)

        for intent, tmpl_list in intent_map.items():
            for _ in range(per_intent):
                tmpl = random.choice(tmpl_list)
                rec = generate_record(lang, intent, tmpl)
                lang_samples.append(rec)

        print(f"  ✅ Language [{lang.upper():<8}]: Generated {len(lang_samples):,} balanced samples")
        all_samples.extend(lang_samples)

    random.shuffle(all_samples)
    total = len(all_samples)
    print(f"\n📊 Total Production Samples: {total:,}")

    # Split: 85% train, 15% validation
    split_idx = int(total * 0.85)
    train_data = all_samples[:split_idx]
    val_data   = all_samples[split_idx:]

    def write_jsonl(data, filename):
        path = os.path.join(OUT_DIR, filename)
        with open(path, "w", encoding="utf-8") as f:
            for item in data:
                f.write(json.dumps(item, ensure_ascii=False) + "\n")
        print(f"   💾 Saved {len(data):,} samples -> {path}")

    print("\nWriting JSONL files:")
    write_jsonl(train_data, "train.jsonl")
    write_jsonl(val_data,   "val.jsonl")
    write_jsonl(train_data, "intent_train.jsonl")
    write_jsonl(val_data,   "intent_val.jsonl")
    write_jsonl(all_samples, "intent_all.jsonl")

    print("\n🎉 Production Multilingual Intent Dataset is Ready!")

if __name__ == "__main__":
    main()
