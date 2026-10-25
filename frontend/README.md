# 🎨 IRCTC-Query Frontend — Official Indian Railways AI Portal
## Multi-Page IRCTC Government Experience + Master Flow Copilot (सारथी) + In-App Booking & ERS

> **STATUS:** **Production Ready & Multi-Page Activated**  
> **AESTHETIC:** Official Indian Railways Portal Theme (Navy `#213d77`, Saffron `#fb792b`, Off-white `#f4f6fa`).  
> **FRAMEWORK:** Next.js 16 (App Router) + TypeScript + Vanilla CSS Design Tokens.  
> **PLATFORMS:** Responsive Web, Desktop, & Installable Mobile PWA (Android & iOS).

---

## 📌 1. Design & Architecture

Designed to mirror the official **Indian Railway Catering and Tourism Corporation (IRCTC)** portal with authentic government branding and modern agentic intelligence:

1. **Official Government Header & Top Utility Strip:**
   - **Top Utility Bar:** Live Indian Standard Time (IST) running clock, accessibility font size scaling (`A- A A+`), 7-language selector (Hindi, English, Tamil, Telugu, Gujarati, Marathi, Bengali), and national alert ticker.
   - **Branding:** Indian Railways circular emblem, CRIS compliance mark, and official IRCTC logo.
   - **Primary Navigation Bar:** Links to Home, Trains, PNR Status, Live GPS, Station Boards, My Bookings (`मेरी बुकिंग`), and Settings.

2. **Authentic Vande Bharat Hero & 3-Tab Booking Card:**
   - **Tab 1: टिकट आरक्षण (Book Ticket):** Station code search with swap button, calendar date picker, quota dropdown (General, Tatkal, Premium Tatkal, Ladies, Divyangjan), and class filter (All, 1A, 2A, 3A, CC, SL).
   - **Tab 2: पीएनआर स्थिति (PNR Status):** Instant 10-digit PNR query bar with fast lookup.
   - **Tab 3: चार्ट / वेकेंसी (Charts / Vacancy):** Live train vacant berth chart inspector.

3. **Autonomous Master Flow Copilot (सारथी):**
   - Slide-over drawer accessible from the floating action badge (`🤖 सारथी AI Copilot`).
   - Integrated Web Speech API microphone for hands-free regional voice input.
   - **Remote UI Control:** Can auto-fill forms, navigate between portal pages, pop up the document upload tool, or trigger checkout for illiterate or elderly passengers.
   - **Full Multilingual Voice Output & Brahmic Transcription Engine:**
     - Automatic voice output speaking responses across all 7 supported Indian languages (English, Hindi, Bengali, Marathi, Gujarati, Telugu, and Tamil).
     - **Brahmic Transcription Provider (`toDevanagariPhonetic`):** Transliterates Gujarati (`0x0A80`), Telugu (`0x0C00`), and Tamil (`0x0B80`) into Devanagari phonetics, allowing native Indic TTS engines (e.g. `hi-IN` on Windows) to articulate 100% of regional words without skipping non-Latin characters. Marathi and English/Hindi/Bengali are routed to their verified native voices.
     - **Master Voice Toggle:** Clean, single-tap master mute/unmute control in the Copilot header (enabled by default) with automatic welcome greeting playback.
     - **Streaming TTS Fallback:** Next.js backend proxy route (`/api/tts`) delivering chunked natural Indic voice streaming without browser referrer restrictions.

---

## 🌐 2. Multi-Page Portal Directory

