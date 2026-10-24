# IRCTC Multi-Agent Autonomous Railway Portal: Deep Architecture & Execution Plan

**Author:** DeepMind Antigravity Team  
**Architecture Version:** 3.0.0  
**Target Platform:** Next.js 16 (App Router + PWA) + FastAPI Python 8-Agent Swarm + RailRadar 2026 APIs + Razorpay + Free SMTP / Resend

---

## 1. System Vision & The "Illiterate Passenger" Autonomous Copilot

Indian Railways serves over 24 million passengers daily, including millions of rural, elderly, and semi-literate citizens who find complex drop-down forms and multi-step web checkout portals overwhelming.

Our solution is **not just a passive chatbot sitting in a corner**, but an **Autonomous Flow-Driven Master Copilot ( सारथी / SAARTHI )**:
1. **Speaks & Listens in Natural Mother Tongue**: Powered by Indic Voice (Web Speech API + Fast Text-to-Speech) in Hindi, Marathi, Gujarati, Bengali, Tamil, Telugu, and English.
2. **Autonomous UI Navigation & Form Control**: When the passenger speaks (*"Mujhe kal Mumbai se Delhi jana hai"*), the Copilot actively types into the website's search box, selects the stations, picks the date, navigates to the `/trains` page, highlights the best train, and fills out the passenger names and berth preferences automatically.
3. **Interactive Document Drop Tool**: When concessions (Senior Citizen, Divyangjan disability, Student, Tatkal ID) are needed, the agent triggers an in-chat visual Drag-and-Drop / Camera upload popup (*"Kripya apna certificate ya ID card upload karein"*).
4. **Autonomous In-App Checkout & Razorpay Test Payment**: Guides the passenger through the fare breakdown and triggers the Razorpay popup.
5. **Instant E-Ticket Generation & 100% Free Email Dispatch**: Generates an official IRCTC Electronic Reservation Slip (ERS) with 10-digit PNR and QR code, stores it in the database, and automatically sends it as a PDF/HTML attachment to the user's email address via free SMTP.

---

## 2. Master Copilot State-Flow Architecture

```mermaid
stateDiagram-v2
    [*] --> IDLE_OR_GREETING : User lands on site / clicks Mic
    IDLE_OR_GREETING --> ROUTE_EXTRACTION : User speaks/types destination
    
    state ROUTE_EXTRACTION {
        [*] --> RESOLVE_STATIONS : Extract Origin & Dest
        RESOLVE_STATIONS --> CONTROL_UI_SEARCH_BOX : Remote-control Form & Auto-Type
        CONTROL_UI_SEARCH_BOX --> NAVIGATE_TRAINS_PAGE : Navigate to /trains
    }

    ROUTE_EXTRACTION --> TRAIN_SELECTION : Shows trains + RailRadar live seats
    
    state TRAIN_SELECTION {
        [*] --> EXPLAIN_CLASSES : "Tejas me 3A available hai, Paschim me SL"
        EXPLAIN_CLASSES --> SELECT_CLASS : User picks train & class
    }

    TRAIN_SELECTION --> PASSENGER_DATA_COLLECTION : Copilot opens booking modal
    
    state PASSENGER_DATA_COLLECTION {
        [*] --> ASK_NAME_AGE : "Yatri ka naam aur umar bataiye"
        ASK_NAME_AGE --> ASK_BERTH : "Lower berth chahiye ya Upper?"
        ASK_BERTH --> CHECK_CONCESSION : Senior / Divyangjan detected?
    }

    PASSENGER_DATA_COLLECTION --> DOCUMENT_DROP_POPUP : If ID/Certificate needed
    DOCUMENT_DROP_POPUP --> PASSENGER_DATA_COLLECTION : File verified & attached
    
    PASSENGER_DATA_COLLECTION --> FARE_BREAKDOWN : Calculate Base + GST via RailRadar
    FARE_BREAKDOWN --> PAYMENT_GATEWAY : Trigger in-app Razorpay modal
    
    state PAYMENT_GATEWAY {
        [*] --> RAZORPAY_POPUP : Trigger Checkout.js
        RAZORPAY_POPUP --> VERIFY_SIGNATURE : Verify HMAC SHA256
    }

    PAYMENT_GATEWAY --> TICKET_ISSUANCE : Payment Successful
    
    state TICKET_ISSUANCE {
        [*] --> GENERATE_PNR : Issue 10-Digit PNR (e.g. 4521896325)
        GENERATE_PNR --> SAVE_DB : Insert record into bookings table
        SAVE_DB --> RENDER_RECEIPT : Generate Official IRCTC ERS Receipt
        RENDER_RECEIPT --> DISPATCH_EMAIL : Send email with attached ticket
    }

    TICKET_ISSUANCE --> [*] : "Aapki ticket book ho gayi hai aur email par bhej di hai!"
```

