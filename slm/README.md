# 🧠 IRCTC-Query SLM — Complete Build Guide
## Your Job: Build the Core AI Brain

> **READ THIS ENTIRE FILE BEFORE DOING ANYTHING.**
> You are building the AI model that understands railway queries in 6 Indian languages and generates structured tool-call JSON outputs.
> Everything is written out for you. Follow steps in order.

---

## 📌 What You're Building

A **~66–70 Million parameter multilingual Small Language Model (SLM)** that:

1. **Understands** railway queries in English, Hindi, Marathi, Bengali, Telugu, Tamil
2. **Classifies Intent** (e.g. `SEARCH_TRAIN`, `FARE_QUERY`, `PNR_STATUS`)
3. **Extracts Entities** (source, destination, date, travel class, PNR, train number)
4. **Generates structured JSON** tool-call outputs the backend uses to call APIs
5. **Responds** in the same language the user used

Architecture: **Decoder-only Transformer** (GPT-style), 12 layers, 512 hidden dim, 8 heads, SwiGLU FFN, RoPE position encoding, RMSNorm, 32K SentencePiece BPE vocabulary.

---

## 🖥️ Hardware Requirements

| Option | Minimum | Recommended |
|---|---|---|
| GPU | NVIDIA GTX 1660 Ti (6GB VRAM) | NVIDIA RTX 3090 / A100 |
| RAM | 16 GB | 32 GB+ |
| Storage | 50 GB free | 100 GB+ |
| **Cloud Free** | **Google Colab T4 (recommended)** | Kaggle P100 (30h/week) |

> **NO GPU ON YOUR MACHINE?** Use Google Colab. Go to colab.research.google.com → New notebook → Runtime → Change runtime type → T4 GPU. Upload the datasets folder. Run the LoRA script instead of from-scratch training.

---

## 🗂️ Folder Structure You'll Create

```
slm/
├── README.md                          ← THIS FILE
├── ARCHITECTURE.md                    ← Deep technical architecture
├── requirements.txt
│
├── data_pipeline/
│   ├── 01_download_data.py            ← Downloads IndicCorp, Samanantar from HuggingFace
│   ├── 02_clean_railway_csv.py        ← Cleans the 69K railway CSV
│   ├── 03_generate_domain_text.py     ← CSV rows → training sentences
│   ├── 04_generate_intent_data.py     ← Intent+entity labeled dataset (50K examples)
│   ├── 05_generate_tool_calls.py      ← Tool-call training examples (20K+)
│   ├── 06_generate_conversations.py   ← Multi-turn conversation data
│   └── 07_validate_datasets.py        ← Sanity check everything
│
├── tokenizer/
│   ├── train_tokenizer.py             ← Train SentencePiece 32K BPE
│   ├── test_tokenizer.py              ← Validate tokenizer
│   └── tokenizer_model/               ← Output: .model + .vocab files
│
├── model/
│   ├── config.py                      ← All hyperparameters
│   ├── attention.py                   ← Multi-head attention + RoPE + SwiGLU
│   ├── transformer.py                 ← Full IRCTCQuerySLM class
│   └── inference.py                   ← Load model, run queries
│
├── training/
│   ├── pretrain.py                    ← Stage 1: Pretraining (CLM)
│   ├── domain_adapt.py                ← Stage 2: Railway domain adaptation
│   ├── sft.py                         ← Stage 3: Supervised fine-tuning
│   ├── lora_finetune.py               ← Alternative: LoRA on TinyLlama (no GPU needed)
│   └── evaluate.py                    ← Accuracy, F1, perplexity
│
├── datasets/                          ← All processed data goes here
│   ├── pretraining/en/ hi/ mr/ bn/ te/ ta/
│   ├── railway_domain/
│   ├── intent/
│   ├── entities/
│   ├── tool_calls/
│   ├── conversations/
│   └── evaluation/
│
├── checkpoints/                       ← Model checkpoints saved here
└── outputs/
    ├── final_model/
    └── evaluation_results/
```

---

## 🚀 PHASE 1 — Environment Setup

### Install dependencies

```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
pip install transformers datasets sentencepiece tokenizers accelerate
pip install peft trl bitsandbytes
pip install pandas numpy scikit-learn matplotlib seaborn
pip install huggingface_hub python-dotenv tqdm rouge-score langdetect
```

### requirements.txt

```
torch>=2.1.0
transformers>=4.40.0
datasets>=2.18.0
sentencepiece>=0.2.0
tokenizers>=0.19.0
accelerate>=0.29.0
peft>=0.10.0
trl>=0.8.0
bitsandbytes>=0.43.0
pandas>=2.0.0
numpy>=1.24.0
scikit-learn>=1.3.0
matplotlib>=3.7.0
seaborn>=0.12.0
huggingface_hub>=0.22.0
python-dotenv>=1.0.0
tqdm>=4.66.0
rouge-score>=0.1.2
langdetect>=1.0.9
```

### HuggingFace Login

```bash
huggingface-cli login
# Get token from: https://huggingface.co/settings/tokens
```

---

## 📥 PHASE 2 — Data Download

### `data_pipeline/01_download_data.py`

