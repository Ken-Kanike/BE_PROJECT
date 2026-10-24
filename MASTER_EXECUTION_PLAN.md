# IRCTC Master Autonomous Railway Portal: Complete End-to-End Execution Plan

**Project:** IRCTC-Query Multi-Agent Autonomous Railway System  
**Version:** 4.0.0 (Production Blueprint)  
**Execution Order:**  
`1. Complete Backend Implementation` ➔ `2. Comprehensive Backend Testing` ➔ `3. Complete Frontend Overhaul` ➔ `4. End-to-End System Testing & Verification`

---

## Executive Summary of User Requirements & Core Pillars

1. **Multilingual Precision Across 7 Indian Languages**:
   - Native-script station extraction and intent resolution for **Tamil (தமிழ்)**, **Telugu (తెలుగు)**, **Gujarati (ગુજરાતી)**, **Bengali (বাংলা)**, **Marathi (मराठी)**, **Hindi (हिन्दी)**, and **English**.
   - Zero hardcoded fallback to Hindi when another language is selected.
2. **Master Flow Copilot (सारथी / SAARTHI) for Elderly & Semi-Literate Passengers**:
   - Voice & text guided assistant that actively operates the website on the passenger's behalf.
   - Remote-controls UI forms, navigates pages, asks for missing passenger details, and triggers modals.
3. **In-App Interactive Document Drop Tool**:
   - In-chat pop-up modal for drag-and-drop or camera capture of Aadhaar, Divyangjan disability ID, Senior Citizen, or Tatkal proof.
4. **Autonomous In-App Booking & Razorpay Payment Integration**:
   - In-app checkout with fare calculation via RailRadar.
   - Demo test payments via Razorpay (`rzp_test_fllYL7w4K3aJOZ`).
5. **100% Free Email Ticket Dispatch Engine**:
   - Automated generation of Official IRCTC Electronic Reservation Slip (ERS) with 10-digit PNR and QR code.
   - Dispatches PDF/HTML ticket directly to user's email via free Gmail SMTP (with fallback local ticket storage).
6. **Multi-Page Official IRCTC Portal UI**:
   - Authentic visual identity matching the user's reference image: Navy Blue (`#213d77`), Saffron Orange (`#fb792b`), Indian Railways circular emblem, IRCTC logo, Vande Bharat hero banner, and the 3-tab Reservation Card (`टिकट आरक्षण`, `पीएनआर स्थिति`, `चार्ट / वेकेंसी`).
   - Dedicated pages: Home (`/`), Trains & Seats (`/trains`), PNR Tracker (`/pnr`), Live GPS (`/live`), Station Boards (`/stations`), My Bookings & E-Tickets (`/bookings`), and Settings (`/settings`).

---

# PART 1: BACKEND IMPLEMENTATION SPECIFICATION

### 1.1 Database Schema & Engine (`db/database.py` & `db/irctc_query.db`)
- **New Table: `bookings`**:
  ```sql
  CREATE TABLE IF NOT EXISTS bookings (
      booking_id TEXT PRIMARY KEY,
      pnr_number TEXT UNIQUE NOT NULL,
      train_number TEXT NOT NULL,
      train_name TEXT NOT NULL,
      source_station TEXT NOT NULL,
      destination_station TEXT NOT NULL,
      journey_date TEXT NOT NULL,
      travel_class TEXT NOT NULL,
      quota TEXT DEFAULT 'GN',
      passengers_json TEXT NOT NULL, -- JSON array of {name, age, gender, berth_preference, coach, berth_no, status}
      total_fare REAL NOT NULL,
      payment_status TEXT DEFAULT 'PENDING', -- PENDING, PAID, FAILED
      razorpay_order_id TEXT,
      razorpay_payment_id TEXT,
      contact_email TEXT,
      contact_phone TEXT,
      document_attached TEXT, -- Filepath of uploaded concession proof
      created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
  );
  ```
- **New Database Manager Methods**:
  - `create_booking(booking_data: dict) -> dict`: Inserts pending booking record.
  - `update_booking_payment(booking_id: str, payment_id: str, status: str) -> bool`: Confirms payment and activates ticket.
  - `get_booking_by_pnr(pnr: str) -> Optional[dict]`: Retrieves booking for PNR tracking.
  - `list_bookings(limit: int = 50) -> list[dict]`: Retrieves booking history for the `/bookings` page.