---

## 3. UI Remote-Control Protocol (Bidirectional Agent-to-DOM Bridge)

The Copilot communicates over Server-Sent Events (SSE) / JSON stream with a standardized **UI Command Protocol**. Whenever the AI decides to perform an action on behalf of the user, it embeds a `ui_actions` payload:

```json
{
  "type": "UI_ACTION_BUNDLE",
  "actions": [
    {
      "action": "NAVIGATE",
      "target_url": "/trains?from=MMCT&to=NDLS&date=2026-10-26"
    },
    {
      "action": "FORM_AUTOFILL",
      "form_id": "irctc_reservation_form",
      "fields": {
        "source": "MMCT (Mumbai Central)",
        "destination": "NDLS (New Delhi)",
        "date": "2026-10-26",
        "travel_class": "3A",
        "quota": "GN"
      }
    },
    {
      "action": "POPUP_DOCUMENT_DROP",
      "doc_type": "DIVYANGJAN_CONCESSION_CERTIFICATE",
      "title": "दिव्यांगजन रियायत प्रमाण पत्र (Document Required)",
      "description": "कृपया अपना रेलवे रियायत प्रमाण पत्र या यूडीआईडी कार्ड अपलोड करें।",
      "allowed_extensions": [".jpg", ".png", ".pdf"],
      "field_key": "divyangjan_card"
    },
    {
      "action": "TRIGGER_RAZORPAY_CHECKOUT",
      "order_id": "order_RNW483920194",
      "amount_inr": 2175,
      "train_name": "Tejas Rajdhani Express (#12951)",
      "pnr_temp": "4521896325"
    },
    {
      "action": "SCROLL_AND_HIGHLIGHT",
      "selector": "#train-12951-3A",
      "pulse_color": "#fb792b"
    }
  ]
}
```

A dedicated React Hook (`useUIRemoteControl.ts`) listens to incoming actions and animates form inputs, triggers smooth scrolling, opens modals, and switches tabs in real time.

---

## 4. In-App Document Drop Tool (`<DocumentDropModal />`)

For passengers who struggle with complex upload forms:
1. The AI Copilot directly pops up a high-contrast, accessibility-friendly **Drop Zone**:
   - Big intuitive icons: 📁 Drag & Drop File | 📷 Click Photo from Phone / Webcam.
   - Dual-language instructions (e.g. Hindi: *"यहाँ अपना आधार कार्ड या प्रमाण पत्र खींचकर लाएं या फोटो खींचें"*).
2. Client-side instant preview (image thumbnail or PDF icon) + file size check (< 5MB).
3. Uploads to `POST /api/upload/document`:
   - Saves securely in `backend/uploads/{session_id}/`.
   - Returns verified status back to the Copilot state graph.
   - The Copilot immediately responds: *"धन्यवाद! आपका प्रमाण पत्र सफलतापूर्वक प्राप्त हो गया है।"*

---

## 5. Free Email Ticket Dispatch Engine

### 100% Free Email Architecture
We will use **Python standard library (`aiosmtplib` / `email.mime`)** with **Gmail SMTP** (or alternatively Resend free tier):
- **Cost:** ₹0.00 / $0.00 (100% Free).
- **Daily Quota:** 500 emails per day on standard free Gmail account (plenty for testing, production demos, and evaluation).
- **Setup:** User creates a standard 16-character Google "App Password" (takes 30 seconds).

### Email Content & Attachment
The email is an official **IRCTC Electronic Reservation Slip (ERS)**:
- **HTML Layout**: Official IRCTC Navy & Saffron branding, Indian Railways seal, PNR barcode header.
- **Booking Summary**: Train Number, Name, Class, Quota, Date of Journey, Scheduled Departure & Arrival.
- **Passenger Allocation Table**: Name, Age, Gender, Booking Status (`CNF`), Coach (`B3`), Berth Number (`42`), Berth Type (`Lower Berth`).
- **Fare Breakdown & Tax Invoice**: Base Fare, Superfast charge, Reservation fee, GST (5%), Total Paid via Razorpay, Razorpay Payment ID.
- **Attached Printable Ticket**: Downloadable PDF/HTML E-Ticket file.

---

## 6. Multi-Page IRCTC Portal Structure

