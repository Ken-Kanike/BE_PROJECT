# Project Review – 1
# Development Proposal & Technical Plan

## Development of a Micro Language Model for Ministry of Railways & Transport Infrastructure using TensorFlow/PyTorch Framework: IRCTC-Query – Lightweight SLM Framework for Regional Language Rail Ticket Booking Assistance

**Team Members**

- **2301048 — Jhade Chaitanya Vijay**
- **2301050 — Joshi Gaurav Kiran**
- **2411137 — Shaikh Junaid Ibrahim**
- **2411138 — Sonavane Soham Kaushal**

> 📢 **IMPLEMENTATION & REVIEW 2 UPDATE (OCTOBER 2026):**  
> While this Review-1 proposal originally explored building a 66.7M parameter transformer from scratch, actual experimental trials demonstrated that fine-tuning **TinyLlama-1.1B-Chat-v1.0 via QLoRA (Rank 16, Alpha 32)** on Google Colab T4 GPU achieved vastly superior linguistic understanding across 7 Indian language groups, faster convergence (loss 0.0448 in 66.7 minutes), and **100% valid JSON tool-call generation**.  
> The deliverable package is located at `slm/COLAB_TRAINED_MODEL/irctc_slm_lora_package` (50.5 MB). The production build plans for live cloud deployment across Backend, Database, Live RAG, and Frontend are detailed in **[`PLAN_FOR_NEXT.md`](file:///c:/Users/junai/Desktop/BE_PROJECT/PLAN_FOR_NEXT.md)**.

---

# Presentation Structure

| Slide | Topic |
|---|---|
| 1 | Project Overview |
| 2 | Problem Statement, Motivation, Objectives & Scope |
| 3 | Overall System Architecture |
| 4 | Data Ecosystem & Data Sources |
| 5 | AI/SLM Dataset Engineering |
| 6 | Core SLM Architecture |
| 7 | SLM Training, Fine-Tuning & Distillation Pipeline |
| 8 | Multilingual NLP, RAG & Knowledge Layer |
| 9 | Live Railway APIs, Backend & Booking Integration |
| 10 | Technology Stack, Development Roadmap & Evaluation |
| Appendix A | Detailed Dataset Inventory |
| Appendix B | Intent & Entity Taxonomy |
| Appendix C | API/Tool Contract Design |
| Appendix D | Database Architecture |
| Appendix E | Risk, Feasibility & Research Contributions |

---

# SLIDE 1 — PROJECT OVERVIEW

## Development of a Micro Language Model for Ministry of Railways & Transport Infrastructure using TensorFlow/PyTorch Framework: IRCTC-Query – Lightweight SLM Framework for Regional Language Rail Ticket Booking Assistance

### Project Overview

**IRCTC-Query** is proposed as a compact, railway-domain, multilingual Small Language Model (SLM) and tool-augmented railway assistance platform.

The system will allow users to interact with railway services using natural language instead of requiring rigid form-based inputs. The assistant will understand queries in:

- English
- Hindi
- Marathi
- Bengali
- Telugu
- Tamil

The SLM will identify the user's intent, extract railway entities, maintain conversational context, retrieve railway knowledge, and invoke appropriate live railway tools.

### Core Principle

> **The SLM understands the user. External systems provide authoritative railway facts.**

The model will **not** be expected to memorize dynamic information such as:

- Current fares
- Current seat availability
- Live train location
- Current delays
- PNR status
- Current booking inventory

Instead, these values will be obtained from live/authorized services.

### Example

**User:**

> `मला उद्या मुंबईहून पुण्याला जायचं आहे. सकाळची 3A ट्रेन आणि भाडं सांग.`

**SLM interpretation:**

```text
Language       = Marathi
Intent         = SEARCH_TRAIN + FARE_QUERY
Source         = Mumbai
Destination    = Pune
Date           = Tomorrow
Time Window    = Morning
Class          = 3A
```

The system then calls the appropriate railway data tool and returns a verified response.

### Key Innovation

```mermaid
flowchart LR
    U[Multilingual User Query]
    S[Compact Railway SLM]
    I[Intent + Entity Understanding]
    T[Tool / Agent Router]
    D[Railway Database]
    R[RAG Knowledge Base]
    A[Live Railway APIs]
    O[Verified Response]

    U --> S --> I --> T
    T --> D
    T --> R
    T --> A
    D --> O
    R --> O
    A --> O
    O --> U
```

---

# SLIDE 2 — PROBLEM STATEMENT, MOTIVATION, OBJECTIVES & SCOPE

## 2.1 Problem Statement

Railway users frequently express requirements in natural language:

- "Mumbai se Pune ki train batao."
- "मला पुण्याला जाण्यासाठी सकाळची ट्रेन हवी आहे."
- "சென்னையிலிருந்து பெங்களூருக்கு ரயில் எப்போது?"
- "কলকাতা থেকে দিল্লি যাওয়ার ট্রেন দেখাও।"
- "హైదరాబాద్ నుంచి చెన్నైకి ట్రైన్ ఉందా?"

Conventional railway interfaces generally require users to know structured fields such as:

```text
Source
Destination
Date
Class
Quota
Train Number
```

The proposed system aims to bridge the gap between **natural human language** and **structured railway services**.

---

## 2.2 Major Challenges

### Language Barrier

Railway services need to be accessible to users who prefer regional Indian languages.

### Domain-Specific Vocabulary

Railway language contains specialized terminology:

```text
PNR
RAC
WL
GNWL
Tatkal
Quota
3A
2A
SL
CC
Coach
Berth
Chart
Boarding Point
Reservation
```

### Dynamic Information

Railway information changes continuously.

A model trained on historical data cannot reliably know:

- today's fare
- today's availability
- current train position
- current delay
- current PNR state

### Large Model Cost

General-purpose LLMs can provide strong language understanding but may require significant compute and network access.

### Hallucination Risk

A language model should not invent a train, fare, platform, availability status or booking confirmation.

---

## 2.3 Objectives

### Primary Objectives

1. Design and implement a compact decoder-only Transformer SLM.
2. Train/adapt the model for railway-domain language.
3. Support six languages:
   - English
   - Hindi
   - Marathi
   - Bengali
   - Telugu
   - Tamil
4. Build railway-specific intent and entity understanding.
5. Implement structured tool/function calling.
6. Integrate railway-domain RAG.
7. Integrate local structured railway data.
8. Integrate live railway APIs where legally and technically available.
9. Develop an end-to-end railway assistance interface.
10. Evaluate accuracy, latency, model size and resource usage.

---

## 2.4 Scope

### In Scope

- Railway information assistant
- Train search
- Train schedules
- Route information
- Station information
- Fare lookup
- Seat availability lookup
- PNR enquiry where an authorized endpoint is available
- Live train status
- Railway policy/FAQ retrieval
- Multilingual interaction
- Intent classification
- Entity extraction
- Tool calling
- Conversation context
- RAG
- SLM optimization
- Quantized inference

### Conditional / Integration-Dependent

- Actual ticket booking
- Cancellation
- Payment
- User authentication against railway systems

These depend on access to authorized railway/IRCTC integration services.

IRCTC's published integration policy explicitly describes web-service based e-ticketing through approved service-provider arrangements; therefore, the academic prototype will not bypass or automate protected railway booking flows. See the official IRCTC integration policy in the source list.

### Out of Scope

- Bypassing CAPTCHA/OTP/security mechanisms
- Unauthorized scraping of protected booking systems
- Fabricating booking confirmations
- Treating unofficial APIs as authoritative booking systems

---

# SLIDE 3 — OVERALL SYSTEM ARCHITECTURE

## 3.1 End-to-End Architecture

```mermaid
flowchart TB
    U[User]
    UI[Web / Mobile Interface]
    LANG[Language Detection & Normalization]
    SLM[IRCTC-Query SLM]
    CTX[Conversation Context]
    ROUTER[Intent + Entity + Tool Router]

    subgraph KNOWLEDGE["Knowledge & Data Layer"]
        DB[(Railway Structured DB)]
        CACHE[(Redis Cache)]
        RAG[(Vector DB / RAG)]
        DOCS[Railway Policies / FAQs / Rules]
    end

    subgraph LIVE["Live / External Service Layer"]
        STATUS[Live Train Status]
        FARE[Fare]
        SEAT[Seat Availability]
        PNR[PNR]
        SEARCH[Train Search]
        BOOK[Authorized Booking Service]
    end

    VERIFY[Response Verification]
    RESP[Response Generator]
    OUT[User Response]

    U --> UI
    UI --> LANG
    LANG --> SLM
    SLM <--> CTX
    SLM --> ROUTER

    ROUTER --> DB
    ROUTER --> CACHE
    ROUTER --> RAG
    DOCS --> RAG

    ROUTER --> STATUS
    ROUTER --> FARE
    ROUTER --> SEAT
    ROUTER --> PNR
    ROUTER --> SEARCH
    ROUTER --> BOOK

    DB --> VERIFY
    RAG --> VERIFY
    STATUS --> VERIFY
    FARE --> VERIFY
    SEAT --> VERIFY
    PNR --> VERIFY
    SEARCH --> VERIFY
    BOOK --> VERIFY

    VERIFY --> RESP
    RESP --> OUT
    OUT --> UI
```

---

## 3.2 Architectural Responsibilities

| Layer | Responsibility |
|---|---|
| UI | User interaction |
| Language Layer | Language identification, normalization |
| SLM | Understanding, intent, entities, response/tool planning |
| Context | Conversation state |
| Tool Router | Select correct backend function |
| Railway DB | Stable structured railway information |
| RAG | Railway rules, FAQs and policy documents |
| Redis | Cache and short-lived session state |
| Live APIs | Dynamic railway information |
| Booking Adapter | Authorized booking integration |
| Verification | Validate tool output before response |
| Response Layer | Multilingual natural-language response |

---

## 3.3 Golden Architectural Rule

### Model Knowledge

Used for:

- Language understanding
- Railway vocabulary
- Intent recognition
- Entity extraction
- Tool selection
- Response generation

### External Source of Truth

Used for:

- Current availability
- Current fares
- Current status
- Current PNR
- Current booking information

This separation is fundamental to reducing hallucination.

---

# SLIDE 4 — DATA ECOSYSTEM & DATA SOURCES

## 4.1 Data Architecture

The project will use **multiple data classes**.

```mermaid
flowchart LR
    A[Structured Railway Data]
    B[Indian Language Corpora]
    C[Railway Domain Documents]
    D[Parallel Translation Data]
    E[Transliteration Data]
    F[Intent / Entity Data]
    G[Tool Calling Data]
    H[Live API Responses]

    A --> P[Unified Data Pipeline]
    B --> P
    C --> P
    D --> P
    E --> P
    F --> P
    G --> P
    H --> P

    P --> PRE[Pretraining Corpus]
    P --> DOMAIN[Domain Corpus]
    P --> SFT[SFT Dataset]
    P --> EVAL[Evaluation Dataset]
    P --> DB[Production Knowledge DB]
```

---

# 4.2 Existing Railway Dataset — ~69,007 Rows

### Current dataset

Fields:

| Field | Description |
|---|---|
| Train No. | Train number |
| Train Name | Train name |
| islno | Station sequence |
| Station Code | Railway station code |
| Station Name | Railway station |
| Arrival time | Scheduled arrival |
| Departure time | Scheduled departure |
| Distance | Distance from source |
| Source Station Code | Origin code |
| Source Station Name | Origin |
| Destination Station Code | Destination code |
| Destination Station Name | Destination |

### Use

This dataset will become the initial structured railway knowledge base.

It can be normalized into:

```text
trains
stations
train_stops
routes
train_station_schedule
```

It can also be transformed into text for domain-adaptation training.

### Example

Structured record:

```json
{
  "train_number": "00851",
  "train_name": "BNC SUVIDHA SPL",
  "station_code": "BAM",
  "station_name": "BRAHMAPUR",
  "arrival": "01:10",
  "departure": "01:12",
  "distance": 166
}
```

Generated domain text:

```text
Train 00851 BNC SUVIDHA SPL stops at Brahmapur.
The scheduled arrival is 01:10 and departure is 01:12.
The distance from the source is 166 km.
```

---

# 4.3 Government Railway Dataset

### Indian Railways Train Time Table — Open Government Data Platform

The Government of India's OGD catalog provides Indian Railways timetable data containing train-wise departure/arrival times, routes, distances, source and destination information.

Source:

- https://www.data.gov.in/catalog/indian-railways-train-time-table

This should be treated as a **reference/validation source** because the catalog is historical and was last updated in the published metadata in 2018.

### Railway Station Dataset

Source:

- https://www.data.gov.in/catalog/railway-station

Use for station metadata and station master-data validation.

---

# 4.4 Indian Language Corpus

## Primary Source — AI4Bharat IndicCorp

IndicCorp provides large monolingual corpora for Indian languages.

Relevant languages:

- English
- Hindi
- Marathi
- Bengali
- Telugu
- Tamil

Source:

- https://github.com/AI4Bharat/indicnlp_suite

IndicCorp's published corpus includes very large sentence/token collections across Indian languages and is suitable as a major language-learning source.

### Role

Used for:

- General language pretraining
- Vocabulary coverage
- Grammar
- Sentence structure
- Regional-language representation
- Multilingual tokenizer training

---

# 4.5 Samanantar

Samanantar provides English–Indic parallel data for 11 Indian languages, including all five target Indic languages used in this project:

- Bengali
- Hindi
- Marathi
- Tamil
- Telugu

Source:

- https://huggingface.co/datasets/ai4bharat/samanantar

### Role

Used for:

- Multilingual augmentation
- Translation-based data generation
- Cross-language alignment
- Evaluation
- Railway query translation generation

---

# 4.6 BPCC — Bharat Parallel Corpus Collection

IndicTrans2 releases BPCC data covering all 22 scheduled Indic languages.

Source:

- https://github.com/AI4Bharat/IndicTrans2

BPCC can be used selectively for the six project languages rather than loading the complete corpus.

### Role

```text
English
   ↕
Indic languages
   ↕
Cross-language augmentation
```

---

# 4.7 IndicTrans2

IndicTrans2 supports all 22 scheduled Indian languages and provides released training/evaluation resources.

Source:

- https://github.com/AI4Bharat/IndicTrans2

### It is NOT the project's SLM.

It will be used as a supporting NLP component for:

- Translation
- Back-translation
- Data augmentation
- Language balancing
- Evaluation

The project's core model remains **IRCTC-Query**.

---

# 4.8 IndicXlit / Aksharantar

IndicXlit is a multilingual transliteration model supporting Romanized Indic text.

Source:

- https://github.com/AI4Bharat/IndicXlit

Aksharantar dataset:

- https://huggingface.co/datasets/ai4bharat/Aksharantar

### Why this matters

Indian users frequently type regional languages using English characters.

Examples:

```text
Mumbai se Pune ki train batao

mala Mumbai hun Pune la jaycha aahe

hyderabad nundi chennai ki train unda
```

The system should eventually support both:

```text
Native Script
+
Romanized Indic
```

---

# 4.9 FLORES-200

Source:

- https://huggingface.co/datasets/facebook/flores

Use as a multilingual evaluation benchmark, especially for validating language-handling/translation components.

---

# 4.10 IndicGLUE

Source:

- https://github.com/AI4Bharat/indicnlp_suite

Use selected tasks/benchmarks for general Indic language understanding comparison where appropriate.

---

# 4.11 Railway Live Data

## RailRadar API

RailRadar documentation currently describes APIs for live train status, seat availability and station live boards.

Sources:

- https://railradar.in/docs/live-train-status
- https://railradar.in/docs/seat-availability
- https://railradar.in/docs/station-live-board

### Example live functions

```text
get_live_train_status()
get_seat_availability()
get_station_live_board()
```

RailRadar's documented seat endpoint accepts parameters including source, destination, journey date, class and quota.

Its live status endpoint provides information such as delay, current position, next halt and route status.

### Important

RailRadar is proposed as a **live-data provider**, not as proof of official IRCTC booking authorization.

---

# 4.12 Official Indian Railways / IRCTC Sources

### Indian Railways PNR Enquiry

- https://indianrail.gov.in/enquiry/PNR/PnrEnquiry.html

### IRCTC

- https://www.irctc.co.in/

### IRCTC Web Services / Integration Policies

- https://contents.irctc.co.in/en/term_src1.html
- https://contents.irctc.co.in/en/Policy_for_e-ticketing_Service_Providers-2013.pdf
- https://contents.irctc.co.in/en/NormsforB2B.pdf

Actual production booking integration is **authorization-dependent**.

---

# SLIDE 5 — AI / SLM DATASET ENGINEERING

## 5.1 Four Core Training Datasets

```mermaid
flowchart TB
    RAW[Raw Data Sources]

    RAW --> LANG[General Multilingual Corpus]
    RAW --> RAIL[Railway Domain Corpus]
    RAW --> INST[Instruction Dataset]
    RAW --> TOOL[Tool Calling Dataset]

    LANG --> PRE[Pretraining]
    RAIL --> PRE

    PRE --> BASE[Base IRCTC SLM]

    RAIL --> DOMAIN[Domain Adaptation]
    BASE --> DOMAIN
    DOMAIN --> DOMAINMODEL[Railway Domain SLM]

    INST --> SFT[Supervised Fine Tuning]
    TOOL --> SFT
    DOMAINMODEL --> SFT

    SFT --> INSTRUCT[IRCTC-Query Instruct]

    TEACHER[Teacher LLM] --> DISTILL[Knowledge Distillation]
    INSTRUCT --> DISTILL

    DISTILL --> FINAL[Optimized IRCTC-Query]
```

---

# 5.2 Dataset A — General Multilingual Corpus

### Languages

| Language | Code |
|---|---|
| English | en |
| Hindi | hi |
| Marathi | mr |
| Bengali | bn |
| Telugu | te |
| Tamil | ta |

### Primary sources

- IndicCorp
- Samanantar
- BPCC
- Wikipedia/public multilingual resources where licensing permits

### Proposed training target

**Full-scale target:** approximately **1B+ tokens**

**Minimum experimental target:** approximately **300–500M tokens**

The corpus will be **balanced by language** instead of simply taking every available token. This prevents high-resource languages such as Hindi and English from dominating the model.

---

# 5.3 Dataset B — Railway Domain Corpus

### Sources

```text
69K existing railway records
+
Government timetable data
+
Station data
+
Railway terminology
+
Railway rules
+
Railway FAQs
+
Official public documents
+
Generated structured railway descriptions
```

### Target

**20–50M railway-domain tokens** for the initial domain-adaptation stage.

---

## Structured-to-Text Transformation

```mermaid
flowchart LR
    CSV[69K Railway Rows]
    CLEAN[Normalize]
    SCHEMA[Canonical Railway Schema]
    TEMPLATE[Template Generator]
    MULTI[Multilingual Augmentation]
    VALIDATE[Validation]
    CORPUS[Railway Domain Corpus]

    CSV --> CLEAN --> SCHEMA --> TEMPLATE --> MULTI --> VALIDATE --> CORPUS
```

### Example templates

```text
Train {train_number} runs from {source} to {destination}.

{train_name} stops at {station_name}.

Train {train_number} arrives at {station_name} at {arrival}.

Train {train_number} departs from {station_name} at {departure}.

The distance from {source} to {station_name} is {distance} km.
```

Templates will be diversified so that the model does not simply memorize one sentence pattern.

---

# 5.4 Dataset C — Intent Classification

### Initial intent taxonomy

```text
SEARCH_TRAIN
TRAIN_SCHEDULE
TRAIN_ROUTE
TRAIN_STATUS
FARE_QUERY
SEAT_AVAILABILITY
PNR_STATUS
STATION_INFO
STATION_LIVE_BOARD
PLATFORM_INFO
TRAIN_RUNNING_DAYS
TRAIN_DURATION
TRAIN_DISTANCE
TRAIN_HALTS
TRAIN_CLASS_INFO
QUOTA_INFO
TATKAL_INFO
RAC_INFO
WAITLIST_INFO
CANCELLATION_INFO
REFUND_INFO
BOOK_TICKET
CANCEL_TICKET
```

### Target

**20,000–50,000+ examples**

distributed across six languages.

---

# 5.5 Dataset D — Entity Extraction

### Entities

```text
TRAIN_NUMBER
TRAIN_NAME
SOURCE_STATION
DESTINATION_STATION
STATION_CODE
DATE
TIME
TIME_RANGE
PASSENGER_COUNT
CLASS
QUOTA
PNR
COACH
BERTH
BOARDING_POINT
JOURNEY_TYPE
```

### Example

Input:

```text
Show 3A trains from Mumbai to Chennai tomorrow morning.
```

Output:

```json
{
  "intent": "SEARCH_TRAIN",
  "entities": {
    "source": "Mumbai",
    "destination": "Chennai",
    "date": "tomorrow",
    "time_range": "morning",
    "class": "3A"
  }
}
```

---

# 5.6 Dataset E — Instruction / Tool Calling

### Example

```text
USER:
Mumbai se Pune ke liye 3A train batao.

SLM:
{
  "tool": "search_trains",
  "arguments": {
    "source": "Mumbai",
    "destination": "Pune",
    "class": "3A"
  }
}
```

### Tool schema

```json
{
  "name": "search_trains",
  "description": "Find trains between two stations",
  "parameters": {
    "source": "string",
    "destination": "string",
    "date": "optional date",
    "class": "optional class",
    "quota": "optional quota"
  }
}
```

### Target

**50,000+ instruction examples**

**20,000+ tool-call examples**

---

# 5.7 Dataset F — Railway Conversation Dataset

The SLM must understand multi-turn context.

Example:

```text
USER:
Mumbai se Pune train batao.

ASSISTANT:
There are several trains.

USER:
Morning wali.

ASSISTANT:
Here are the morning services.

USER:
3A mein?

ASSISTANT:
Here are the available 3A options.
```

The model therefore learns that:

```text
"Morning wali"
```

refers to the previous train-search context.

---

# 5.8 Data Quality Pipeline

```mermaid
flowchart LR
    RAW[Raw Data]
    NORMAL[Normalization]
    LANG[Language Validation]
    DEDUP[Deduplication]
    PII[PII / Sensitive Data Filtering]
    FACT[Fact Validation]
    BAL[Language Balancing]
    SPLIT[Train / Validation / Test]
    FINAL[Approved Dataset]

    RAW --> NORMAL --> LANG --> DEDUP --> PII --> FACT --> BAL --> SPLIT --> FINAL
```

### Data leakage prevention

- Deduplicate before splitting.
- Keep near-identical templates out of different splits.
- Split railway records by train/entity groups where appropriate.
- Prevent identical generated queries from appearing in both train and test.
- Maintain a frozen evaluation set.
- Do not train on benchmark test data.

---

# SLIDE 6 — CORE SLM ARCHITECTURE

# IRCTC-Query — Proposed V1 Architecture

## 6.1 Model Type

**Decoder-only Transformer**

The architecture is GPT-style and optimized for:

- Autoregressive generation
- Intent understanding
- Structured output generation
- Tool calling
- Multilingual response generation
- Low-latency inference

---

## 6.2 Proposed Configuration

| Parameter | Proposed V1 |
|---|---:|
| Architecture | Decoder-only Transformer |
| Target Parameters | ~66.7M |
| Transformer Layers | 12 |
| Hidden Dimension | 512 |
| Attention Heads | 8 |
| Head Dimension | 64 |
| FFN Dimension | 2,048 |
| Attention | Causal Multi-Head Self Attention |
| FFN | SwiGLU |
| Vocabulary | 32,000 |
| Context Window | 1,024 tokens |
| Tokenizer | SentencePiece BPE |
| Position Encoding | RoPE |
| Normalization | RMSNorm |
| Weight Tying | Input/Output embeddings |
| Framework | PyTorch |
| Precision | BF16/FP16 training where supported |
| Inference | FP16 / INT8 / INT4 experiments |

---

## 6.3 Parameter Calculation

### Token embedding

```text
32,000 × 512
= 16,384,000 parameters
```

### Per Transformer layer

Attention:

```text
Q + K + V + Output

4 × 512 × 512
≈ 1,048,576
```

SwiGLU:

```text
3 × 512 × 2,048
≈ 3,145,728
```

Total per layer:

```text
≈ 4,194,304
```

12 layers:

```text
4,194,304 × 12
≈ 50,331,648
```

Embedding:

```text
16,384,000
```

Approximate total:

```text
≈ 66,715,648 parameters
```

Additional normalization/bias parameters are small relative to the total.

### Target model size

> **Approximately 66–70M parameters**

The exact final count will depend on implementation details.

---

# 6.4 Transformer Block

```mermaid
flowchart TB
    X[Input Hidden States]
    N1[RMSNorm]
    ATT[Causal Multi-Head Self Attention]
    R1[Residual Add]
    N2[RMSNorm]
    FFN[SwiGLU Feed Forward]
    R2[Residual Add]
    OUT[Block Output]

    X --> N1 --> ATT --> R1
    X --> R1
    R1 --> N2 --> FFN --> R2
    R1 --> R2
    R2 --> OUT
```

---

# 6.5 Multi-Head Attention

For each token:

```text
Q = Query
K = Key
V = Value
```

Attention:

```text
Attention(Q,K,V)
=
softmax(QKᵀ / √dₖ)V
```

### Configuration

```text
Hidden size = 512

Heads = 8

512 / 8 = 64

Each head operates in a 64-dimensional subspace.
```

Different heads can learn relationships such as:

```text
Head 1 → Source / destination relationship
Head 2 → Train number / train name
Head 3 → Date / journey
Head 4 → Time / station
Head 5 → Class / quota
...
```

These interpretations are conceptual; actual learned attention patterns will be measured experimentally.

---

# 6.6 Causal Attention

The model cannot attend to future tokens.

```text
Token 1 → Token 1
Token 2 → Token 1,2
Token 3 → Token 1,2,3
Token 4 → Token 1,2,3,4
```

This enables next-token prediction.

---

# 6.7 Tokenizer

## Proposed tokenizer

**SentencePiece BPE**

### Vocabulary

**32K tokens**

### Training corpus

Balanced mixture of:

```text
English
Hindi
Marathi
Bengali
Telugu
Tamil
Railway terminology
Station names
Train names
Railway codes
Romanized Indic text
```

### Special considerations

The tokenizer must handle:

```text
Mumbai
मुंबई
मुंबईहून
মুম্বাই
ముంబై
மும்பை

MMCT
BBS
12952
01:10
3A
GNWL
```

---

# 6.8 Positional Encoding

## Rotary Position Embedding — RoPE

RoPE is proposed for representing token position relationships while keeping the architecture compact.

This is preferable to simply learning a large absolute position table because the project needs efficient sequence processing and future experimentation with context length.

---

# 6.9 Normalization

## RMSNorm

RMSNorm will be evaluated as the default normalization mechanism because it provides a simpler normalization operation than LayerNorm and is widely used in modern decoder architectures.

---

# SLIDE 7 — SLM TRAINING, FINE-TUNING & DISTILLATION

## 7.1 Complete Training Pipeline

```mermaid
flowchart TB
    DATA[Multilingual + Railway Data]
    CLEAN[Clean / Deduplicate / Balance]
    TOK[Train Tokenizer]
    PRE[Pretraining]
    BASE[Base SLM]
    DOMAIN[Railway Domain Adaptation]
    DOMAINMODEL[Railway Domain SLM]
    SFT[Instruction Fine-Tuning]
    TOOL[Intent + Entity + Tool Calling]
    DISTILL[Knowledge Distillation]
    QUANT[Quantization]
    EVAL[Evaluation]
    FINAL[IRCTC-Query]

    DATA --> CLEAN --> TOK
    CLEAN --> PRE --> BASE
    BASE --> DOMAIN --> DOMAINMODEL
    DOMAINMODEL --> SFT
    TOOL --> SFT
    SFT --> DISTILL --> QUANT --> EVAL --> FINAL
```

---

# 7.2 Stage 1 — Tokenizer Training

Input:

```text
Six-language corpus
+
Railway corpus
+
Romanized Indic text
```

Output:

```text
32K multilingual SentencePiece vocabulary
```

Evaluation:

- Unknown/rare token rate
- Tokens per sentence
- Language-wise token efficiency
- Railway terminology coverage

---

# 7.3 Stage 2 — Base Pretraining

### Objective

**Causal Language Modeling / Next Token Prediction**

Example:

```text
Input:
Train 12952 arrives at Mumbai at

Target:
05:30
```

### Target

```text
300–500M tokens
```

for the minimum viable experiment.

### Full target

```text
~1B+ tokens
```

if available compute and training stability support it.

### Reason

A 66–70M model can be evaluated experimentally with hundreds of millions of tokens, but a larger token budget should be used if feasible to improve language modeling quality.

---

# 7.4 Stage 3 — Railway Domain Adaptation

Continue training the base SLM using:

```text
Railway domain corpus
+
Railway documentation
+
Structured-to-text railway data
```

Target:

```text
20–50M domain tokens
```

Objective:

Improve understanding of:

```text
Train
Station
Route
PNR
RAC
WL
Fare
Quota
Coach
Berth
Tatkal
Schedule
```

---

# 7.5 Stage 4 — Supervised Fine-Tuning

Training data:

```text
Intent
+
Entity
+
Instruction
+
Conversation
+
Tool calling
```

Example:

```json
{
  "instruction": "Find trains from Mumbai to Pune tomorrow",
  "output": {
    "intent": "SEARCH_TRAIN",
    "source": "Mumbai",
    "destination": "Pune",
    "date": "tomorrow"
  }
}
```

---

# 7.6 Stage 5 — Knowledge Distillation

```mermaid
flowchart LR
    T[Large Teacher Model]
    Q[Teacher Query + Context]
    O[Teacher Output / Logits]
    S[66M Student SLM]
    L[Distillation Loss]
    F[Improved IRCTC-Query]

    Q --> T --> O
    Q --> S
    O --> L
    S --> L
    L --> S
    S --> F
```

### Teacher

A stronger general-purpose language model may be used offline to generate:

- paraphrases
- difficult examples
- multilingual variants
- tool-call examples
- reasoning traces where appropriate

### Important

Teacher-generated data must pass validation.

The teacher is **not treated as an authoritative railway source**.

---

# 7.7 Stage 6 — Quantization

Candidate deployments:

```text
FP16
INT8
INT4
```

Evaluate:

- accuracy degradation
- latency
- memory
- throughput

Goal:

> Maximum railway-task accuracy with minimum deployment cost.

---

# 7.8 Optional Parameter-Efficient Fine-Tuning

If an existing compatible base SLM is evaluated as a baseline, LoRA/PEFT can be used.

This creates an important research comparison:

```text
From-scratch IRCTC SLM
        VS
Pretrained SLM + LoRA
        VS
Domain-trained IRCTC SLM
```

---

# SLIDE 8 — MULTILINGUAL NLP + RAG + KNOWLEDGE LAYER

## 8.1 Six-Language Strategy

### Project languages

```text
1. English
2. Hindi
3. Marathi
4. Bengali
5. Telugu
6. Tamil
```

The five Indic languages were selected according to the project's defined scope.

---

# 8.2 Multilingual Architecture

```mermaid
flowchart TB
    USER[User Query]
    DETECT[Language Detection]
    NATIVE[Native Script]
    ROMAN[Romanized Indic]
    NORM[Normalization]
    SLM[IRCTC-Query SLM]
    RESPONSE[Response in User Language]

    USER --> DETECT
    DETECT --> NATIVE
    DETECT --> ROMAN
    NATIVE --> NORM
    ROMAN --> NORM
    NORM --> SLM
    SLM --> RESPONSE
```

---

# 8.3 IndicTrans2 Role

IndicTrans2 will be used as an **auxiliary multilingual NLP component**, not as the core project model.

### Uses

- Translation
- Back-translation
- Dataset augmentation
- Cross-language data generation
- Evaluation

Source:

https://github.com/AI4Bharat/IndicTrans2

---

# 8.4 IndicXlit Role

IndicXlit/Aksharantar will support experimentation with Romanized Indic input.

Example:

```text
"mala Mumbai hun Pune la jaycha aahe"
```

can be normalized toward Marathi script before SLM processing.

Source:

https://github.com/AI4Bharat/IndicXlit

---

# 8.5 RAG Architecture

RAG is used for **stable but document-heavy railway knowledge**.

### RAG candidates

```text
Tatkal rules
Cancellation policies
Refund policies
Railway terminology
Quota rules
Class descriptions
Passenger guidelines
Railway FAQs
Station facilities
Public railway documentation
```

---

## RAG Pipeline

```mermaid
flowchart LR
    DOC[Railway Documents]
    CHUNK[Chunking]
    EMB[Embedding Model]
    VDB[(Vector DB)]
    Q[User Query]
    QE[Query Embedding]
    RET[Retriever]
    CTX[Relevant Context]
    SLM[IRCTC-Query SLM]
    ANS[Grounded Response]

    DOC --> CHUNK --> EMB --> VDB
    Q --> QE --> RET
    VDB --> RET
    RET --> CTX --> SLM
    Q --> SLM
    SLM --> ANS
```

---

# 8.6 Why RAG and Database Both?

They solve different problems.

| Requirement | Technology |
|---|---|
| Train/station relationships | PostgreSQL |
| Schedule records | PostgreSQL |
| Structured filtering | PostgreSQL |
| Current API result | Live API |
| Railway policies | RAG |
| FAQs | RAG |
| Conversation state | Redis |
| User profile | PostgreSQL |
| Semantic document retrieval | Vector DB |

---

# SLIDE 9 — LIVE DATA, BACKEND & BOOKING INTEGRATION

# 9.1 Tool-Augmented SLM

The SLM should not directly access databases or external services.

Instead:

```mermaid
sequenceDiagram
    participant U as User
    participant S as IRCTC-Query SLM
    participant R as Tool Router
    participant DB as Railway DB
    participant API as Live Railway API
    participant V as Verification
    participant UI as Response

    U->>S: Natural-language query
    S->>R: Intent + entities + tool
    R->>DB: Static railway query
    R->>API: Live data request
    DB-->>V: Structured result
    API-->>V: Live result
    V->>S: Verified context
    S->>UI: Multilingual response
```

---

# 9.2 Proposed Tools

```text
search_trains()
get_train_schedule()
get_train_route()
get_train_status()

get_station_info()
get_station_live_board()

get_fare()
get_seat_availability()

get_pnr_status()

get_train_classes()
get_quota_information()

create_booking()
cancel_booking()
```

---

# 9.3 Live Train Status

RailRadar documents a live train endpoint that can return:

- current status
- delay
- current location
- next halt
- route information
- platform-related information
- diversion/cancellation-related status

Source:

https://railradar.in/docs/live-train-status

---

# 9.4 Seat Availability

RailRadar documents seat-availability functionality with parameters including:

```text
Train number
Source
Destination
Journey date
Class
Quota
```

Source:

https://railradar.in/docs/seat-availability

---

# 9.5 Live Station Board

RailRadar also documents live station arrival/departure board functionality.

Source:

https://railradar.in/docs/station-live-board

---

# 9.6 Booking Integration

### Production architecture

```mermaid
flowchart TB
    UI[User Interface]
    SLM[SLM]
    ROUTER[Booking Tool Router]
    AUTH[Authentication]
    BOOK[Authorized Railway Booking Service]
    PAY[Payment Gateway]
    CONF[Booking Confirmation]

    UI --> SLM --> ROUTER --> AUTH --> BOOK --> PAY --> CONF --> UI
```

### Important constraint

Actual IRCTC booking integration requires an appropriate authorized integration/service arrangement.

IRCTC's published policies describe approved service-provider and web-service integration mechanisms.

Sources:

- https://contents.irctc.co.in/en/Policy_for_e-ticketing_Service_Providers-2013.pdf
- https://contents.irctc.co.in/en/NormsforB2B.pdf
- https://contents.irctc.co.in/en/term_src1.html

### Academic fallback

If authorized booking access is unavailable during the project:

```text
REAL SYSTEM
Train search
Schedule
Fare
Availability
Status
PNR enquiry where available

DEMO SYSTEM
Booking workflow simulation
Passenger details
Seat selection
Mock payment
Mock PNR generation
```

The prototype will clearly label simulated confirmations.

---

# 9.7 Backend

## Proposed backend

**FastAPI + Python**

Responsibilities:

```text
/api/search
/api/schedule
/api/status
/api/fare
/api/availability
/api/pnr
/api/chat
/api/rag
/api/tools
/api/booking
```

### Internal services

```text
SLM Service
Tool Router
Railway Data Service
RAG Service
Session Service
Booking Adapter
Verification Service
Logging Service
```

---

# SLIDE 10 — TECHNOLOGY STACK, DEVELOPMENT ROADMAP & EVALUATION

# 10.1 Technology Stack

## AI / ML

```text
Python
PyTorch
Hugging Face Transformers
Hugging Face Datasets
SentencePiece
Tokenizers
Accelerate
PEFT
TRL
bitsandbytes
ONNX Runtime
```

## Multilingual NLP

```text
AI4Bharat IndicCorp
IndicTrans2
IndicXlit
Aksharantar
IndicNLP
```

## Backend

```text
Python
FastAPI
Pydantic
REST
WebSockets
```

## Database

```text
PostgreSQL
Redis
Qdrant / pgvector
```

## Frontend

```text
Next.js
React
TypeScript
Tailwind CSS
```

## Infrastructure

```text
Docker
Linux
CUDA
GPU training
ONNX / quantized inference
Git / GitHub
```

---

# 10.2 Database Architecture

```mermaid
erDiagram
    TRAIN ||--o{ TRAIN_STOP : has
    STATION ||--o{ TRAIN_STOP : contains
    TRAIN ||--o{ TRAIN_ROUTE : follows
    STATION ||--o{ TRAIN_ROUTE : belongs_to

    TRAIN {
        string train_number PK
        string train_name
        string source_code
        string destination_code
        string train_type
    }

    STATION {
        string station_code PK
        string station_name
        string city
        string state
        float latitude
        float longitude
    }

    TRAIN_STOP {
        string train_number FK
        string station_code FK
        int sequence
        time arrival
        time departure
        float distance
    }

    TRAIN_ROUTE {
        string train_number FK
        string source_code FK
        string destination_code FK
        int route_order
    }
```

---

# 10.3 Supporting Databases

### PostgreSQL

Primary structured railway database:

```text
Trains
Stations
Train stops
Routes
Classes
Quotas
Users
Conversation metadata
```

### Redis

Used for:

```text
Session state
Conversation context
API cache
Rate limiting
Temporary tool results
```

### Vector DB

Recommended:

```text
Qdrant
```

Alternative:

```text
pgvector
```

Used for:

```text
Railway policies
FAQs
Documents
Knowledge chunks
Semantic retrieval
```

---

# 10.4 Development Roadmap

## Phase 1 — Data Acquisition & Analysis

```text
Week 1–3

69K dataset analysis
Government datasets
IndicCorp
Samanantar
BPCC
Aksharantar
Railway documents
Live API evaluation
```

### Deliverable

**Data Specification + Data Dictionary**

---

## Phase 2 — Data Engineering

```text
Week 3–6

Cleaning
Normalization
Deduplication
Language balancing
Railway schema
Synthetic query generation
Intent dataset
Entity dataset
Tool-call dataset
```

### Deliverable

**Versioned training datasets**

---

## Phase 3 — Tokenizer & SLM Prototype

```text
Week 6–9

SentencePiece tokenizer
Transformer implementation
Attention
RoPE
RMSNorm
SwiGLU
Causal masking
Training loop
Checkpointing
```

### Deliverable

**IRCTC-SLM Base**

---

## Phase 4 — Training

```text
Week 9–14

Base pretraining
Railway domain adaptation
Validation
Perplexity tracking
Checkpoint evaluation
```

### Deliverable

**Railway Domain SLM**

---

## Phase 5 — Instruction & Tool Learning

```text
Week 14–17

Intent
Entities
Tool calling
Conversation context
Multilingual SFT
```

### Deliverable

**IRCTC-Query Instruct**

---

## Phase 6 — RAG + Backend + Live APIs

```text
Week 17–20

PostgreSQL
Redis
Qdrant
FastAPI
Railway tools
Live status
Fare
Availability
RAG
```

### Deliverable

**Integrated AI backend**

---

## Phase 7 — Frontend

```text
Week 20–22

Multilingual UI
Chat interface
Train results
Live status
Fare
Availability
Booking workflow
```

---

## Phase 8 — Optimization & Evaluation

```text
Week 22–25

Knowledge distillation
INT8
INT4
ONNX
Latency
Memory
Accuracy
```

---

## Phase 9 — Final Evaluation & Documentation

```text
Week 25+

Research comparison
Ablation study
Error analysis
Demo
Research paper
Final report
```

---

# 10.5 Evaluation Framework

## Language Modeling

```text
Perplexity
Next-token loss
```

## Intent

```text
Accuracy
Precision
Recall
Macro F1
```

## Entity Extraction

```text
Entity Precision
Entity Recall
Entity F1
```

## Tool Calling

```text
Tool Selection Accuracy
Argument Exact Match
Argument F1
Invalid Tool Call Rate
```

## Multilingual

Evaluate separately:

```text
English
Hindi
Marathi
Bengali
Telugu
Tamil
```

## Generation

Use:

```text
ROUGE
BLEU where appropriate
Human evaluation
Factuality
Response relevance
```

## System

```text
Latency
Tokens/sec
RAM
VRAM
Model size
Cold-start time
API latency
RAG retrieval latency
```

## Reliability

```text
Hallucination rate
Unsupported claim rate
Tool failure recovery
Live-data freshness
```

---

# 10.6 Research Experiment Matrix

The final project should not evaluate only one model.

### Experiment A — Baseline

```text
Generic compact SLM
```

### Experiment B

```text
Baseline
+
Railway Domain Adaptation
```

### Experiment C

```text
Domain SLM
+
Six-language SFT
```

### Experiment D

```text
Multilingual SLM
+
Tool Calling
```

### Experiment E

```text
Distilled SLM
```

### Experiment F

```text
Distilled
+
INT8
```

---

# Research Comparison

```mermaid
flowchart LR
    A[Generic SLM]
    B[+ Railway Domain]
    C[+ Multilingual SFT]
    D[+ Tool Calling]
    E[+ Distillation]
    F[+ Quantization]

    A --> B --> C --> D --> E --> F
```

The objective is to determine:

> **How much railway-domain and multilingual specialization improves railway task performance while preserving the efficiency advantage of a small model.**

---

# APPENDIX A — COMPLETE DATASET INVENTORY

## A.1 Railway Structured Data

| Source | Type | Role | Priority |
|---|---|---|---|
| Existing ~69K dataset | Structured timetable | Core DB + domain corpus | P0 |
| data.gov.in Train Time Table | Government | Validation/reference | P0 |
| data.gov.in Railway Station | Government | Station master data | P0 |
| RailRadar | Live API | Dynamic information | P0 |
| Indian Railways enquiry | Official | PNR/reference | P1 |
| IRCTC | Official | Booking/integration | P1 |

---

## A.2 General Language Data

| Source | Purpose |
|---|---|
| IndicCorp | General multilingual language learning |
| Samanantar | English–Indic parallel data |
| BPCC | Indic parallel corpus |
| FLORES-200 | Translation evaluation |
| IndicGLUE | Indic NLU evaluation |
| Wikipedia/public corpora | Supplementary language coverage |

---

## A.3 Transliteration

| Source | Purpose |
|---|---|
| Aksharantar | Roman/native word pairs |
| IndicXlit | Transliteration model |

---

## A.4 Railway AI Dataset

### Proposed final structure

```text
dataset/
│
├── pretraining/
│   ├── en/
│   ├── hi/
│   ├── mr/
│   ├── bn/
│   ├── te/
│   └── ta/
│
├── railway_domain/
│   ├── structured_to_text/
│   ├── railway_docs/
│   ├── railway_terms/
│   └── multilingual/
│
├── instruction/
│   ├── search/
│   ├── schedule/
│   ├── fare/
│   ├── status/
│   ├── availability/
│   ├── pnr/
│   └── booking/
│
├── entities/
│
├── tool_calls/
│
├── conversations/
│
└── evaluation/
    ├── en/
    ├── hi/
    ├── mr/
    ├── bn/
    ├── te/
    └── ta/
```

---

# APPENDIX B — INTENT & ENTITY TAXONOMY

## B.1 Intent Hierarchy

```mermaid
flowchart TB
    ROOT[Railway User Intent]

    ROOT --> INFO[Information]
    ROOT --> SEARCH[Search]
    ROOT --> LIVE[Live]
    ROOT --> RES[Reservation]
    ROOT --> POLICY[Policy]

    INFO --> SCHEDULE
    INFO --> ROUTE
    INFO --> STATION
    INFO --> CLASS
    INFO --> QUOTA

    SEARCH --> TRAIN_SEARCH
    SEARCH --> FARE
    SEARCH --> AVAIL

    LIVE --> STATUS
    LIVE --> BOARD
    LIVE --> PNR

    RES --> BOOK
    RES --> CANCEL

    POLICY --> TATKAL
    POLICY --> RAC
    POLICY --> WL
    POLICY --> REFUND
```

---

# APPENDIX C — TOOL CONTRACT DESIGN

## C.1 Train Search

```json
{
  "tool": "search_trains",
  "arguments": {
    "source": "MMCT",
    "destination": "PUNE",
    "date": "2026-09-01",
    "time_range": "morning",
    "class": "3A",
    "quota": "GN"
  }
}
```

## C.2 Live Status

```json
{
  "tool": "get_train_status",
  "arguments": {
    "train_number": "12952",
    "journey_date": "2026-09-01"
  }
}
```

## C.3 Fare

```json
{
  "tool": "get_fare",
  "arguments": {
    "train_number": "12952",
    "source": "MMCT",
    "destination": "NDLS",
    "date": "2026-09-01",
    "class": "3A",
    "quota": "GN"
  }
}
```

## C.4 Availability

```json
{
  "tool": "get_seat_availability",
  "arguments": {
    "train_number": "12952",
    "source": "MMCT",
    "destination": "NDLS",
    "date": "2026-09-01",
    "class": "3A",
    "quota": "GN"
  }
}
```

---

# APPENDIX D — RESPONSE SAFETY / VERIFICATION

## Dynamic Data Verification

Every dynamic response should carry metadata:

```json
{
  "source": "live_api",
  "retrieved_at": "2026-08-30T21:00:00+05:30",
  "verified": true
}
```

The final response generator should know:

```text
STATIC_KNOWLEDGE
LIVE_DATA
USER_PROVIDED
MODEL_GENERATED
```

---

## Hallucination Prevention

### Rule 1

If live data is required:

```text
Call tool.
```

### Rule 2

If tool fails:

```text
Do not invent result.
```

### Rule 3

If information is unavailable:

```text
Tell user that it is unavailable.
```

### Rule 4

For booking:

```text
Only authorized confirmation = real booking.
```

---

# APPENDIX E — PROJECT RESEARCH CONTRIBUTION

The project is not intended to be presented as merely:

> "A chatbot for booking train tickets."

The research contribution should be framed as:

### **A compact multilingual railway-domain SLM and tool-augmented architecture for resource-efficient natural-language railway assistance.**

### Research Questions

#### RQ1

Can a ~66–70M parameter Transformer learn useful railway-domain language understanding?

#### RQ2

How much does railway-domain adaptation improve intent/entity performance?

#### RQ3

How does six-language training affect model quality across languages?

#### RQ4

Can a compact SLM reliably generate structured railway tool calls?

#### RQ5

How much performance is retained after INT8/INT4 quantization?

#### RQ6

Can RAG + live tools reduce hallucination compared with pure model generation?

---

# APPENDIX F — ABLATION STUDY

| Experiment | Domain | Multilingual | SFT | Tools | Distillation | Quantization |
|---|---:|---:|---:|---:|---:|---:|
| A | No | Yes | No | No | No | No |
| B | Yes | Yes | No | No | No | No |
| C | Yes | Yes | Yes | No | No | No |
| D | Yes | Yes | Yes | Yes | No | No |
| E | Yes | Yes | Yes | Yes | Yes | No |
| F | Yes | Yes | Yes | Yes | Yes | INT8 |
| G | Yes | Yes | Yes | Yes | Yes | INT4 |

---

# APPENDIX G — FEASIBILITY STRATEGY

## Why the project is feasible

### The model is intentionally small

```text
~66–70M parameters
```

instead of a multi-billion parameter model.

### Existing datasets reduce data acquisition risk

The project already has:

```text
~69K railway records
```

and can supplement them with public Indian-language and railway datasets.

### Existing multilingual models reduce language-data engineering risk

IndicTrans2 and IndicXlit can be used for auxiliary data processing and augmentation.

### External APIs reduce the need to predict dynamic information

The SLM does not need to memorize:

```text
current fare
current availability
current delay
```

### Modular architecture

Each component can be independently developed:

```text
SLM
Database
RAG
API Layer
Frontend
```

---

# APPENDIX H — FALLBACK PLAN

If full SLM pretraining is not computationally feasible:

```mermaid
flowchart LR
    A[Full From-Scratch SLM]
    B[Reduced Pretraining]
    C[Domain Adaptation]
    D[Existing Small Base Model]
    E[LoRA / PEFT]
    F[Knowledge Distillation]

    A --> B --> C
    A --> D --> E
    C --> F
    E --> F
```

The project remains valid because the research comparison itself becomes:

```text
From-scratch compact Transformer
VS
Pretrained compact model + railway specialization
```

The final selection will be based on:

```text
Accuracy
Resource Usage
Training Cost
Latency
Model Size
Data Availability
```

---

# APPENDIX I — EXPECTED FINAL SYSTEM

```mermaid
flowchart TB
    USER[User]

    subgraph CLIENT["Client"]
        WEB[Next.js Web App]
        MOBILE[Optional Mobile Client]
    end

    subgraph AI["AI Layer"]
        LANG[Language / Transliteration]
        SLM[IRCTC-Query ~66–70M]
        CONTEXT[Conversation Context]
        ROUTER[Tool Router]
    end

    subgraph DATA["Data Layer"]
        PG[(PostgreSQL)]
        REDIS[(Redis)]
        QDRANT[(Qdrant)]
        DOCS[Railway Documents]
    end

    subgraph EXTERNAL["External Services"]
        RR[RailRadar / Live Data Provider]
        IR[Official / Authorized Railway Services]
        PAY[Payment Provider]
    end

    USER --> WEB
    USER --> MOBILE

    WEB --> LANG
    MOBILE --> LANG

    LANG --> SLM
    SLM <--> CONTEXT
    SLM --> ROUTER

    ROUTER --> PG
    ROUTER --> REDIS
    ROUTER --> QDRANT
    DOCS --> QDRANT

    ROUTER --> RR
    ROUTER --> IR
    IR --> PAY

    PG --> SLM
    QDRANT --> SLM
    RR --> SLM
    IR --> SLM

    SLM --> WEB
    SLM --> MOBILE
```

---

# FINAL PROPOSED ARCHITECTURE

```text
                         IRCTC-QUERY
                              │
          ┌───────────────────┼───────────────────┐
          │                   │                   │
          ▼                   ▼                   ▼
    Multilingual           Railway             Dynamic
    Language Layer         SLM                 Services
          │                   │                   │
          │             ~66–70M params             │
          │                   │                   │
          │        Decoder-only Transformer        │
          │                   │                   │
          │        12 Layers / 8 Heads             │
          │        512 Hidden / 2048 FFN           │
          │        32K BPE / 1024 Context          │
          │                   │                   │
          └───────────────────┼───────────────────┘
                              │
                   Intent + Entity + Tools
                              │
          ┌───────────────────┼───────────────────┐
          ▼                   ▼                   ▼
     PostgreSQL              RAG              Live APIs
     Railway DB           Qdrant               Status
     Timetable            Policies             Fare
     Stations             FAQs                 Availability
     Routes                                      PNR
          │                   │                   │
          └───────────────────┼───────────────────┘
                              ▼
                    Verification Layer
                              │
                              ▼
                    Multilingual Response
                              │
                              ▼
                           USER
```

---

# FINAL PROJECT OBJECTIVE

> **To design, develop and evaluate a lightweight multilingual Small Language Model specialized for Indian railway-domain natural-language understanding, capable of interpreting user queries across English, Hindi, Marathi, Bengali, Telugu and Tamil, generating structured railway intents and tool calls, retrieving grounded railway knowledge through RAG, and interacting with live/authorized railway services for real-time assistance.**

---

# SOURCE DIRECTORY

## Railway Data & Official Sources

1. Indian Railways Train Time Table — Open Government Data  
   https://www.data.gov.in/catalog/indian-railways-train-time-table

2. Railway Station — Open Government Data  
   https://www.data.gov.in/catalog/railway-station

3. Indian Railways PNR Enquiry  
   https://indianrail.gov.in/enquiry/PNR/PnrEnquiry.html

4. IRCTC  
   https://www.irctc.co.in/

5. IRCTC E-ticketing / Services  
   https://contents.irctc.co.in/en/term_src1.html

6. IRCTC Integration Policy  
   https://contents.irctc.co.in/en/Policy_for_e-ticketing_Service_Providers-2013.pdf

7. IRCTC B2B Web Services Norms  
   https://contents.irctc.co.in/en/NormsforB2B.pdf

---

## Live Railway APIs

8. RailRadar Live Train Status  
   https://railradar.in/docs/live-train-status

9. RailRadar Seat Availability  
   https://railradar.in/docs/seat-availability

10. RailRadar Station Live Board  
    https://railradar.in/docs/station-live-board

---

## Indian Language / AI Datasets

11. AI4Bharat IndicNLP Suite / IndicCorp  
    https://github.com/AI4Bharat/indicnlp_suite

12. Samanantar  
    https://huggingface.co/datasets/ai4bharat/samanantar

13. IndicTrans2  
    https://github.com/AI4Bharat/IndicTrans2

14. IndicXlit  
    https://github.com/AI4Bharat/IndicXlit

15. Aksharantar  
    https://huggingface.co/datasets/ai4bharat/Aksharantar

16. FLORES-200  
    https://huggingface.co/datasets/facebook/flores

---

# FINAL DESIGN DECISIONS FOR PROJECT REVIEW 1

| Area | Proposed Decision |
|---|---|
| Project | IRCTC-Query |
| Languages | English + Hindi + Marathi + Bengali + Telugu + Tamil |
| Core model | Decoder-only Transformer |
| Model size | ~66–70M parameters |
| Layers | 12 |
| Hidden | 512 |
| Attention | 8 heads |
| Head dimension | 64 |
| FFN | 2048 |
| Activation | SwiGLU |
| Position | RoPE |
| Normalization | RMSNorm |
| Context | 1024 |
| Vocabulary | 32K |
| Tokenizer | SentencePiece BPE |
| ML framework | PyTorch |
| General corpus | IndicCorp |
| Parallel corpus | Samanantar / BPCC |
| Transliteration | IndicXlit / Aksharantar |
| Railway dataset | Existing ~69K records |
| Government data | data.gov.in railway datasets |
| Domain corpus | 20–50M tokens |
| Pretraining | 300–500M minimum; ~1B+ target |
| SFT | Intent + entity + tool + conversation |
| Distillation | Teacher → compact SLM |
| RAG | Railway rules / FAQs / policies |
| Structured DB | PostgreSQL |
| Cache/context | Redis |
| Vector DB | Qdrant / pgvector |
| Backend | FastAPI |
| Frontend | Next.js / React |
| Live data | RailRadar or other authorized/provider endpoint |
| Booking | Authorized IRCTC integration only |
| Optimization | INT8 / INT4 / ONNX experiments |
| Evaluation | Accuracy, F1, perplexity, tool accuracy, latency, memory, hallucination |
| Final output | Multilingual railway AI assistant |

---

# One-Sentence Presentation Pitch

> **IRCTC-Query is a compact, multilingual, railway-domain Small Language Model that converts natural-language queries in six languages into verified railway actions by combining a custom Transformer SLM with structured railway data, RAG, and live/authorized railway services.**