### 1.2 Configuration & Environment Management (`backend/app/config.py`)
- Read new environment variables:
  - `NEXT_PUBLIC_RAZORPAY_KEY_ID`: Loaded from `.env` (defaults to `"rzp_test_fllYL7w4K3aJOZ"`).
  - `RAZORPAY_KEY_SECRET`: Loaded from `.env` (defaults to `"2kBMmSrnisubODqOjdzvUuWD"`).
  - `SMTP_HOST`: Defaults to `"smtp.gmail.com"`.
  - `SMTP_PORT`: Defaults to `587`.
  - `SMTP_USER`: Loaded from `.env`.
  - `SMTP_PASSWORD`: Loaded from `.env`.
  - `EMAIL_FROM_NAME`: Defaults to `"IRCTC Official Railway Ticketing"`.
  - `TICKETS_DIR`: Path to `backend/tickets` (auto-created if missing).
  - `UPLOADS_DIR`: Path to `backend/uploads` (auto-created if missing).

### 1.3 RailRadar Client Suite Extensions (`backend/app/services/railradar_client.py`)
Extend with authentic Indian Railways endpoints:
- **Comprehensive Multilingual Station Code Lexicon (`STATION_CODES`)**:
  - Mapping English, Hindi, Tamil, Telugu, Bengali, Gujarati, and Marathi names:
    - Mumbai: `["MUMBAI", "मुंबई", "மும்பை", "ముంబై", "মুম্বাই", "મુંબઈ", "MMCT", "CSMT", "BCT"]` ➔ `MMCT`
    - Delhi: `["DELHI", "NEW DELHI", "दिल्ली", "नई दिल्ली", "தில்லி", "டெல்லி", "ఢిల్లీ", "দিল্লি", "દિલ્હી", "NDLS"]` ➔ `NDLS`
    - Chennai: `["CHENNAI", "चेन्नई", "சென்னை", "చెన్నై", "চেন্নাই", "ચેન્નાઈ", "MAS"]` ➔ `MAS`
    - Kolkata/Howrah: `["KOLKATA", "HOWRAH", "कोलकाता", "हावड़ा", "கொல்கத்தா", "ஹவுரா", "কলকাতা", "কোల్‌కతా", "HWH"]` ➔ `HWH`
    - Bangalore: `["BANGALORE", "BENGALURU", "बेंगलुरु", "பெங்களூரு", "బెంగళూరు", "SBC"]` ➔ `SBC`
    - Pune: `["PUNE", "पुणे", "புனே", "పూణే", "PUNE"]` ➔ `PUNE`
    - Ahmedabad: `["AHMEDABAD", "अहमदाबाद", "அகமதாபாத்", "అహ్మదాబాద్", "અમદાવાદ", "ADI"]` ➔ `ADI`
- **Method: `get_seat_availability(train_number: str, quota: str = "GN")`**:
  - Calls `GET /trains/{number}/seats` on RailRadar.
  - Fallback: Calculates authentic quota availability (3A: AVL 42, 2A: RAC 4, SL: WL 18, 1A: AVL 6).
- **Method: `get_fare_breakdown(train_number: str, source: str, destination: str, travel_class: str)`**:
  - Calls `GET /trains/{number}/fare` on RailRadar.
  - Calculates Base Fare, Superfast Surcharge, Reservation Fee, GST (5%), and Total Fare.
- **Method: `get_coach_position(train_number: str, station_code: str)`**:
  - Calls `GET /trains/{number}/coaches/{stn}` on RailRadar.
  - Returns platform alignment (e.g. Engine ➔ B1 ➔ B2 ➔ B3 halts opposite Staircase 2).
- **Method: `get_station_live_board(station_code: str, hours: int = 4)`**:
  - Calls `GET /stations/{code}/live` on RailRadar.
  - Returns real-time arriving and departing trains with platforms.

### 1.4 Multilingual SLM Semantic Dispatcher Overhaul (`backend/app/agents/slm_dispatcher.py`)
- **Native Script Intent Extraction**:
  - **Tamil**: Detects `(?:இருந்து|முதல்)\s+([^\s]+)\s+(?:செல்ல|வரை|க்கு)\s+([^\s]+)` and keywords `ரயில்`, `ட்ரெய்ன்`, `வண்டி`, `டிக்கெட்`, `காப்பீடு`, `காம்பிட`.
  - **Gujarati**: Detects `([^\s]+)\s+થી\s+([^\s]+)\s+(?:સુધી|ની|માટે)\s+ટ્રેન`.
  - **Telugu**: Detects `([^\s]+)\s+నుండి\s+([^\s]+)\s+(?:వరకు|కి)\s+రైలు`.
  - **Bengali**: Detects `([^\s]+)\s+থেকে\s+([^\s]+)\s+(?:যাওয়ার|পর্যন্ত)\s+ট্রেন`.
  - **Marathi**: Detects `([^\s]+)\s+ते\s+([^\s]+)\s+(?:दरम्यान|कडे)\s+गाडी`.