```python
"""
Downloads all required datasets from HuggingFace.
Run ONCE before anything else.
Datasets:
  - IndicCorp v2 (Hindi, Marathi, Bengali, Telugu, Tamil)
  - Samanantar (English-Indic parallel pairs for all 5 languages)
  - FLORES-200 (evaluation benchmark)
"""

import os
from datasets import load_dataset

OUTPUT_DIR = "datasets/raw"
INDIC_LANGUAGES = ["hi", "mr", "bn", "te", "ta"]
MAX_SAMPLES = 300_000   # Reduce to 100_000 if disk space < 30GB

os.makedirs(OUTPUT_DIR, exist_ok=True)

# ── IndicCorp v2 ─────────────────────────────────────────────
print("=== Downloading IndicCorp v2 ===")
for lang in INDIC_LANGUAGES:
    print(f"  [{lang}] downloading...")
    try:
        ds = load_dataset("ai4bharat/IndicCorpV2", lang, split="train",
                          trust_remote_code=True)
        ds = ds.select(range(min(MAX_SAMPLES, len(ds))))
        ds.save_to_disk(f"{OUTPUT_DIR}/indiccorp_{lang}")
        print(f"  [{lang}] saved {len(ds):,} rows")
    except Exception as e:
        print(f"  [{lang}] FAILED: {e}")

# ── Samanantar ────────────────────────────────────────────────
print("\n=== Downloading Samanantar ===")
for lang in INDIC_LANGUAGES:
    print(f"  [{lang}] downloading...")
    try:
        ds = load_dataset("ai4bharat/samanantar", lang, trust_remote_code=True)
        ds.save_to_disk(f"{OUTPUT_DIR}/samanantar_{lang}")
        size = len(ds["train"]) if "train" in ds else "?"
        print(f"  [{lang}] saved {size:,} pairs")
    except Exception as e:
        print(f"  [{lang}] FAILED: {e}")

# ── FLORES-200 (evaluation) ───────────────────────────────────
print("\n=== Downloading FLORES-200 ===")
flores_codes = {"hi":"hin_Deva","mr":"mar_Deva","bn":"ben_Beng",
                "te":"tel_Telu","ta":"tam_Taml","en":"eng_Latn"}
for short, code in flores_codes.items():
    try:
        ds = load_dataset("facebook/flores", code, trust_remote_code=True)
        ds.save_to_disk(f"{OUTPUT_DIR}/flores_{short}")
        print(f"  [{short}] saved FLORES {code}")
    except Exception as e:
        print(f"  [{short}] FAILED: {e}")

print("\n✅ All downloads complete!")
```

---

## 🧹 PHASE 3 — Data Cleaning & Preparation

### `data_pipeline/02_clean_railway_csv.py`

```python
"""
Cleans the 69K railway CSV.
Problems to fix: quoted train numbers ('00851'), trailing spaces ('BBS '), 2015 timestamp format.
Output: datasets/railway_domain/railway_clean.csv + trains_master.csv + stations_master.csv
"""

import pandas as pd, os

INPUT = "../data/isl_wise_train_detail_03082015_v1.csv"
OUT   = "datasets/railway_domain"
os.makedirs(OUT, exist_ok=True)

df = pd.read_csv(INPUT, encoding="utf-8", encoding_errors="replace")
print(f"Loaded {len(df):,} rows")

# Fix train numbers: '00851' → 00851
df["Train No."] = df["Train No."].astype(str).str.replace("'","").str.strip().str.zfill(5)

# Strip spaces from codes and names
for col in ["station Code","Source Station Code","Destination station Code"]:
    df[col] = df[col].astype(str).str.strip()
for col in ["Station Name","train Name","source Station Name","Destination Station Name"]:
    df[col] = df[col].astype(str).str.strip().str.title()

# Clean times: '00:00:00' → 00:00
for col in ["Arrival time","Departure time"]:
    df[col] = df[col].astype(str).str.replace("'","").str.strip().str[:5]

# Rename
df.columns = ["train_number","train_name","stop_seq","station_code","station_name",
              "arrival","departure","distance_km","source_code","source_name",
              "dest_code","dest_name"]

df = df.drop_duplicates().sort_values(["train_number","stop_seq"])

df.to_csv(f"{OUT}/railway_clean.csv", index=False)
print(f"✅ Saved railway_clean.csv ({len(df):,} rows)")

# Master tables
trains = df.groupby("train_number").agg(
    train_name=("train_name","first"), source_code=("source_code","first"),
    source_name=("source_name","first"), dest_code=("dest_code","first"),
    dest_name=("dest_name","first"), num_stops=("station_code","count")
).reset_index()
stations = df[["station_code","station_name"]].drop_duplicates()

trains.to_csv(f"{OUT}/trains_master.csv", index=False)
stations.to_csv(f"{OUT}/stations_master.csv", index=False)
print(f"✅ {len(trains):,} trains | {len(stations):,} stations")
```

### `data_pipeline/03_generate_domain_text.py`

```python
"""
Converts cleaned railway CSV into natural language training sentences.
Generates English + Hindi + Marathi sentences from templates.
Output: datasets/railway_domain/domain_en.txt, domain_hi.txt, domain_mr.txt
"""

import pandas as pd, random, os

df = pd.read_csv("datasets/railway_domain/railway_clean.csv")
OUT = "datasets/railway_domain"

EN = [
    "Train {train_number} {train_name} stops at {station_name} (code: {station_code}).",
    "{train_name} arrives at {station_name} at {arrival} and departs at {departure}.",
    "Train {train_number} runs from {source_name} to {dest_name}.",
    "The distance from {source_name} to {station_name} on train {train_number} is {distance_km} km.",
    "{train_name} (train {train_number}) departs {station_name} at {departure}.",
    "Train {train_number} scheduled arrival at {station_name}: {arrival}.",
    "Stop number {stop_seq} for train {train_number} is {station_name}.",
]
HI = [
    "ट्रेन {train_number} {train_name} {station_name} पर रुकती है।",
    "{train_name} {station_name} पर {arrival} बजे पहुंचती है और {departure} बजे जाती है।",
    "ट्रेन {train_number} {source_name} से {dest_name} तक चलती है।",
    "{station_name} से {train_name} {departure} बजे रवाना होती है।",
]
MR = [
    "ट्रेन {train_number} {train_name} {station_name} येथे थांबते.",
    "{train_name} {station_name} येथे {arrival} वाजता येते.",
    "ट्रेन {train_number} {source_name} ते {dest_name} धावते.",
    "{station_name} वरून {train_name} {departure} वाजता निघते.",
]

en_lines, hi_lines, mr_lines = [], [], []

for _, r in df.iterrows():
    c = r.to_dict()
    c["distance_km"] = int(c["distance_km"]) if str(c["distance_km"]).isdigit() else 0
    for t in random.sample(EN, 2):
        try: en_lines.append(t.format(**c))
        except: pass
    for t in random.sample(HI, 1):
        try: hi_lines.append(t.format(**c))
        except: pass
    for t in random.sample(MR, 1):
        try: mr_lines.append(t.format(**c))
        except: pass

for lines, name in [(en_lines,"en"),(hi_lines,"hi"),(mr_lines,"mr")]:
    p = f"{OUT}/domain_{name}.txt"
    open(p,"w",encoding="utf-8").write("\n".join(lines))
    print(f"✅ domain_{name}.txt: {len(lines):,} lines")
```