The frontend will be built as a multi-page Next.js App Router application matching the official IRCTC portal:

```
frontend/src/
├── app/
│   ├── layout.tsx                # Master IRCTC Layout (Top Bar, Nav, Footer, Razorpay script)
│   ├── page.tsx                  # Home: Vande Bharat Hero + 3-Tab Reservation Card
│   ├── trains/
│   │   └── page.tsx              # Train Search: RailRadar Live Seats & Fare Matrix
│   ├── pnr/
│   │   └── page.tsx              # 10-Digit PNR Tracker + ML Confirmation Predictor
│   ├── live/
│   │   └── page.tsx              # Live GPS Train Tracking + Station Halts Timeline
│   ├── stations/
│   │   └── page.tsx              # Live Station Arrivals & Departures Board
│   ├── bookings/
│   │   ├── page.tsx              # My Bookings List
│   │   └── [pnr]/
│   │       └── page.tsx          # Official Printable Electronic Reservation Slip (ERS)
│   ├── settings/
│   │   └── page.tsx              # Language, Voice Audio, API Status
│   └── globals.css               # Official IRCTC Theme (Navy #213d77, Saffron #fb792b)
├── components/
│   ├── copilot/
│   │   ├── MasterCopilotDrawer.tsx  # Floating/dockable autonomous assistant
│   │   ├── CopilotVoiceMic.tsx      # Indic Speech-to-Text & TTS engine
│   │   ├── DocumentDropModal.tsx    # Drag-and-drop document upload tool
│   │   └── RazorpayCheckoutModal.tsx # In-app Razorpay payment trigger
│   ├── irctc/
│   │   ├── IRCTCTopUtilityBar.tsx   # IST Clock, A- A A+, Languages, Alerts
│   │   ├── IRCTCHeader.tsx          # Indian Railways Emblem, IRCTC Logo, Navigation
│   │   ├── IRCTCFooter.tsx          # Official disclaimer, security seals, links
│   │   └── TicketReservationCard.tsx # 3-Tab Form (Booking, PNR, Chart/Vacancy)
│   └── cards/
│       ├── ETicketReceiptCard.tsx   # Official IRCTC ERS ticket with QR code
│       ├── SeatAvailabilityCard.tsx # RailRadar seat matrix (3A, 2A, 1A, SL)
│       ├── FareBreakdownCard.tsx    # Dynamic distance & GST calculator
│       └── CoachPositionCard.tsx    # Platform coach alignment visualizer
└── hooks/
    ├── useUIRemoteControl.ts        # Agent-to-DOM autonomous control engine
    ├── useIndicVoice.ts             # Multilingual speech recognition & synthesis
    └── useChatStream.ts             # Direct SSE streaming to FastAPI backend
```

---

## 7. Required Environment Variables

Here is the exact checklist of environment variables needed. The user can add them to the root `.env`:

```env
# ==========================================
# 1. RAILRADAR 2026 API (Already Configured)
# ==========================================
RAIL_RADAR_API_KEY=rg_75495a710a984eee9d21b6f7082a25bc
RAIL_RADAR_BASE_URL=https://api.railradar.in/v1

# ==========================================
# 2. RAZORPAY TEST PAYMENT (Already Configured)
# ==========================================
NEXT_PUBLIC_RAZORPAY_KEY_ID="rzp_test_fllYL7w4K3aJOZ"
RAZORPAY_KEY_SECRET="2kBMmSrnisubODqOjdzvUuWD"

# ==========================================
# 3. 100% FREE EMAIL DISPATCH (GMAIL SMTP)
# ==========================================
# (You can use any personal Gmail account for free.
# Go to: Google Account > Security > 2-Step Verification > App Passwords > Generate)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your_email@gmail.com
SMTP_PASSWORD=your_16_digit_app_password
EMAIL_FROM_NAME="IRCTC Railway Ticketing Service"
```

*(Note: If SMTP credentials are not yet entered, the backend will automatically generate the official E-Ticket PDF/HTML in `backend/tickets/` and display a "Download / View E-Ticket" button directly in the chat and on `/bookings`, ensuring nothing ever breaks!)*

---

## 8. Detailed Phased Implementation Roadmap

### Phase 1: Backend Core, Database, Razorpay & Free Email
1. **Database Extension (`db/database.py`)**:
   - Create `bookings` table and helper methods (`create_booking`, `get_booking_by_pnr`, `list_user_bookings`).