| Route | Page Name | Core Responsibilities |
|---|---|---|
| `/` | **Home Portal** | Official header, Vande Bharat banner, 3-tab reservation card, quick feature showcase. |
| `/trains` | **Train Search & Seat Matrix** | Live seat availability across classes, dynamic fare breakdown, and 1-click booking. |
| `/pnr` | **Live PNR Status Tracker** | 10-digit PNR lookup with ML confirmation probability score and coach/berth details. |
| `/live` | **Live Train Running Status** | Real-time GPS station halt timeline, delay minutes, and next scheduled station. |
| `/stations` | **Station Live Departure Board** | Digital railway platform board with upcoming arrivals & departures. |
| `/bookings` | **My Bookings (`मेरी बुकिंग`)** | History of confirmed e-tickets, PNRs, passenger records, and ERS links. |
| `/bookings/[pnr]` | **Printable ERS Ticket** | Official Electronic Reservation Slip with scannable QR code, CRIS barcode & print button. |
| `/settings` | **Language & System Health** | Indic voice/dialect switcher and live system liveness diagnostics. |
| `/api/tts` | **Streaming TTS Engine** | Server-side proxy for chunked regional audio delivery with automatic header sanitization. |

---

## 💳 3. In-App Autonomous Booking & Concession Proof

- **In-App Razorpay Checkout Modal (`RazorpayCheckoutModal.tsx`):** Pre-configured with test mode keys (`rzp_test_...`), verifying payments locally without external redirects.
- **In-App Document Drop Tool (`DocumentDropModal.tsx`):** Drag-and-drop or camera capture for Senior Citizen / Divyangjan concession ID proofs.
- **Printable ERS Ticket:** Pixel-perfect official IRCTC ticket with `@media print` styling for 1-click printing or PDF export.

---

## 🗂️ 4. Folder Structure

```
frontend/
├── public/
│   ├── manifest.json                  ← PWA manifest (standalone display)
│   ├── sw.js                          ← Service worker for offline caching
│   └── favicon.ico
│
├── src/
│   ├── app/
│   │   ├── layout.tsx                 ← Root layout with IRCTCAppShell & Razorpay script
│   │   ├── page.tsx                   ← Official IRCTC Home Portal (3-tab card)
│   │   ├── globals.css                ← IRCTC Corporate CSS Design System & print styles
│   │   ├── trains/page.tsx            ← Live train search & seat matrix
│   │   ├── pnr/page.tsx               ← Live PNR status tracker
│   │   ├── live/page.tsx              ← Live GPS train running tracker
│   │   ├── stations/page.tsx          ← Live station departure boards
│   │   ├── bookings/page.tsx          ← Confirmed bookings list
│   │   ├── bookings/[pnr]/page.tsx    ← Printable official ERS ticket slip
│   │   ├── settings/page.tsx          ← Language & system diagnostics
│   │   └── api/tts/route.ts           ← Streaming Indic TTS audio route proxy
│   │
│   ├── components/
│   │   ├── layout/
│   │   │   ├── IRCTCTopUtilityBar.tsx ← Live IST clock, font scaling & language bar
│   │   │   ├── IRCTCHeader.tsx        ← Indian Railways emblem, IRCTC logo & nav
│   │   │   ├── IRCTCFooter.tsx        ← CRIS compliance, legal & safety badges
│   │   │   └── IRCTCAppShell.tsx      ← Global client shell managing Copilot & modals
│   │   │
│   │   └── copilot/
│   │       ├── MasterCopilotDrawer.tsx    ← AI सारथी slide-over assistant with voice mic
│   │       ├── RazorpayCheckoutModal.tsx  ← In-app test payment checkout
│   │       └── DocumentDropModal.tsx      ← Concession proof upload modal
│   │
│   └── hooks/
│       ├── useChatStream.ts           ← Consumes FastAPI SSE stream (/api/chat)
│       └── useUIRemoteControl.ts      ← Listens to copilot ui_actions for DOM control
│
├── next.config.ts                     ← Next.js API proxy rewrites to :8000
├── tsconfig.json                      ← TypeScript configuration
└── package.json                       ← Project dependencies
```

---

## 🚀 5. Running Locally

### Development Server
```bash
cd frontend
npm run dev
```

### Production Build & Server (Fastest)
```bash
cd frontend
npm run build
npm run start
```

Open 👉 **`http://localhost:3000`** in your browser.