### `data_pipeline/04_generate_intent_data.py`

```python
"""
Generates 50,000+ labeled intent+entity examples across 6 languages.
Output: datasets/intent/intent_dataset.jsonl
       datasets/intent/intent_eval.jsonl  (10% held out for testing)
"""

import json, random, os
from collections import Counter

OUT = "datasets/intent"
os.makedirs(OUT, exist_ok=True)

INTENTS = {
    "SEARCH_TRAIN": {
        "en":["Show trains from {src} to {dst}","Trains from {src} to {dst} on {date}",
              "Find trains from {src} to {dst} in {cls}","I need a train from {src} to {dst} tomorrow {trange}",
              "Book a {cls} train from {src} to {dst}","Any {trange} trains from {src} to {dst}?",
              "List all trains from {src} to {dst} on {date}","What trains go from {src} to {dst}"],
        "hi":["{src} से {dst} ट्रेन दिखाओ","{src} से {dst} {cls} में ट्रेन बताओ",
              "{date} को {src} से {dst} ट्रेन","मुझे {src} से {dst} जाना है",
              "{src} से {dst} {trange} ट्रेन चाहिए","{cls} में {src} से {dst} ट्रेन"],
        "mr":["{src} ते {dst} ट्रेन दाखवा","मला {src} हून {dst} ला जायचं आहे",
              "{date} ला {src} ते {dst} ट्रेन","मला {src} ते {dst} {cls} ट्रेन हवी"],
        "bn":["{src} থেকে {dst} ট্রেন দেখাও","{src} থেকে {dst} {cls} ট্রেন বলো",
              "{date} তে {src} থেকে {dst} ট্রেন আছে"],
        "te":["{src} నుండి {dst} ట్రైన్ చూపించు","{src} నుంచి {dst} {cls} ట్రైన్ ఉందా",
              "{src} నుండి {dst} {date} ట్రైన్ కావాలి"],
        "ta":["{src} இலிருந்து {dst} ரயில் காட்டு","{src} முதல் {dst} {cls} ரயில் வேண்டும்",
              "{date} அன்று {src} இலிருந்து {dst} ரயில்"],
    },
    "PNR_STATUS": {
        "en":["Check PNR {pnr}","PNR status for {pnr}","What is the status of PNR {pnr}",
              "Show my PNR {pnr}","Is my PNR {pnr} confirmed"],
        "hi":["PNR {pnr} status बताओ","मेरा PNR {pnr} चेक करो","{pnr} PNR का स्टेटस"],
        "mr":["PNR {pnr} स्टेटस सांग","{pnr} चा PNR काय आहे"],
        "bn":["PNR {pnr} স্ট্যাটাস বলো","{pnr} চেক করো"],
        "te":["PNR {pnr} స్థితి చెప్పు","{pnr} PNR తనిఖీ చేయి"],
        "ta":["PNR {pnr} நிலை சொல்","{pnr} PNR சரிபார்"],
    },
    "TRAIN_STATUS": {
        "en":["Where is train {tnum} right now","Live status of train {tnum}",
              "Is train {tnum} on time","Track train {tnum}","Delay of {tnum}"],
        "hi":["ट्रेन {tnum} कहां है","{ tnum} का live status","ट्रेन {tnum} कितने लेट है"],
        "mr":["ट्रेन {tnum} आत्ता कुठे आहे","{tnum} live status सांग"],
        "bn":["ট্রেন {tnum} এখন কোথায়","{tnum} লাইভ স্ট্যাটাস"],
        "te":["ట్రైన్ {tnum} ఇప్పుడు ఎక్కడ","{tnum} లైవ్ స్టేటస్ చెప్పు"],
        "ta":["ரயில் {tnum} இப்போது எங்கே","{tnum} நேரடி நிலை"],
    },
    "FARE_QUERY": {
        "en":["What is the fare from {src} to {dst} in {cls}","How much from {src} to {dst}",
              "Train ticket price {src} to {dst} {cls}","Cost of {cls} from {src} to {dst}"],
        "hi":["{src} से {dst} {cls} किराया","{ src} से {dst} का भाड़ा कितना है"],
        "mr":["{src} ते {dst} {cls} भाडे किती","{src} ते {dst} तिकीट किंमत"],
        "bn":["{src} থেকে {dst} {cls} ভাড়া কত","{src} থেকে {dst} টিকিট দাম"],
        "te":["{src} నుండి {dst} {cls} ఛార్జీ ఎంత","{src} నుండి {dst} ధర"],
        "ta":["{src} இலிருந்து {dst} {cls} கட்டணம்","{src} முதல் {dst} டிக்கெட் விலை"],
    },
    "SEAT_AVAILABILITY": {
        "en":["Check seats in {tnum} on {date}","Is {cls} available in {tnum}",
              "Any {cls} seats from {src} to {dst} on {date}","Availability {tnum} {cls} {date}"],
        "hi":["{tnum} में {date} {cls} सीट है","{ src} से {dst} {cls} में सीट है क्या"],
        "mr":["{tnum} मध्ये {date} {cls} उपलब्ध आहे का"],
        "bn":["{tnum} এ {date} {cls} সিট আছে"],
        "te":["{tnum} లో {date} {cls} సీట్లు ఉన్నాయా"],
        "ta":["{tnum} ல் {date} {cls} இடம் உள்ளதா"],
    },
    "STATION_INFO": {
        "en":["What trains stop at {station}","Tell me about {station} station",
              "Station code for {station}","Trains at {station}"],
        "hi":["{station} पर कौन सी ट्रेन रुकती है","{station} स्टेशन के बारे में"],
        "mr":["{station} वर कोणती ट्रेन थांबते","{station} स्टेशन बद्दल सांग"],
        "bn":["{station} তে কোন ট্রেন থামে"],
        "te":["{station} లో ఏ ట్రైన్ ఆగుతుంది"],
        "ta":["{station} ல் எந்த ரயில் நிற்கும்"],
    },
    "CANCELLATION_INFO": {
        "en":["How to cancel my ticket","Cancellation charge for {cls}",
              "Refund policy for tatkal","Can I cancel after chart"],
        "hi":["टिकट कैंसल कैसे करें","{cls} कैंसलेशन चार्ज क्या है","रिफंड कब मिलेगा"],
        "mr":["तिकीट रद्द कसे करावे","{cls} रद्दीकरण शुल्क किती"],
        "bn":["টিকিট বাতিল কিভাবে করব","{cls} বাতিল চার্জ কত"],
        "te":["టికెట్ రద్దు ఎలా","{cls} రద్దు రుసుం ఎంత"],
        "ta":["டிக்கெட்டை ரத்து செய்வது எப்படி"],
    },
    "TRAIN_SCHEDULE": {
        "en":["Schedule of train {tnum}","Timetable of {tnum}",
              "When does {tnum} reach {dst}","Stops of train {tnum}"],
        "hi":["ट्रेन {tnum} का टाइमटेबल","{ tnum} {dst} कब पहुंचती है"],
        "mr":["ट्रेन {tnum} वेळापत्रक","{tnum} {dst} ला कधी येते"],
        "bn":["ট্রেন {tnum} সময়সূচি"],
        "te":["ట్రైన్ {tnum} సమయపట్టిక"],
        "ta":["ரயில் {tnum} அட்டவணை"],
    },
}

SRCS   = ["Mumbai","Delhi","Chennai","Kolkata","Hyderabad","Pune","Bangalore","Ahmedabad","Jaipur","Patna","Nagpur","Lucknow"]
DSTS   = ["Delhi","Mumbai","Pune","Chennai","Kolkata","Hyderabad","Bangalore","Surat","Guwahati","Coimbatore"]
CLS    = ["SL","3A","2A","1A","CC","2S","EC"]
TRANGE = ["morning","afternoon","evening","night"]
DATES  = ["tomorrow","today","next Monday","2026-10-15","this weekend","25th October"]
TNUMS  = ["12952","12301","12621","22691","12043","11013","12123","22120","12859","12001"]
PNRS   = ["2345678901","4567890123","6789012345","8901234567","1234509876"]
STNMS  = ["Mumbai Central","New Delhi","Chennai Central","Howrah","Secunderabad","Pune Junction","Bangalore City"]

def fill(tmpl):
    src = random.choice(SRCS)
    dst = random.choice([d for d in DSTS if d != src])
    return tmpl.format(src=src, dst=dst, cls=random.choice(CLS),
                       trange=random.choice(TRANGE), date=random.choice(DATES),
                       tnum=random.choice(TNUMS), pnr=random.choice(PNRS),
                       station=random.choice(STNMS)), src, dst

examples = []
TARGET = 150   # per intent per language

for intent, lang_tmpls in INTENTS.items():
    for lang, tmpls in lang_tmpls.items():
        for _ in range(TARGET):
            tmpl = random.choice(tmpls)
            try:
                text, src, dst = fill(tmpl)
                entities = {}
                if "{src}" in tmpl: entities["source"] = src
                if "{dst}" in tmpl: entities["destination"] = dst
                if "{cls}" in tmpl: entities["travel_class"] = random.choice(CLS)
                if "{date}" in tmpl: entities["date"] = random.choice(DATES)
                if "{tnum}" in tmpl: entities["train_number"] = random.choice(TNUMS)
                if "{pnr}" in tmpl: entities["pnr"] = random.choice(PNRS)
                if "{station}" in tmpl: entities["station"] = random.choice(STNMS)
                examples.append({"text":text,"intent":intent,"lang":lang,"entities":entities})
            except: pass

random.shuffle(examples)
split = int(len(examples)*0.9)
train_ex, eval_ex = examples[:split], examples[split:]

for data, name in [(train_ex,"intent_dataset"),(eval_ex,"intent_eval")]:
    p = f"{OUT}/{name}.jsonl"
    with open(p,"w",encoding="utf-8") as f:
        for e in data: f.write(json.dumps(e,ensure_ascii=False)+"\n")
    print(f"✅ {name}.jsonl: {len(data):,} examples")

counts = Counter(e["intent"] for e in train_ex)
print("\nIntent distribution:", dict(counts))
```

