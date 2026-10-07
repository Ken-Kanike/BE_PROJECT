# 🎨 IRCTC-Query Frontend — Production Next.js 14 Build Plan
## Dual-Pane Conversational PWA + SSE Streaming Stream + Multilingual Voice UI

---

## 📌 1. Architecture & Design Principles

The frontend for IRCTC-Query bridges the deep AI capabilities of the SLM and live railway APIs into a **flawless, ultra-fast consumer experience**:

- **Framework:** **Next.js 14 (App Router)** with TypeScript for speed and SEO.
- **PWA (Progressive Web App):** Installable on Android and iOS smartphones with home-screen launch, standalone window mode, and offline asset caching.
- **Dual-Pane Experience:**
  - **Conversational Chat Canvas:** Multi-turn conversational flow with embedded rich railway widgets (not plain text replies).
  - **Live Telemetry & Pipeline Inspector:** Real-time visibility into the 4-step execution stages (Memory Recall → Neural Token Generation → Live API Execution → Grounded Answer).
- **Native Indic Typography:** Built-in Google Fonts support for Devanagari, Bengali, Telugu, Tamil, and Latin scripts.
- **Voice Ingestion:** Browser-native SpeechRecognition and Web Audio API waveform visualizer for regional voice queries.

```
┌────────────────────────────────────────────────────────────────────────┐
│                        NEXT.JS 14 PWA APPLICATION                      │
├───────────────────────────────────┬────────────────────────────────────┤
│     LEFT PANE: CHAT TIMELINE      │     RIGHT PANE: LIVE TELEMETRY     │
├───────────────────────────────────┼────────────────────────────────────┤
│ • Native Multilingual Bubbles     │ • Real-Time Pipeline Stepper:      │
│ • Rich Embedded Action Cards:     │   1. Memory Recall (Upstash)       │
│   - LiveStatusCard (GPS Stepper)  │   2. SLM Reasoning (TinyLlama)     │
│   - TrainSearchResultCard         │   3. Tool Call: get_running_status │
│   - PNRStatusCard (Berth badge)   │   4. Response Synthesized          │
│   - IRCTC Official Booking Link   │ • Live JSON & Latency Inspector    │
├───────────────────────────────────┴────────────────────────────────────┤
│ BOTTOM BAR: Text Input + 7-Language Switcher + Audio Voice Microphone  │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 🗂️ 2. Component File Structure

```
frontend/
├── README.md                          ← Architecture summary
├── BUILD_PLAN.md                      ← THIS FILE
├── package.json                       ← Next.js dependencies
├── next.config.js                     ← PWA service worker configuration
├── tsconfig.json
│
├── public/
│   ├── manifest.json                  ← PWA manifest
│   ├── icons/                         ← App icons (192x192, 512x512)
│   └── favicon.ico
│
└── src/
    ├── app/
    │   ├── layout.tsx                 ← Root layout with fonts & providers
    │   ├── page.tsx                   ← Main Dual-Pane Assistant Dashboard
    │   └── globals.css                ← Midnight Railway design system tokens
    │
    ├── components/
    │   ├── layout/
    │   │   ├── Header.tsx             ← IRCTC branding & connection badge
    │   │   └── DualPaneContainer.tsx  ← Responsive desktop 2-col / mobile tab layout
    │   │
    │   ├── chat/
    │   │   ├── ChatTimeline.tsx       ← Message scroll container
    │   │   ├── ChatBubble.tsx         ← Multilingual message bubble
    │   │   └── ChatInputBar.tsx       ← Text box + Send + Mic button
    │   │
    │   ├── telemetry/
    │   │   ├── PipelineStepper.tsx    ← Visual 4-step execution progress bar
    │   │   └── JsonPayloadViewer.tsx  ← Syntax-highlighted live tool call viewer
    │   │
    │   ├── cards/
    │   │   ├── LiveStatusCard.tsx     ← Delay tag, station progress, GPS badge
    │   │   ├── TrainSearchCard.tsx    ← Timetable, duration, class badges
    │   │   ├── PNRStatusCard.tsx      ← RAC/CNF badge, coach/berth indicator
    │   │   ├── PolicyCard.tsx         ← Official IRCTC rule quote with citation
    │   │   └── IRCTCBookingCard.tsx   ← Official pre-filled deep-link button
    │   │
    │   └── voice/
    │       ├── VoiceMicModal.tsx      ← Audio recording modal
    │       └── WaveformVisualizer.tsx ← Live Canvas audio frequency visualizer
    │
    ├── hooks/
    │   ├── useChatStream.ts           ← Consumes FastAPI SSE stream
    │   ├── useVoiceRecorder.ts        ← Audio capture & STT hook
    │   └── useLanguage.ts             ← Manages selected language (7 locales)
    │
    └── lib/
        ├── api.ts                     ← Backend HTTP client
        └── i18n.ts                    ← Multilingual static translations
```

---

## 💻 3. Key Implementation Specifications

### 1. The SSE Streaming Hook (`src/hooks/useChatStream.ts`)

Consumes `POST /api/chat` over Server-Sent Events to animate the pipeline stepper and chat bubbles progressively:

```typescript
import { useState, useCallback } from 'react';

export interface ChatMessage {
  id: string;
  sender: 'user' | 'assistant';
  text: string;
  cardType?: string;
  cardData?: any;
  timestamp: string;
}

export interface PipelineTelemetry {
  step: number;
  status: string;
  message?: string;
  rawOutput?: string;
  parsedTool?: any;
  elapsedMs?: number;
}