- **Flow Copilot Commands**:
  - Detects form autofill requests, missing passenger details, concession uploads, and payment readiness.
  - Outputs `ui_actions` bundles (navigation, form fill, highlight, document popup, checkout popup).

### 1.5 Multilingual Synthesizer Overhaul (`backend/app/agents/synthesizer.py`)
- **Zero English/Hindi Defaulting**:
  - When language is `ta` (Tamil), all responses, card intros, status summaries, and conversational fallbacks are strictly generated in authentic Tamil:
    - Default conversational fallback: `"நான் உங்கள் IRCTC ரயில்வே உதவியாளர். ரயில் நிலை, PNR அல்லது டிக்கெட் விதிகள் பற்றி கேட்கலாம்."`
    - Tamil Train Search: `"{src} முதல் {dst} வரை {count} ரயில்கள் கிடைக்கின்றன:"`
    - Tamil PNR Status: `"PNR {pnr} ({train_name}) நிலை: {status}. உறுதிப்படுத்தல் வாய்ப்பு: {prob}."`
  - Same complete translations for **Telugu (`te`)**, **Gujarati (`gu`)**, **Bengali (`bn`)**, **Marathi (`mr`)**, **Hindi (`hi`)**, and **English (`en`)**.

### 1.6 Razorpay Payment Engine Router (`backend/app/api/payment.py`)
- `POST /api/payment/create-order`:
  - Request: `{ "train_number": str, "source": str, "dest": str, "travel_class": str, "passengers": list, "quota": str, "contact_email": str, "contact_phone": str }`
  - Calculates official fare via RailRadar fare service.
  - Calls Razorpay Orders API (`POST https://api.razorpay.com/v1/orders`) with HTTP Basic Auth (`KEY_ID:KEY_SECRET`).
  - Creates a temporary booking record in `bookings` with status `PENDING`.
  - Returns `{ "order_id": str, "amount": int, "currency": "INR", "booking_id": str, "key_id": str }`.
- `POST /api/payment/verify`:
  - Request: `{ "booking_id": str, "razorpay_order_id": str, "razorpay_payment_id": str, "razorpay_signature": str }`
  - Verifies HMAC SHA256 signature using `RAZORPAY_KEY_SECRET`.
  - On valid signature:
    - Generates unique 10-digit PNR (e.g. `4521896325`).
    - Allocates Coach (e.g. `B3`) and Berth numbers (e.g. `42 - Lower Berth`).
    - Updates booking status to `PAID`.
    - Triggers E-Ticket generation and email dispatch.
    - Returns `{ "status": "SUCCESS", "pnr_number": str, "booking_id": str, "e_ticket_url": str }`.

### 1.7 Document Drop & Upload Router (`backend/app/api/upload.py`)
- `POST /api/upload/document`:
  - Accepts `multipart/form-data` file upload (ID proof, Divyangjan certificate, Senior citizen verification).
  - Validates file type (`.jpg`, `.png`, `.pdf`) and size (< 5MB).
  - Saves file securely in `backend/uploads/`.
  - Returns `{ "status": "UPLOADED", "file_name": str, "file_path": str, "message": "Document verified and attached." }`.

### 1.8 Free Email & E-Ticket Service (`backend/app/services/email_service.py` & `ticket_generator.py`)
- **`ticket_generator.py`**:
  - Compiles authentic IRCTC Electronic Reservation Slip (ERS) in HTML & SVG.
  - Includes Indian Railways header, IRCTC logo, PNR barcode, QR Code encoding PNR + Train + Passenger details, Coach/Berth table, and GST Tax breakdown.
  - Saves printable file to `backend/tickets/ERS_{pnr_number}.html`.
- **`email_service.py`**:
  - Connects to Gmail SMTP (`smtp.gmail.com:587`) via Python's standard `smtplib` / `email.mime`.
  - Attaches the generated ERS ticket and sends email to passenger's `contact_email`.
  - If SMTP credentials are not configured, logs a graceful fallback notice and ensures the ticket remains 100% accessible locally and via REST API (`GET /api/bookings/{pnr}/ticket`).

### 1.9 Booking & Trains API Endpoints (`backend/app/api/bookings.py` & `train.py`)
- `GET /api/bookings`: Returns all booked tickets.
- `GET /api/bookings/{pnr}`: Returns booking details and passenger allocation for a PNR.
- `GET /api/bookings/{pnr}/ticket`: Returns HTML/PDF representation of the official ticket.
- `GET /api/trains/{number}/seats`: Real-time seat availability across classes.
- `GET /api/trains/{number}/fare`: Distance and fare calculator breakdown.
- `GET /api/stations/{code}/live`: Station live arrivals and departures.