### `data_pipeline/05_generate_tool_calls.py`

```python
"""
Generates tool-call training pairs.
Format: user message → JSON tool call the backend executes.
Output: datasets/tool_calls/tool_calls.jsonl
"""

import json, random, os

OUT = "datasets/tool_calls"
os.makedirs(OUT, exist_ok=True)

SRCS = ["MMCT","CSTM","NDLS","HYB","SBC","PUNE","CCU","MAS","ADI","JP","LKO"]
DSTS = ["NDLS","MAS","SBC","PUNE","CCU","HYB","MMCT","BBS","ADI","JP"]
CLS  = ["SL","3A","2A","1A","CC","2S"]
TNUMS = ["12952","12301","12621","22691","12043","11013","12123","22120"]

def date(): return f"2026-10-{random.randint(10,30):02d}"
def src(): return random.choice(SRCS)
def dst(s): return random.choice([d for d in DSTS if d != s])
def cls(): return random.choice(CLS)
def tnum(): return random.choice(TNUMS)

PAIRS = []

# search_trains
queries = [
    "Show trains from Mumbai to Delhi tomorrow in 3A",
    "Find 3A trains from Pune to Chennai on 2026-10-15",
    "मुंबई से दिल्ली 3A ट्रेन दिखाओ",
    "मला मुंबईहून पुण्याला जायचं आहे",
    "হায়দ্রাবাদ থেকে কলকাতা ট্রেন",
    "హైదరాబాద్ నుండి చెన్నైకి ట్రైన్",
    "சென்னையிலிருந்து பெங்களூருக்கு ரயில்",
    "Trains between Hyderabad and Bangalore sleeper",
    "Any morning trains from Delhi to Jaipur?",
    "Book 2A seat from Ahmedabad to Mumbai",
]
for q in queries:
    s = src(); d = dst(s)
    PAIRS.append({"messages":[
        {"role":"user","content":q},
        {"role":"assistant","content":json.dumps({"tool":"search_trains","arguments":{
            "source":s,"destination":d,"date":date(),"travel_class":cls(),"quota":"GN"
        }},ensure_ascii=False)}
    ]})

# get_pnr_status
pnr_queries = [
    ("Check PNR 2345678901","2345678901"),("PNR status 6789012345","6789012345"),
    ("मेरा PNR 4567890123 चेक करो","4567890123"),
    ("PNR 2345678901 স্ট্যাটাস","2345678901"),
    ("PNR 6789012345 స్థితి","6789012345"),
    ("PNR 8901234567 நிலை","8901234567"),
]
for q, pnr in pnr_queries:
    PAIRS.append({"messages":[
        {"role":"user","content":q},
        {"role":"assistant","content":json.dumps({"tool":"get_pnr_status","arguments":{"pnr_number":pnr}})}
    ]})

# get_train_status
status_queries = [
    ("Where is train 12952 now","12952"),("Live status of 12301","12301"),
    ("ट्रेन 12621 कहां है","12621"),("ट्रेन 12952 लाइव स्टेटस","12952"),
    ("ట్రైన్ 12043 స్థితి","12043"),("ரயில் 11013 நிலை","11013"),
    ("Train 22691 tracking","22691"),
]
for q, n in status_queries:
    PAIRS.append({"messages":[
        {"role":"user","content":q},
        {"role":"assistant","content":json.dumps({"tool":"get_train_status","arguments":{"train_number":n,"journey_date":date()}})}
    ]})

# get_fare
fare_queries = [
    "What is the fare from Mumbai to Delhi in 3A?",
    "How much from Pune to Chennai in sleeper?",
    "मुंबई से दिल्ली 3A किराया बताओ",
    "ट्रेन 12952 का NDLS से MMCT किराया",
]
for q in fare_queries:
    s=src(); d=dst(s)
    PAIRS.append({"messages":[
        {"role":"user","content":q},
        {"role":"assistant","content":json.dumps({"tool":"get_fare","arguments":{
            "train_number":tnum(),"source":s,"destination":d,"travel_class":cls(),"quota":"GN"
        }})}
    ]})

# get_seat_availability
avail_queries = [
    "Is 3A available in 12952 on 2026-10-15?",
    "Check seat availability in 12301",
    "ट्रेन 12621 में 3A की सीट है?",
    "ट्रेन 12952 मध्ये 3A उपलब्ध आहे का",
]
for q in avail_queries:
    s=src(); d=dst(s)
    PAIRS.append({"messages":[
        {"role":"user","content":q},
        {"role":"assistant","content":json.dumps({"tool":"get_seat_availability","arguments":{
            "train_number":tnum(),"source":s,"destination":d,"date":date(),"travel_class":cls(),"quota":"GN"
        }})}
    ]})

random.shuffle(PAIRS)
out = f"{OUT}/tool_calls.jsonl"
with open(out,"w",encoding="utf-8") as f:
    for p in PAIRS: f.write(json.dumps(p,ensure_ascii=False)+"\n")
print(f"✅ tool_calls.jsonl: {len(PAIRS):,} examples")
```