export function useChatStream(backendUrl: string) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [telemetry, setTelemetry] = useState<PipelineTelemetry>({ step: 0, status: 'IDLE' });
  const [isStreaming, setIsStreaming] = useState(false);

  const sendMessage = useCallback(async (query: string, language: string, sessionId: string) => {
    const userMsg: ChatMessage = {
      id: Date.now().toString(),
      sender: 'user',
      text: query,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    };
    setMessages(prev => [...prev, userMsg]);
    setIsStreaming(true);
    setTelemetry({ step: 1, status: 'STARTING', message: 'Connecting to backend...' });

    try {
      const response = await fetch(`${backendUrl}/api/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ session_id: sessionId, query, language })
      });

      const reader = response.body?.getReader();
      const decoder = new TextDecoder();

      if (!reader) throw new Error('Response body unreadable');

      let assistantText = '';
      let cardType = undefined;
      let cardData = undefined;

      while (true) {
        const { value, done } = await reader.read();
        if (done) break;

        const chunk = decoder.decode(value);
        const lines = chunk.split('\n');

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            const data = JSON.parse(line.replace('data: ', ''));
            setTelemetry(data);

            if (data.step === 4 && data.status === 'COMPLETED') {
              assistantText = data.text_response;
              cardType = data.card_type;
              cardData = data.card_data;
            }
          }
        }
      }

      const assistantMsg: ChatMessage = {
        id: (Date.now() + 1).toString(),
        sender: 'assistant',
        text: assistantText,
        cardType,
        cardData,
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
      };
      setMessages(prev => [...prev, assistantMsg]);
    } catch (err) {
      console.error('Chat stream error:', err);
    } finally {
      setIsStreaming(false);
    }
  }, [backendUrl]);

  return { messages, telemetry, isStreaming, sendMessage };
}
```

---

### 2. Live Train Running Status Card (`src/components/cards/LiveStatusCard.tsx`)

Renders dynamic GPS running data with delayed status badges and vertical route checkpoints:

```tsx
import React from 'react';

interface LiveStatusCardProps {
  data: {
    train_number: string;
    train_name: string;
    current_station: string;
    next_station: string;
    delay_minutes: number;
    delay: string;
    eta_next_station: string;
    last_updated: string;
  };
}

export const LiveStatusCard: React.FC<LiveStatusCardProps> = ({ data }) => {
  const isDelayed = data.delay_minutes > 5;

  return (
    <div className="bg-slate-900/80 border border-slate-700/60 rounded-xl p-4 shadow-xl backdrop-blur-md mt-3 text-white">
      <div className="flex justify-between items-center border-b border-slate-800 pb-2 mb-3">
        <div>
          <span className="text-xs font-semibold px-2 py-0.5 rounded bg-blue-500/20 text-blue-400 border border-blue-500/30">
            TRAIN #{data.train_number}
          </span>
          <h4 className="text-base font-bold text-slate-100 mt-1">{data.train_name}</h4>
        </div>
        <div className={`text-xs px-2.5 py-1 rounded-full font-bold ${
          isDelayed ? 'bg-amber-500/20 text-amber-400 border border-amber-500/30' : 'bg-emerald-500/20 text-emerald-400 border border-emerald-500/30'
        }`}>
          {isDelayed ? `⚠️ ${data.delay}` : '✓ ON TIME'}
        </div>
      </div>

      <div className="grid grid-cols-2 gap-3 text-sm">
        <div className="bg-slate-800/50 p-2.5 rounded-lg border border-slate-700/40">
          <p className="text-xs text-slate-400 uppercase font-medium">Current Location</p>
          <p className="font-semibold text-sky-400 mt-0.5">{data.current_station}</p>
        </div>
        <div className="bg-slate-800/50 p-2.5 rounded-lg border border-slate-700/40">
          <p className="text-xs text-slate-400 uppercase font-medium">Next Station (ETA)</p>
          <p className="font-semibold text-slate-200 mt-0.5">{data.next_station}</p>
          <p className="text-[10px] text-slate-400">{data.eta_next_station}</p>
        </div>
      </div>

      <div className="mt-3 text-right text-[10px] text-slate-500">
        Live NTES Sync: {data.last_updated}
      </div>
    </div>
  );
};
```

---

## 🎨 4. Design Palette & Design Tokens

- **Canvas Background:** `#0B0F19` with soft radial glow `#1E293B`.
- **Card Surfaces:** `rgba(30, 41, 59, 0.75)` with `backdrop-filter: blur(16px)`.
- **Primary Brand:** `#2563EB` (Railway Blue) & `#38BDF8` (Sky Neon).
- **On Time / Success:** `#10B981` (Emerald).
- **Delay / Warning:** `#F59E0B` (Amber).
- **Typography:** Google Fonts:
  - Inter (Latin)
  - Noto Sans Devanagari (Hindi, Marathi)
  - Noto Sans Bengali (Bengali)
  - Noto Sans Telugu (Telugu)
  - Noto Sans Tamil (Tamil)

---

## 🚀 5. Execution & Deployment Setup

1. **Install Dependencies:**
   ```bash
   cd frontend
   npm install next react react-dom lucide-react next-pwa
   ```
2. **Configure Environment (`frontend/.env.local`):**
   ```env
   NEXT_PUBLIC_BACKEND_URL=http://localhost:8000
   ```
3. **Run Locally:**
   ```bash
   npm run dev
   ```
   Open `http://localhost:3000` in your browser.
4. **Deploy to Vercel (1-Click):**
   - Push code to GitHub.
   - Import `frontend` directory in [vercel.com](https://vercel.com).
   - Set `NEXT_PUBLIC_BACKEND_URL` to your production backend URL (e.g. `https://irctc-query-api.onrender.com`).
   - Click **Deploy** ($0 cost, automated HTTPS).