---

# PART 2: COMPREHENSIVE BACKEND TESTING SUITE

Before writing any frontend code, we will execute an end-to-end automated backend test script (`backend/test_backend_full_v2.py`) validating:
1. **Multilingual Station & Intent Extraction**:
   - Tamil query: *"நான் மும்பை இருந்து சென்னை செல்ல ட்ரெய்னு காப்பீடு விரும்புகிறேன்"* ➔ Extracts `MMCT`, `MAS`, `search_trains`, and returns Tamil synthesis.
   - Gujarati query: *"મુંબઈ થી દિલ્હી ની ટ્રેન બતાવો"* ➔ Extracts `MMCT`, `NDLS`, and returns Gujarati synthesis.
   - Hindi query: *"मुंबई से दिल्ली की ट्रेन बताओ"* ➔ Extracts `MMCT`, `NDLS`, and returns Hindi synthesis.
2. **RailRadar Extension Tests**:
   - `GET /api/trains/12951/seats` returns 200 OK with class seat forecast.
   - `GET /api/trains/12951/fare` returns 200 OK with fare components.
   - `GET /api/stations/NDLS/live` returns 200 OK with station departures.
3. **Document Upload Test**:
   - `POST /api/upload/document` with mock certificate returns 200 OK and persists file in `backend/uploads/`.
4. **Razorpay & In-App Booking Lifecycle Test**:
   - `POST /api/payment/create-order` creates Razorpay order and pending booking record.
   - `POST /api/payment/verify` simulates valid payment, issues 10-digit PNR, updates database, and generates printable ERS ticket.
5. **Database Persistence Test**:
   - Verify `bookings` record can be queried via `GET /api/bookings/{pnr}`.
6. **E-Ticket Generation & Email Engine Test**:
   - Verify `ERS_{pnr}.html` is created in `backend/tickets/` with valid QR code and passenger data.

---

# PART 3: FRONTEND OVERHAUL SPECIFICATION

### 3.1 Design System Overhaul (`frontend/src/app/globals.css`)
- **Official IRCTC Color Tokens**:
  - `--irctc-navy: #213d77`
  - `--irctc-dark-navy: #082b5e`
  - `--irctc-saffron: #fb792b`
  - `--irctc-orange-hover: #ea580c`
  - `--irctc-bg: #f4f6fa`
  - `--irctc-surface: #ffffff`
  - `--irctc-border: #dbe2ea`
  - `--irctc-text-primary: #1e293b`
  - `--irctc-text-muted: #64748b`
- **Government Portal Components**:
  - Crisp card shadows, high-contrast accessible inputs, and official rounded badges.
  - Print styles (`@media print`) for printing the ERS ticket without UI headers/footers.

### 3.2 Global Layout & Navigation (`frontend/src/components/layout/`)
- **`IRCTCTopUtilityBar.tsx`**:
  - Live IST date & time clock (`24-Oct-2026 [16:30:00]`).
  - Accessibility font size buttons (`A-`, `A`, `A+`).
  - Native language selector (Hindi, English, Tamil, Telugu, Gujarati, Bengali, Marathi).
  - IRCTC Alert ticker.
- **`IRCTCHeader.tsx`**:
  - Left: Official Indian Railways Circular Emblem (`भारतीय रेल / INDIAN RAILWAYS`).
  - Right: Official IRCTC Corporate Logo.
  - Navigation links: `Home`, `Book Ticket`, `PNR Status`, `Live Train GPS`, `Station Live Board`, `My Bookings`, `AI Copilot (सारथी)`.
- **`IRCTCFooter.tsx`**:
  - Official CRIS/IRCTC disclaimer, security badges, payment partners, and copyright.

### 3.3 Core Pages Implementation
1. **Home Page (`frontend/src/app/page.tsx`)**:
   - High-definition Indian Railways Vande Bharat hero background matching the reference screenshot.
   - Floating 3-Tab Reservation Card:
     - **Tab 1: Ticket Reservation (`टिकट आरक्षण`)**: From (`से`) station autocomplete, To (`तक`) station, Date picker, Class dropdown, Quota dropdown, Concession checkboxes, and Saffron `Find Trains` (`ट्रेन खोजें`) CTA.
     - **Tab 2: PNR Status (`पीएनआर स्थिति`)**: Quick 10-digit PNR input.
     - **Tab 3: Chart / Vacancy (`चार्ट / वेकेंसी`)**: Train number and boarding station chart lookup.
