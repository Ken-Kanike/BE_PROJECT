# 🎨 IRCTC-Query Frontend — Production Next.js PWA
## Dual-Pane Conversational Interface + Live Multi-Agent Telemetry Inspector + Multilingual Voice UI

> **STATUS:** **Implemented & PWA Enabled**  
> **FRAMEWORK:** Next.js (App Router) + TypeScript + Tailwind CSS.  
> **PLATFORMS:** Responsive Web & Installable Mobile App (Android & iOS PWA).

---

## 📌 1. Design & Architecture

Designed specifically for Indian Railways passengers, the frontend combines an intuitive conversational interface with real-time AI transparency:

1. **Dual-Pane Experience (Desktop):**
   - **Left Pane (Conversational Canvas):** Multi-turn chat timeline, 7-language selector (Hindi, English, Hinglish, Marathi, Bengali, Tamil, Telugu), voice recording with Web Speech API, quick suggestion chips, and rich action cards.
   - **Right Pane (Multi-Agent Swarm Telemetry):** Real-time 5-step execution stepper (Memory Recall ➔ Guardrail ➔ SLM Reasoning ➔ Specialist Worker ➔ Synthesis), 8-agent swarm status matrix, and live syntax-highlighted JSON schema inspector.

2. **Mobile Adaptive Mode (Smartphones):**
   - Automatically collapses into a sleek mobile app layout with a top tab switcher: **"💬 Chat Canvas"** and **"⚡ Swarm Telemetry"**.
   - Installable on mobile home screens as a standalone PWA via `public/manifest.json` and `public/sw.js`.

---

## 🃏 2. Embedded Railway Action Cards

Instead of plain text walls, responses render rich interactive widgets:
- **`LiveStatusCard`:** Train name, train number, current station, next halt with ETA, distance covered, and dynamic delay badge (`✓ ON TIME` or `⚠️ 14 mins late`).
- **`TrainSearchCard`:** Timetable between stations, departure/arrival times, travel duration, travel class badges (1A, 2A, 3A, SL), and direct booking link.
- **`PNRStatusCard`:** 10-digit PNR, chart preparation status, confirmation probability (e.g. `98% High Chance`), and passenger coach/berth allocation.
- **`PolicyCard`:** Official Indian Railways rule summary, match similarity percentage, citation document name, and expandable full legal clause.
- **`IRCTCBookingCard`:** Verified pre-filled official IRCTC booking handoff button.

---

## 🗂️ 3. Folder Structure

```
frontend/
├── public/
│   ├── manifest.json                  ← PWA manifest (standalone display)
│   ├── sw.js                          ← Service worker for offline caching
│   └── favicon.ico
│
├── src/
│   ├── app/
│   │   ├── layout.tsx                 ← Root layout with PWA meta & fonts
│   │   ├── page.tsx                   ← Main Dual-Pane Assistant Dashboard
│   │   └── globals.css                ← Midnight Railway Glassmorphic styling
│   │
│   ├── hooks/
│   │   └── useChatStream.ts           ← Consumes FastAPI SSE stream (/api/chat)
│   │
│   └── components/
│       ├── cards/
│       │   ├── LiveStatusCard.tsx     ← GPS delay & station progress card
│       │   ├── TrainSearchCard.tsx    ← Timetables & class badges card
│       │   ├── PNRStatusCard.tsx      ← RAC/CNF badge & berth allocation
│       │   ├── PolicyCard.tsx         ← Official policy citation card
│       │   └── IRCTCBookingCard.tsx   ← IRCTC checkout handoff card
│       │
│       └── telemetry/
│           └── TelemetryInspector.tsx ← Real-time 8-agent swarm inspector
│
├── next.config.ts                     ← Next.js API proxy rewrites
├── tsconfig.json                      ← TypeScript configuration
└── package.json                       ← Project dependencies
```

---

## 🚀 4. Running Locally

```bash
cd frontend
npm install
npm run dev
```

Open 👉 **`http://localhost:3000`** in your browser.
The frontend automatically proxies `/api/*` requests to the FastAPI backend running on `http://127.0.0.1:8000`.

---

## ☁️ 5. 1-Click Deployment (Vercel)

1. Push your repository to GitHub.
2. Go to [vercel.com](https://vercel.com) and import the `frontend` folder.
3. Set the environment variable:
   ```env
   NEXT_PUBLIC_BACKEND_URL=https://your-backend.onrender.com
   ```
4. Click **Deploy**. Vercel will automatically provision a permanent, global HTTPS URL at **$0 cost**.
