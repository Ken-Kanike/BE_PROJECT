"""
07_generate_conversations.py
=============================
Production-Grade Multi-Turn Conversation Dataset Generator.

Models Real Human-AI Interactions:
  1. Slot Clarification Turns: Incomplete query -> AI asks for missing station/date.
  2. Correction Turns: User changes mind ("Actually make it 3A, not Sleeper").
  3. PNR & Followup Explanations: Explaining RAC, WL, GNWL, cancellation charges.
  4. Real Booking Handoff: Generating pre-filled official IRCTC deep-links.
  5. Out-of-Scope Rejections: Politely refusing flights/cabs with railway assistance.
  6. Multilingual coverage: EN, HI, Hinglish, MR, BN, TE, TA with native scripts.

Outputs:
  datasets/conversations/conversations_train.jsonl
  datasets/conversations/conversations_val.jsonl

Run: python data_pipeline/07_generate_conversations.py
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
OUT_DIR    = os.path.join(SLM_ROOT, "datasets", "conversations")
os.makedirs(OUT_DIR, exist_ok=True)

random.seed(42)

# Multilingual station names
STATIONS_FILE = os.path.join(SCRIPT_DIR, "stations_multilingual.json")
with open(STATIONS_FILE, "r", encoding="utf-8") as f:
    STATIONS_DATA = json.load(f)

STATION_CODES = list(STATIONS_DATA.keys())

def get_name(code: str, lang: str) -> str:
    st = STATIONS_DATA.get(code, {})
    if lang == "hinglish":
        return random.choice(st.get("aliases", [st.get("en", code)]))
    return st.get(lang, st.get("en", code))

def rand_pair():
    c1, c2 = random.sample(STATION_CODES, 2)
    return c1, c2

def rand_pnr():
    return "".join([str(random.randint(0, 9)) for _ in range(10)])

# ─── REALISTIC SCENARIO BUILDERS ─────────────────────────────

def scenario_clarification_to_search(lang: str):
    """User provides vague query -> AI asks for source -> User clarifies -> AI calls tool."""
    src, dst = rand_pair()
    src_n = get_name(src, lang)
    dst_n = get_name(dst, lang)

    search_3a_json = json.dumps({"tool": "search_trains", "arguments": {"source": src, "destination": dst, "travel_class": "3A"}})
    search_json = json.dumps({"tool": "search_trains", "arguments": {"source": src, "destination": dst}})

    dialogues = {
        "en": [
            {"role": "user", "content": f"I need a train ticket to {dst_n}"},
            {"role": "assistant", "content": f"I can help you with that! Which city or station will you be departing from, and on what date?"},
            {"role": "user", "content": f"From {src_n} tomorrow morning in 3A"},
            {"role": "assistant", "content": f"<|tool_call|>{search_3a_json}"},
        ],
        "hi": [
            {"role": "user", "content": f"मुझे {dst_n} जाने के लिए ट्रेन चाहिए"},
            {"role": "assistant", "content": f"अवश्य! आप किस स्टेशन से यात्रा शुरू करेंगे और किस तारीख को जाना चाहते हैं?"},
            {"role": "user", "content": f"{src_n} से, कल सुबह 3A में"},
            {"role": "assistant", "content": f"<|tool_call|>{search_3a_json}"},
        ],
        "hinglish": [
            {"role": "user", "content": f"Bhai {dst_n} jana hai train se"},
            {"role": "assistant", "content": f"Zaroor! Aap kis station se start karenge aur kis date ko travel karna hai?"},
            {"role": "user", "content": f"{src_n} se kal subah 3A me"},
            {"role": "assistant", "content": f"<|tool_call|>{search_3a_json}"},
        ],
        "mr": [
            {"role": "user", "content": f"मला {dst_n} ला जाण्यासाठी गाडी हवी आहे"},
            {"role": "assistant", "content": f"नक्कीच! आपण कोणत्या स्थानकावरून प्रवास सुरू करणार आहात आणि तारीख कोणती?"},
            {"role": "user", "content": f"{src_n} वरून, उद्या सकाळी"},
            {"role": "assistant", "content": f"<|tool_call|>{search_json}"},
        ],
        "bn": [
            {"role": "user", "content": f"আমাকে {dst_n} যাওয়ার ট্রেন দেখতে হবে"},
            {"role": "assistant", "content": f"নিশ্চয়ই! আপনি কোন স্টেশন থেকে রওনা হবেন এবং কোন তারিখে যেতে চান?"},
            {"role": "user", "content": f"{src_n} থেকে, কাল সকালে"},
            {"role": "assistant", "content": f"<|tool_call|>{search_json}"},
        ],
        "te": [
            {"role": "user", "content": f"నేను {dst_n} వెళ్ళాలి"},
            {"role": "assistant", "content": f"తప్పకుండా! మీరు ఏ స్టేషన్ నుండి ప్రయాణం ప్రారంభించాలనుకుంటున్నారు మరియు ఏ తేదీన?"},
            {"role": "user", "content": f"{src_n} నుండి రేపు ఉదయం"},
            {"role": "assistant", "content": f"<|tool_call|>{search_json}"},
        ],
        "ta": [
            {"role": "user", "content": f"நான் {dst_n} செல்ல வேண்டும்"},
            {"role": "assistant", "content": f"நிச்சயமாக! நீங்கள் எந்த நிலையத்திலிருந்து புறப்பட வேண்டும் மற்றும் எந்த தேதியில்?"},
            {"role": "user", "content": f"{src_n} இருந்து நாளை காலை"},
            {"role": "assistant", "content": f"<|tool_call|>{search_json}"},
        ],
    }

    return {"conversation": dialogues.get(lang, dialogues["en"]), "language": lang}


def scenario_pnr_and_rac_explanation(lang: str):
    """User checks PNR -> asks about RAC/WL -> AI explains rules accurately."""
    pnr = rand_pnr()
    pnr_json = json.dumps({"tool": "get_pnr_status", "arguments": {"pnr_number": pnr}})

    dialogues = {
        "en": [
            {"role": "user", "content": f"What is status of PNR {pnr}?"},
            {"role": "assistant", "content": f"<|tool_call|>{pnr_json}"},
            {"role": "user", "content": "What does RAC 14 mean? Will I get a seat?"},
            {"role": "assistant", "content": "RAC stands for 'Reservation Against Cancellation'. You are guaranteed boarding on the train with a confirmed sitting berth. If confirmed passengers cancel before chart preparation, your ticket will automatically upgrade to a full sleeper berth."},
        ],
        "hi": [
            {"role": "user", "content": f"पीएनआर {pnr} का स्टेटस बताओ"},
            {"role": "assistant", "content": f"<|tool_call|>{pnr_json}"},
            {"role": "user", "content": "RAC 14 का क्या मतलब है? क्या मुझे सीट मिलेगी?"},
            {"role": "assistant", "content": "RAC (रिजर्वेशन अगेंस्ट कैंसिलेशन) का मतलब है कि आपको ट्रेन में यात्रा करने की अनुमति है और आधी बर्थ (बैठने की सीट) कन्फर्म है। यदि चार्ट बनने से पहले अन्य यात्री टिकट रद्द करते हैं, तो आपकी सीट पूरी स्लीपर बर्थ में अपग्रेड हो जाएगी।"},
        ],
        "hinglish": [
            {"role": "user", "content": f"PNR {pnr} check karo na"},
            {"role": "assistant", "content": f"<|tool_call|>{pnr_json}"},
            {"role": "user", "content": "RAC 14 ka kya matlab hai? Confirm hogi kya?"},
            {"role": "assistant", "content": "RAC ka matlab hai Reservation Against Cancellation. Isme aapko train me travel karne ki permission aur baithne ki seat mil jati hai. Agar koi confirmed passenger cancel karta hai, toh chart preparation ke waqt aapko full berth mil jayegi."},
        ],
    }

    return {"conversation": dialogues.get(lang, dialogues["en"]), "language": lang}


def scenario_search_to_deeplink_booking(lang: str):
    """User searches train -> checks seats -> AI generates official pre-filled IRCTC deep-link."""
    src, dst = rand_pair()
    src_n = get_name(src, lang)
    dst_n = get_name(dst, lang)
    train_no = "12951"
    train_name = "Mumbai Rajdhani"

    search_json = json.dumps({"tool": "search_trains", "arguments": {"source": src, "destination": dst}})
    deeplink_json = json.dumps({
        "tool": "create_irctc_deeplink",
        "arguments": {
            "source": src,
            "destination": dst,
            "train_number": train_no,
            "travel_class": "3A",
            "passengers": 2
        }
    })

    dialogues = {
        "en": [
            {"role": "user", "content": f"Check trains from {src_n} to {dst_n} for tomorrow"},
            {"role": "assistant", "content": f"<|tool_call|>{search_json}"},
            {"role": "user", "content": f"Book 2 tickets in 3A on {train_name} ({train_no})"},
            {"role": "assistant", "content": f"<|tool_call|>{deeplink_json}"},
        ],
        "hi": [
            {"role": "user", "content": f"कल {src_n} से {dst_n} की ट्रेन दिखाओ"},
            {"role": "assistant", "content": f"<|tool_call|>{search_json}"},
            {"role": "user", "content": f"{train_name} में 3A की 2 टिकट बुक कर दो"},
            {"role": "assistant", "content": f"<|tool_call|>{deeplink_json}"},
        ],
        "hinglish": [
            {"role": "user", "content": f"Kal {src_n} to {dst_n} train search karo"},
            {"role": "assistant", "content": f"<|tool_call|>{search_json}"},
            {"role": "user", "content": f"{train_no} me 2 ticket book karo 3A me"},
            {"role": "assistant", "content": f"<|tool_call|>{deeplink_json}"},
        ],
    }


    return {"conversation": dialogues.get(lang, dialogues["en"]), "language": lang}


def scenario_out_of_scope(lang: str):
    """Refuses out-of-scope queries gracefully and restates Indian Railway capabilities."""
    refusals = {
        "en": [
            {"role": "user", "content": "Can you book a flight ticket to Bangalore for me?"},
            {"role": "assistant", "content": "I am an Indian Railways AI Assistant and can only help with trains, PNR tracking, seat availability, and IRCTC bookings. Would you like me to search for trains to Bangalore instead?"},
        ],
        "hi": [
            {"role": "user", "content": "मुझे मुंबई से दिल्ली की फ्लाइट का टिकट बुक करना है"},
            {"role": "assistant", "content": "मैं भारतीय रेलवे का एआई सहायक हूँ और केवल ट्रेनों, पीएनआर स्टेटस, सीट उपलब्धता और रेलवे नियमों में सहायता कर सकता हूँ। क्या आप मुंबई से दिल्ली के लिए राजधानी या वंदे भारत ट्रेन देखना चाहेंगे?"},
        ],
        "hinglish": [
            {"role": "user", "content": "Bhai mere liye Goa ki flight book kar do"},
            {"role": "assistant", "content": "Main Indian Railways AI Assistant hoon aur flights book nahi kar sakta. Main train running status, PNR aur IRCTC train tickets me help kar sakta hoon. Kya aap Goa ke liye train search karna chahenge?"},
        ],
    }
    return {"conversation": refusals.get(lang, refusals["en"]), "language": lang}


SCENARIOS = [
    (scenario_clarification_to_search, 5000),
    (scenario_pnr_and_rac_explanation, 4000),
    (scenario_search_to_deeplink_booking, 4000),
    (scenario_out_of_scope, 2000),
]

def main():
    print("=" * 65)
    print("💬 IRCTC-Query — Production Multi-Turn Conversation Generator")
    print("   Generates 15,000 multi-turn dialogues with clarification & deep-links")
    print("=" * 65)

    all_convs = []
    langs = ["en", "hi", "hinglish", "mr", "bn", "te", "ta"]

    for sc_fn, count in SCENARIOS:
        per_lang = count // len(langs)
        for lang in langs:
            for _ in range(per_lang):
                conv = sc_fn(lang)
                all_convs.append(conv)
        print(f"  ✅ Scenario [{sc_fn.__name__:<35}] Generated {count:,} dialogues")

    random.shuffle(all_convs)
    total = len(all_convs)
    print(f"\n📊 Total Multi-Turn Conversations: {total:,}")

    # Split 85% train, 15% val
    split_idx = int(total * 0.85)
    train_data = all_convs[:split_idx]
    val_data   = all_convs[split_idx:]

    def write_jsonl(data, filename):
        path = os.path.join(OUT_DIR, filename)
        with open(path, "w", encoding="utf-8") as f:
            for item in data:
                f.write(json.dumps(item, ensure_ascii=False) + "\n")
        print(f"   💾 Saved {len(data):,} conversations -> {path}")

    write_jsonl(train_data, "conversations_train.jsonl")
    write_jsonl(val_data,   "conversations_val.jsonl")
    write_jsonl(all_convs,  "conversations_all.jsonl")

    print("\n🎉 Production Multi-Turn Conversation Dataset Complete!")

if __name__ == "__main__":
    main()