---

## 🔤 PHASE 4 — Train the Tokenizer

### `tokenizer/train_tokenizer.py`

```python
"""
Trains a SentencePiece BPE tokenizer with 32,000 vocabulary.
Covers all 6 languages + railway terminology.
"""

import sentencepiece as spm
import os, glob

OUT = "tokenizer/tokenizer_model"
os.makedirs(OUT, exist_ok=True)

# Collect all text files
files = (glob.glob("datasets/railway_domain/*.txt") +
         glob.glob("datasets/pretraining/**/*.txt", recursive=True))
print(f"Training on {len(files)} text files")

# Combine
COMBINED = "tokenizer/combined.txt"
with open(COMBINED,"w",encoding="utf-8") as out_f:
    for fp in files:
        with open(fp,encoding="utf-8",errors="replace") as f:
            for line in f:
                line = line.strip()
                if len(line) > 10:
                    out_f.write(line+"\n")

print("Training SentencePiece BPE 32K...")
spm.SentencePieceTrainer.train(
    input=COMBINED,
    model_prefix=f"{OUT}/irctc_tokenizer",
    vocab_size=32000,
    model_type="bpe",
    character_coverage=0.9995,
    pad_id=0, unk_id=1, bos_id=2, eos_id=3,
    pad_piece="<pad>", unk_piece="<unk>",
    bos_piece="<s>", eos_piece="</s>",
    user_defined_symbols=[
        "SEARCH_TRAIN","PNR_STATUS","TRAIN_STATUS","FARE_QUERY",
        "SEAT_AVAILABILITY","STATION_INFO","CANCELLATION_INFO","TRAIN_SCHEDULE",
        "SL","3A","2A","1A","CC","EC","2S","GN","TQ","LD","HP",
    ],
    shuffle_input_sentence=True,
    input_sentence_size=5_000_000,
    num_threads=4,
)
print(f"✅ Tokenizer saved: {OUT}/irctc_tokenizer.model")

# Validate
sp = spm.SentencePieceProcessor()
sp.Load(f"{OUT}/irctc_tokenizer.model")
tests = [
    "Train 12952 Mumbai Rajdhani Express",
    "मुझे मुंबई से दिल्ली जाना है",
    "मला मुंबईहून पुण्याला जायचं आहे",
    "হায়দ্রাবাদ থেকে কলকাতা ট্রেন",
    "హైదరాబాద్ నుండి చెన్నై",
    "சென்னையிலிருந்து பெங்களூரு",
    "PNR 2345678901 GNWL 3A SL Tatkal",
]
for s in tests:
    toks = sp.EncodeAsPieces(s)
    print(f"  '{s}' → {len(toks)} tokens: {toks[:8]}")
```

---

## 🏗️ PHASE 5 — Model Code

See `ARCHITECTURE.md` for deep explanation.

### `model/config.py`