2. **Razorpay & Payment Router (`backend/app/api/payment.py`)**:
   - `POST /api/payment/create-order`: Calculates fare via RailRadar, creates Razorpay Order ID.
   - `POST /api/payment/verify`: Verifies Razorpay HMAC SHA256 signature, generates 10-digit PNR, records payment, triggers email.
3. **Document Upload Router (`backend/app/api/upload.py`)**:
   - `POST /api/upload/document`: Handles drag-and-drop document uploads, stores in `backend/uploads/`.
4. **Email & E-Ticket Service (`backend/app/services/email_service.py` & `ticket_generator.py`)**:
   - Generates official IRCTC HTML/PDF tickets with QR codes.
   - Sends email via `aiosmtplib` with fallback local ticket storage.
5. **RailRadar Client Enhancements (`backend/app/services/railradar_client.py`)**:
   - Integrate `GET /trains/{number}/seats` (Seat Availability).
   - Integrate `GET /trains/{number}/fare` (Fare Calculator).
   - Integrate `GET /trains/{number}/coaches/{stn}` (Coach Platform Position).

### Phase 2: Frontend Design System & Master Navigation
1. **Design System Overhaul (`frontend/src/app/globals.css`)**:
   - Replace vibe-coded neon palette with authentic IRCTC Corporate Theme:
     - Navy Blue `#213d77` header and card borders.
     - Saffron Orange `#fb792b` CTA buttons.
     - Crisp Government Portal typography and accessibility buttons.
2. **Global Components**:
   - `IRCTCTopUtilityBar.tsx`: IST clock, language switcher, A- A A+ font scaler, alert ticker.
   - `IRCTCHeader.tsx`: Indian Railways emblem, IRCTC logo, primary nav items (`Book Ticket`, `PNR`, `Live GPS`, `My Bookings`, `AI Copilot`).
   - `IRCTCFooter.tsx`: Official portal footer with safety seals and copyright.

### Phase 3: Multi-Page Implementations
1. **Home (`/`)**:
   - Vande Bharat hero banner with floating 3-tab Reservation Card (`टिकट आरक्षण`, `पीएनआर स्थिति`, `चार्ट / वेकेंसी`).
2. **Train Search (`/trains`)**:
   - Station-to-station train search results.
   - RailRadar live seat availability forecast and dynamic fare cards.
   - In-app "Book" triggers the booking flow.
3. **10-Digit PNR Tracker (`/pnr`)**:
   - Live PNR status search, chart status, and confirmation probability.
4. **Live GPS Tracker (`/live`)**:
   - Train live GPS running status and station halt timeline.
5. **My Bookings & ERS Slip (`/bookings` & `/bookings/[pnr]`)**:
   - Booking history list.
   - Official printable IRCTC Electronic Reservation Slip with print/PDF button.

### Phase 4: Master Copilot Autonomous Engine (Saarthi)
1. **UI Remote-Control Hook (`useUIRemoteControl.ts`)**:
   - Interprets `UI_ACTION_BUNDLE` commands from backend: auto-fills forms, switches tabs, scrolls to components, and changes routes.
2. **In-App Document Drop Modal (`DocumentDropModal.tsx`)**:
   - Interactive modal that appears when the AI requests ID or concession proof.
3. **In-App Razorpay Modal (`RazorpayCheckoutModal.tsx`)**:
   - Pops up Razorpay Checkout.js with the pre-calculated fare.
4. **Indic Voice Mic (`CopilotVoiceMic.tsx`)**:
   - Real-time speech-to-text in Hindi, English, etc., with voice synthesis.
5. **Master Copilot Slide-Over Drawer**:
   - Dockable AI assistant present on all pages, preserving the 8-agent swarm telemetry.

### Phase 5: End-to-End Verification
- **Test 1**: Illiterate voice/text user asks *"Mujhe kal Mumbai se Delhi jana hai"* -> Copilot auto-fills home form and navigates to `/trains`.
- **Test 2**: Tamil user selects Tamil and sends *"நான் மும்பை இருந்து சென்னை செல்ல ட்ரெய்னு பார்க்க விரும்புகிறேன்"* -> Copilot resolves MMCT to MAS, extracts intent, and displays Tamil train cards and responds in fluent Tamil.
- **Test 3**: User chooses 3A -> Copilot asks passenger names and age -> User uploads ID via Drop tool -> Copilot triggers Razorpay demo checkout.
- **Test 4**: User completes demo payment -> PNR generated -> Saved to SQLite/Supabase -> Official E-Ticket rendered on screen -> Email dispatched with ticket attachment.
- **Test 5**: User goes to `/bookings` or `/pnr` and views the issued ticket.