2. **Train Search Results Page (`frontend/src/app/trains/page.tsx`)**:
   - Train list between stations with departure/arrival/duration.
   - Real-time **Seat Availability Forecast Matrix** (`3A: AVAILABLE 42`, `2A: RAC 4`, `SL: WL 18`) and Fare breakdown.
   - Clicking a class opens the in-app passenger checkout modal.
3. **PNR Tracking Page (`frontend/src/app/pnr/page.tsx`)**:
   - Search any 10-digit PNR.
   - Displays passenger chart status, coach, berth, chart preparation, and ML confirmation probability score.
4. **Live Train GPS Tracking Page (`frontend/src/app/live/page.tsx`)**:
   - Real-time station halt timeline, current GPS station, and delay minutes.
5. **Station Live Departure Board (`frontend/src/app/stations/page.tsx`)**:
   - Digital railway departure board with incoming and outgoing trains for NDLS, MMCT, HWH, etc.
6. **My Bookings & E-Ticket Slip (`frontend/src/app/bookings/page.tsx` & `[pnr]/page.tsx`)**:
   - Displays all confirmed bookings.
   - Official printable Electronic Reservation Slip (ERS) with QR code, IRCTC watermarks, and **"Print / Download Ticket"** button.
7. **Settings Page (`frontend/src/app/settings/page.tsx`)**:
   - Language preferences, voice feedback toggle, and backend health diagnostics.

### 3.4 Master Flow Copilot Engine (सारथी) & Modals
- **`MasterCopilotDrawer.tsx`**:
  - Collapsible slide-over drawer accessible from any page via a floating badge.
  - Multi-agent swarm telemetry stepper with real-time SSE execution view.
- **`useUIRemoteControl.ts`**:
  - React hook listening to Copilot's `ui_actions`:
    - Auto-types station names into inputs.
    - Selects dates and classes.
    - Navigates routes (`/trains`, `/pnr`, `/bookings`).
    - Opens the Document Drop Modal or Razorpay Modal automatically.
- **`DocumentDropModal.tsx`**:
  - Drag-and-drop file upload zone + Camera capture option.
  - Instructions in user's native language.
  - Uploads to `/api/upload/document` and feeds verification back to the AI.
- **`RazorpayCheckoutModal.tsx`**:
  - Integrates `https://checkout.razorpay.com/v1/checkout.js`.
  - Pops up official Razorpay payment modal with test credentials.
  - Triggers backend verification and redirects to `/bookings/{pnr}` upon success.
- **`CopilotVoiceMic.tsx`**:
  - Web Speech API speech-to-text and speech synthesis in 7 Indian languages.

---

# PART 4: END-TO-END SYSTEM TESTING & VERIFICATION

1. **Test Journey 1 (Tamil Voice/Text Passenger)**:
   - User speaks in Tamil: *"நான் மும்பை இருந்து சென்னை செல்ல ட்ரெய்னு காப்பீடு விரும்புகிறேன்"*
   - Verify Copilot autofills Mumbai (`MMCT`) and Chennai (`MAS`), navigates to `/trains`, displays Tamil train cards, and responds in Tamil.
2. **Test Journey 2 (Semi-Literate Booking with Concession)**:
   - Copilot asks: *"Passenger ka naam aur umar?"* -> User replies: *"Ramesh, age 68, Divyangjan"*.
   - Copilot detects concession requirement and pops up `<DocumentDropModal />`.
   - User uploads mock certificate -> Copilot acknowledges and calculates concession fare.
3. **Test Journey 3 (Razorpay Payment & Ticket Dispatch)**:
   - Copilot pops up Razorpay checkout -> User clicks test UPI/Card success.
   - Backend verifies HMAC signature, issues 10-digit PNR, allocates coach and berth, updates SQLite.
   - Official E-Ticket renders on screen with QR code.
   - Email is dispatched with ticket attachment (or stored in `backend/tickets/` if SMTP is not configured).
4. **Test Journey 4 (PNR & Live Tracking)**:
   - User goes to `/pnr` and queries the newly generated PNR -> verifies instant status recall.

---

# APPROVAL CHECKLIST FOR USER

Before starting execution, please confirm:
- [ ] Backend implementation plan approved (Database, Multilingual Engine, Razorpay, Document Drop, Email, RailRadar extensions).
- [ ] Backend testing plan approved (100% automated test suite before touching frontend).
- [ ] Frontend implementation plan approved (Official IRCTC Theme, Multi-page Next.js App Router, Flow Copilot, Document Drop, Razorpay).
- [ ] Ready to start Step 1 (Backend Implementation).