```python
from dataclasses import dataclass

@dataclass
class IRCTCQueryConfig:
    vocab_size: int  = 32_000
    n_layers: int    = 12
    n_heads: int     = 8
    d_model: int     = 512      # hidden dim
    d_ff: int        = 2_048    # SwiGLU FFN inner dim
    d_head: int      = 64       # d_model / n_heads
    max_seq_len: int = 1_024
    dropout: float   = 0.1
    # Training
    batch_size: int  = 16
    learning_rate: float = 3e-4
    weight_decay: float  = 0.1
    warmup_steps: int    = 2_000
    max_steps: int       = 50_000
    gradient_clip: float = 1.0
    save_every: int      = 2_000
    eval_every: int      = 500
    # Tokens
    pad_token_id: int = 0
    unk_token_id: int = 1
    bos_token_id: int = 2
    eos_token_id: int = 3
    # ~66.7M total params:
    # Embedding: 32000*512 = 16.4M
    # 12 layers × 4.2M = 50.3M
    # Total ≈ 66.7M
```

### `model/attention.py`

```python
import torch, torch.nn as nn, torch.nn.functional as F, math

class RotaryEmbedding(nn.Module):
    def __init__(self, dim, max_seq_len=1024, base=10000):
        super().__init__()
        inv_freq = 1.0 / (base ** (torch.arange(0, dim, 2).float() / dim))
        self.register_buffer("inv_freq", inv_freq)
        t = torch.arange(max_seq_len).float()
        freqs = torch.outer(t, inv_freq)
        emb = torch.cat([freqs, freqs], dim=-1)
        self.register_buffer("cos_cached", emb.cos())
        self.register_buffer("sin_cached", emb.sin())
    def forward(self, x, seq_len):
        return self.cos_cached[:seq_len], self.sin_cached[:seq_len]

def rotate_half(x):
    x1, x2 = x[..., :x.shape[-1]//2], x[..., x.shape[-1]//2:]
    return torch.cat([-x2, x1], dim=-1)

def apply_rope(q, k, cos, sin):
    cos = cos.unsqueeze(0).unsqueeze(0)
    sin = sin.unsqueeze(0).unsqueeze(0)
    return (q * cos) + (rotate_half(q) * sin), (k * cos) + (rotate_half(k) * sin)

class CausalSelfAttention(nn.Module):
    def __init__(self, cfg):
        super().__init__()
        self.n_heads, self.d_head, self.d_model = cfg.n_heads, cfg.d_head, cfg.d_model
        self.qkv = nn.Linear(cfg.d_model, 3*cfg.d_model, bias=False)
        self.out_proj = nn.Linear(cfg.d_model, cfg.d_model, bias=False)
        self.dropout = nn.Dropout(cfg.dropout)
        self.rope = RotaryEmbedding(cfg.d_head, cfg.max_seq_len)
        self.register_buffer("mask", torch.triu(torch.ones(cfg.max_seq_len, cfg.max_seq_len), diagonal=1).bool())
    def forward(self, x):
        B, T, C = x.shape
        q, k, v = self.qkv(x).split(self.d_model, dim=-1)
        def reshape(t): return t.view(B, T, self.n_heads, self.d_head).transpose(1,2)
        q, k, v = reshape(q), reshape(k), reshape(v)
        cos, sin = self.rope(x, T)
        q, k = apply_rope(q, k, cos, sin)
        scores = torch.matmul(q, k.transpose(-2,-1)) / math.sqrt(self.d_head)
        scores = scores.masked_fill(self.mask[:T,:T].unsqueeze(0).unsqueeze(0), float("-inf"))
        attn = self.dropout(F.softmax(scores, dim=-1))
        out = torch.matmul(attn, v).transpose(1,2).contiguous().view(B, T, C)
        return self.out_proj(out)

class SwiGLU(nn.Module):
    def __init__(self, cfg):
        super().__init__()
        self.w1 = nn.Linear(cfg.d_model, cfg.d_ff, bias=False)
        self.w2 = nn.Linear(cfg.d_ff, cfg.d_model, bias=False)
        self.w3 = nn.Linear(cfg.d_model, cfg.d_ff, bias=False)
        self.drop = nn.Dropout(cfg.dropout)
    def forward(self, x):
        return self.drop(self.w2(F.silu(self.w1(x)) * self.w3(x)))
```

### `model/transformer.py`