---

## 9. Comprehensive Multilingual Engine Fix (Tamil, Telugu, Gujarati, Bengali, Marathi, Hindi, English)

### 9.1 Root Cause of Current Failure in Tamil
In the user's test:
- User selected: `தமிழ் (Tamil)`
- User typed: `நான் மும்பை இருந்து சென்னை செல்ல ட்ரெய்னு காப்பீடு விரும்புகிறேன்.` (I want to see trains from Mumbai to Chennai in Tamil).
- **Failure Point 1**: Station Resolver in `railradar_client.py` only contained English and Hindi words (`"MUMBAI"`, `"DELHI"`, `"मुंबई"`). It lacked the Tamil script words `மும்பை` (Mumbai) and `சென்னை` (Chennai).
- **Failure Point 2**: `slm_dispatcher.py` route regex was expecting `from ... to ...` or `से ... की ...`. In Tamil, the grammar uses post-positions: `மும்பை இருந்து` (`இருந்து` = from) and `சென்னை செல்ல` (`செல்ல` = to go/destination).
- **Failure Point 3**: In `synthesizer.py`, when a card wasn't generated, lines 113–114 returned a hardcoded Hindi string (`मैं आपकी रेलवे सहायता के लिए उपस्थित हूँ...`) instead of Tamil (`நான் உங்கள் ரயில்வே உதவியாளர்...`).

### 9.2 Complete Multilingual Script Lexicon & Resolvers

We are adding native-script city entities across all 7 supported Indian languages to `STATION_CODES`:

| City | English | Hindi / Marathi (Devanagari) | Tamil (தமிழ்) | Telugu (తెలుగు) | Bengali (বাংলা) | Gujarati (ગુજરાતી) | Code |
|---|---|---|---|---|---|---|---|
| **Mumbai** | Mumbai | मुंबई | மும்பை | ముంబై | মুম্বাই | મુંબઈ | `MMCT` |
| **Delhi** | Delhi | दिल्ली / नई दिल्ली | தில்லி / டெல்லி | ఢిల్లీ | দিল্লি | દિલ્હી | `NDLS` |
| **Chennai** | Chennai | चेन्नई | சென்னை | చెన్నై | চেন্নাই | ચેન્નાઈ | `MAS` |
| **Kolkata** | Kolkata / Howrah | कोलकाता / हावड़ा | கொல்கத்தா / ஹவுரா | కోల్‌కతా / హౌరా | কলকাতা / হাওড়া | કોલકાતા / હાવડા | `HWH` |
| **Bangalore** | Bengaluru | बेंगलुरु | பெங்களூரு | బెంగళూరు | বেঙ্গালুরু | બેંગલુરુ | `SBC` |
| **Pune** | Pune | पुणे | புனே | పూణే | পুনে | પુણે | `PUNE` |
| **Ahmedabad**| Ahmedabad | अहमदाबाद | அகமதாபாத் | అహ్మదాబాద్ | আহমেদাবাদ | અમદાવાદ | `ADI` |
| **Hyderabad**| Hyderabad / Secunderabad | हैदराबाद | ஹைதராபாத் | హైదరాబాద్ | হায়দ্রাবাদ | હૈદરાબાદ | `SC` |

### 9.3 Multilingual Grammar & Intent Parsers

1. **Route Prepositions & Post-positions**:
   - **Tamil**: `(?:இருந்து|முதல்)\s+([^\s]+)\s+(?:செல்ல|வரை|க்கு)\s+([^\s]+)` + keywords `ரயில்` (rail), `ட்ரெய்ன்` (train), `வண்டி` (vandi), `டிக்கெட்` (ticket), `பயணம்` (travel).
   - **Gujarati**: `([^\s]+)\s+થી\s+([^\s]+)\s+(?:સુધી|ની|માટે)\s+ટ્રેન`
   - **Bengali**: `([^\s]+)\s+থেকে\s+([^\s]+)\s+(?:যাওয়ার|পর্যন্ত)\s+ট্রেন`
   - **Telugu**: `([^\s]+)\s+నుండి\s+([^\s]+)\s+(?:వరకు|కి)\s+రైలు`
   - **Marathi**: `([^\s]+)\s+ते\s+([^\s]+)\s+(?:दरम्यान|कडे)\s+गाडी`

2. **Full Native Conversational Fallbacks & Policy Responses**:
   - In `synthesizer.py`, provide native greetings, route summaries, policy answers, and booking deep-links across all 7 languages without ever defaulting to Hindi when another language is selected.