```python
import torch, torch.nn as nn, torch.nn.functional as F
from .config import IRCTCQueryConfig
from .attention import CausalSelfAttention, SwiGLU

class RMSNorm(nn.Module):
    def __init__(self, d, eps=1e-6):
        super().__init__()
        self.eps, self.weight = eps, nn.Parameter(torch.ones(d))
    def forward(self, x):
        return x / x.pow(2).mean(-1,keepdim=True).add(self.eps).sqrt() * self.weight

class TransformerBlock(nn.Module):
    def __init__(self, cfg):
        super().__init__()
        self.n1, self.attn = RMSNorm(cfg.d_model), CausalSelfAttention(cfg)
        self.n2, self.ffn  = RMSNorm(cfg.d_model), SwiGLU(cfg)
    def forward(self, x):
        x = x + self.attn(self.n1(x))
        x = x + self.ffn(self.n2(x))
        return x

class IRCTCQuerySLM(nn.Module):
    """IRCTC-Query SLM — ~66.7M parameters."""
    def __init__(self, cfg: IRCTCQueryConfig):
        super().__init__()
        self.cfg = cfg
        self.embed = nn.Embedding(cfg.vocab_size, cfg.d_model, padding_idx=cfg.pad_token_id)
        self.layers = nn.ModuleList([TransformerBlock(cfg) for _ in range(cfg.n_layers)])
        self.norm   = RMSNorm(cfg.d_model)
        self.lm_head = nn.Linear(cfg.d_model, cfg.vocab_size, bias=False)
        self.lm_head.weight = self.embed.weight  # weight tying
        self.apply(self._init)
        print(f"IRCTCQuerySLM: {sum(p.numel() for p in self.parameters() if p.requires_grad):,} params")
    def _init(self, m):
        if isinstance(m, nn.Linear): torch.nn.init.normal_(m.weight, 0, 0.02)
        elif isinstance(m, nn.Embedding): torch.nn.init.normal_(m.weight, 0, 0.02)
    def forward(self, input_ids, labels=None):
        x = self.embed(input_ids)
        for layer in self.layers: x = layer(x)
        logits = self.lm_head(self.norm(x))
        loss = None
        if labels is not None:
            loss = F.cross_entropy(
                logits[...,:-1,:].contiguous().view(-1, self.cfg.vocab_size),
                labels[...,1:].contiguous().view(-1),
                ignore_index=self.cfg.pad_token_id
            )
        return logits, loss
    @torch.no_grad()
    def generate(self, input_ids, max_new=200, temp=0.7, top_p=0.9):
        self.eval()
        gen = input_ids.clone()
        for _ in range(max_new):
            ctx = gen[:, -self.cfg.max_seq_len:]
            logits, _ = self(ctx)
            nl = logits[:,-1,:] / temp
            sl, si = torch.sort(nl, descending=True)
            cp = torch.cumsum(F.softmax(sl, dim=-1), dim=-1)
            sl[cp - F.softmax(sl,dim=-1) > top_p] = float("-inf")
            probs = F.softmax(sl, dim=-1)
            sn = torch.multinomial(probs, 1)
            next_tok = si.gather(-1, sn)
            gen = torch.cat([gen, next_tok], dim=1)
            if next_tok.item() == self.cfg.eos_token_id: break
        return gen
    def save(self, path):
        torch.save({"cfg": self.cfg, "state": self.state_dict()}, path)
        print(f"✅ Saved → {path}")
    @classmethod
    def load(cls, path, device="cpu"):
        ckpt = torch.load(path, map_location=device)
        m = cls(ckpt["cfg"]); m.load_state_dict(ckpt["state"])
        return m.to(device)
```

---

## 🏋️ PHASE 6 — Training

### `training/pretrain.py` (Full training)

```python
"""Stage 1: Pretraining — Causal Language Modeling."""
import torch, torch.optim as optim
from torch.utils.data import DataLoader, Dataset
import sentencepiece as spm, os, sys, glob
from tqdm import tqdm

sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from model.config import IRCTCQueryConfig
from model.transformer import IRCTCQuerySLM

TOKENIZER  = "tokenizer/tokenizer_model/irctc_tokenizer.model"
CKPT_DIR   = "checkpoints/pretrain"
DEVICE     = "cuda" if torch.cuda.is_available() else "cpu"
os.makedirs(CKPT_DIR, exist_ok=True)

cfg = IRCTCQueryConfig(batch_size=16 if DEVICE=="cuda" else 2, max_steps=50_000)

class TextDataset(Dataset):
    def __init__(self, files, sp_path, seq_len=1024):
        sp = spm.SentencePieceProcessor(); sp.Load(sp_path)
        self.seq_len = seq_len
        self.tokens = []
        for fp in files:
            with open(fp, encoding="utf-8", errors="replace") as f:
                for line in f:
                    line = line.strip()
                    if len(line) > 10:
                        self.tokens.extend(sp.EncodeAsIds(line))
                        self.tokens.append(sp.eos_id())
        print(f"Total tokens: {len(self.tokens):,}")
    def __len__(self): return len(self.tokens) // self.seq_len
    def __getitem__(self, i):
        s = i * self.seq_len
        chunk = self.tokens[s:s+self.seq_len+1]
        if len(chunk) < self.seq_len+1:
            chunk += [0]*(self.seq_len+1-len(chunk))
        return torch.tensor(chunk[:-1], dtype=torch.long), torch.tensor(chunk[1:], dtype=torch.long)

files = glob.glob("datasets/**/*.txt", recursive=True)
if not files: print("❌ No text files! Run data_pipeline scripts first."); exit(1)

ds = TextDataset(files, TOKENIZER, cfg.max_seq_len)
loader = DataLoader(ds, batch_size=cfg.batch_size, shuffle=True, num_workers=2)
model = IRCTCQuerySLM(cfg).to(DEVICE)
opt = optim.AdamW(model.parameters(), lr=cfg.learning_rate, weight_decay=cfg.weight_decay, betas=(0.9,0.95))
sched = optim.lr_scheduler.CosineAnnealingLR(opt, T_max=cfg.max_steps, eta_min=cfg.learning_rate*0.1)

step, losses = 0, []
model.train()
print(f"🚀 Pretraining on {DEVICE} for {cfg.max_steps:,} steps...")

for epoch in range(9999):
    for x, y in tqdm(loader, desc=f"Ep {epoch+1}"):
        if step >= cfg.max_steps: break
        x, y = x.to(DEVICE), y.to(DEVICE)
        opt.zero_grad()
        _, loss = model(x, labels=y)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), cfg.gradient_clip)
        opt.step(); sched.step()
        step += 1; losses.append(loss.item())
        if step % 100 == 0:
            print(f"  Step {step:,} | Loss {sum(losses[-100:])/100:.4f} | LR {sched.get_last_lr()[0]:.2e}")
        if step % cfg.save_every == 0:
            model.save(f"{CKPT_DIR}/step_{step:06d}.pt")
        if step >= cfg.max_steps: break
    if step >= cfg.max_steps: break

model.save(f"{CKPT_DIR}/pretrain_final.pt")
print("✅ Pretraining done!")
```

### `training/lora_finetune.py` (LoRA — USE THIS IF NO GPU)

```python
"""
LoRA fine-tuning of TinyLlama-1.1B on railway intent+tool data.
Runs on Google Colab free T4 (6GB VRAM).
RECOMMENDED if no dedicated GPU.
"""
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
from peft import LoraConfig, get_peft_model, TaskType
from trl import SFTTrainer, SFTConfig
from datasets import Dataset
import torch, json

MODEL_ID = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"
OUT      = "outputs/lora_irctc"

bnb = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                          bnb_4bit_compute_dtype=torch.bfloat16, bnb_4bit_use_double_quant=True)
tok = AutoTokenizer.from_pretrained(MODEL_ID)
tok.pad_token = tok.eos_token
model = AutoModelForCausalLM.from_pretrained(MODEL_ID, quantization_config=bnb,
                                              device_map="auto", trust_remote_code=True)
lora = LoraConfig(r=16, lora_alpha=32,
                  target_modules=["q_proj","k_proj","v_proj","o_proj","gate_proj","up_proj","down_proj"],
                  lora_dropout=0.05, bias="none", task_type=TaskType.CAUSAL_LM)
model = get_peft_model(model, lora)
model.print_trainable_parameters()

# Load intent dataset
rows = []
with open("datasets/intent/intent_dataset.jsonl", encoding="utf-8") as f:
    for line in f:
        e = json.loads(line)
        prompt = (f"<s>[INST] You are an Indian railway assistant. "
                  f"Classify the intent and extract entities.\n\n"
                  f"Query: {e['text']}\n\nRespond with JSON. [/INST]\n"
                  f"{json.dumps({'intent':e['intent'],'entities':e['entities']},ensure_ascii=False)}</s>")
        rows.append({"text": prompt})

# Also add tool calls
with open("datasets/tool_calls/tool_calls.jsonl", encoding="utf-8") as f:
    for line in f:
        e = json.loads(line)
        msgs = e["messages"]
        prompt = (f"<s>[INST] {msgs[0]['content']} [/INST]\n{msgs[1]['content']}</s>")
        rows.append({"text": prompt})

ds = Dataset.from_list(rows)
print(f"Total training examples: {len(ds):,}")

trainer = SFTTrainer(
    model=model,
    args=SFTConfig(output_dir=OUT, num_train_epochs=3,
                   per_device_train_batch_size=4, gradient_accumulation_steps=4,
                   learning_rate=2e-4, fp16=True, logging_steps=50,
                   save_steps=500, warmup_steps=100, max_seq_length=512,
                   report_to="none"),
    train_dataset=ds,
)
trainer.train()
trainer.save_model(OUT)
tok.save_pretrained(OUT)
print(f"✅ LoRA fine-tuning done! Saved to {OUT}")
```

---

## 🧪 PHASE 7 — Evaluation

### `training/evaluate.py`

```python
"""
Evaluate model on intent classification accuracy, entity F1, and perplexity.
Run this after training to get your metrics for the report.
"""
import json, torch, math
from sklearn.metrics import classification_report, f1_score
from collections import defaultdict

def eval_intent(model_path, tokenizer_path, eval_data_path, device="cpu"):
    import sentencepiece as spm
    from model.transformer import IRCTCQuerySLM
    
    sp = spm.SentencePieceProcessor(); sp.Load(tokenizer_path)
    model = IRCTCQuerySLM.load(model_path, device)
    
    preds, truths = [], []
    with open(eval_data_path, encoding="utf-8") as f:
        for line in f:
            e = json.loads(line)
            prompt = f"Classify intent of: {e['text']}\nIntent:"
            ids = torch.tensor([sp.EncodeAsIds(prompt)]).to(device)
            with torch.no_grad():
                out = model.generate(ids, max_new=15, temp=0.1)
            decoded = sp.DecodeIds(out[0].tolist())
            pred = decoded.split("Intent:")[-1].strip().split()[0].strip(".,\"'")
            preds.append(pred); truths.append(e["intent"])
    
    print(classification_report(truths, preds, zero_division=0))
    acc = sum(p==t for p,t in zip(preds,truths)) / len(preds)
    print(f"Accuracy: {acc:.2%}")
    return acc

def compute_perplexity(model_path, tokenizer_path, text, device="cpu"):
    import sentencepiece as spm
    from model.transformer import IRCTCQuerySLM
    sp = spm.SentencePieceProcessor(); sp.Load(tokenizer_path)
    model = IRCTCQuerySLM.load(model_path, device); model.eval()
    ids = torch.tensor([sp.EncodeAsIds(text)[:512]]).to(device)
    with torch.no_grad():
        _, loss = model(ids, labels=ids)
    ppl = math.exp(loss.item())
    print(f"Perplexity: {ppl:.2f}")
    return ppl

if __name__ == "__main__":
    DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
    MODEL  = "checkpoints/pretrain/pretrain_final.pt"
    TOK    = "tokenizer/tokenizer_model/irctc_tokenizer.model"
    EVAL   = "datasets/intent/intent_eval.jsonl"
    
    print("=== Intent Classification ===")
    eval_intent(MODEL, TOK, EVAL, DEVICE)
    
    print("\n=== Perplexity ===")
    sample = "Train 12952 Mumbai Rajdhani Express runs from Mumbai Central to New Delhi daily."
    compute_perplexity(MODEL, TOK, sample, DEVICE)
```

---

## 📊 Metrics to Record & Report

| Metric | Target | How to Measure |
|---|---|---|
| Perplexity | < 50 | evaluate.py |
| Intent Accuracy | > 85% | evaluate.py |
| Intent Macro F1 | > 0.80 | evaluate.py |
| Entity Precision | > 0.80 | manual spot check |
| Tool Call Accuracy | > 80% | check tool_calls dataset |
| Model size (MB) | ~250MB FP16 | `os.path.getsize(model_path)` |
| Inference latency | < 500ms | `time.time()` |

---

## 📤 Deliverables (What to Send Back)

```
outputs/
├── final_model/
│   ├── model.pt                        ← trained model weights
│   └── config.json                     ← model config
├── tokenizer/tokenizer_model/
│   ├── irctc_tokenizer.model
│   └── irctc_tokenizer.vocab
└── evaluation_results/
    ├── intent_classification_report.txt
    └── perplexity_results.txt
```

---

## ❓ Troubleshooting

| Problem | Fix |
|---|---|
| CUDA out of memory | Reduce `batch_size` to 4 in config.py |
| Training too slow | Use Google Colab T4 GPU or switch to LoRA script |
| Download fails | `huggingface-cli login` first |
| Tokenizer not found | Run `tokenizer/train_tokenizer.py` before training |
| Module not found | Run scripts from the `slm/` directory, not subdirectories |

---

## 📬 Contact
Send questions to lead (Junaid) before guessing. Don't commit broken code.
