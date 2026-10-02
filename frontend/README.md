# 🎨 IRCTC-Query Frontend — Complete Build Guide
## Your Job: Build the Next.js Web Application

> **READ THIS ENTIRE FILE BEFORE WRITING ANY CODE.**
> Everything you need to build is described here. Every page, every component, every API call, every style decision. Build exactly this.

---

## 📌 What You're Building

A **Next.js 14 (App Router)** web application that:
1. Shows a beautiful multilingual chat interface for railway queries
2. Lets users switch between 6 languages (EN, HI, MR, BN, TE, TA)
3. Displays live train search results, status, fare, and availability
4. Shows a mock booking flow (clearly labeled as demo)
5. Has a dark mode toggle
6. Connects to the FastAPI backend at `http://localhost:8000`

---

## 🛠️ Tech Stack

| Tool | Version | Purpose |
|---|---|---|
| Next.js | 14+ (App Router) | Framework |
| React | 18+ | UI library |
| TypeScript | 5+ | Type safety |
| Tailwind CSS | 3.4+ | Styling |
| shadcn/ui | Latest | UI components |
| next-themes | Latest | Dark/light mode |
| next-intl | 3+ | i18n (6 languages) |
| Lucide React | Latest | Icons |
| axios | Latest | HTTP client |
| react-hook-form | Latest | Form management |
| zod | Latest | Schema validation |
| zustand | Latest | State management |
| date-fns | Latest | Date formatting |

---

## 🗂️ Folder Structure

```
frontend/
├── README.md                         ← THIS FILE
├── package.json
├── tsconfig.json
├── next.config.ts
├── tailwind.config.ts
├── .env.local                        ← Backend URL, etc.
│
├── src/
│   ├── app/
│   │   ├── layout.tsx                ← Root layout (theme provider, fonts)
│   │   ├── page.tsx                  ← Home page → redirects to /chat
│   │   ├── globals.css               ← Global styles + Tailwind
│   │   │
│   │   ├── chat/
│   │   │   └── page.tsx              ← Main chat interface
│   │   │
│   │   ├── search/
│   │   │   └── page.tsx              ← Train search results page
│   │   │
│   │   ├── train/
│   │   │   └── [number]/
│   │   │       └── page.tsx          ← Individual train details
│   │   │
│   │   ├── pnr/
│   │   │   └── page.tsx              ← PNR status checker
│   │   │
│   │   └── booking/
│   │       └── page.tsx              ← Mock booking flow
│   │
│   ├── components/
│   │   ├── layout/
│   │   │   ├── Navbar.tsx            ← Top navigation bar
│   │   │   ├── Sidebar.tsx           ← Chat history sidebar
│   │   │   └── Footer.tsx
│   │   │
│   │   ├── chat/
│   │   │   ├── ChatWindow.tsx        ← Main chat display area
│   │   │   ├── ChatMessage.tsx       ← Single message bubble
│   │   │   ├── ChatInput.tsx         ← Message input + send button
│   │   │   ├── LanguageSelector.tsx  ← 6-language dropdown
│   │   │   └── TypingIndicator.tsx   ← Animated typing dots
│   │   │
│   │   ├── trains/
│   │   │   ├── TrainCard.tsx         ← Single train result card
│   │   │   ├── TrainList.tsx         ← List of train cards
│   │   │   ├── TrainStatus.tsx       ← Live status display
│   │   │   ├── SeatAvailability.tsx  ← Class-wise seat display
│   │   │   └── FareDisplay.tsx       ← Fare breakdown
│   │   │
│   │   ├── booking/
│   │   │   ├── BookingForm.tsx       ← Passenger details form
│   │   │   ├── SeatSelector.tsx      ← Seat selection UI
│   │   │   ├── MockPayment.tsx       ← Simulated payment page
│   │   │   └── MockTicket.tsx        ← Generated mock PNR ticket
│   │   │
│   │   └── ui/                       ← shadcn/ui components
│   │       ├── button.tsx
│   │       ├── input.tsx
│   │       ├── card.tsx
│   │       ├── badge.tsx
│   │       ├── dialog.tsx
│   │       └── ...
│   │
│   ├── lib/
│   │   ├── api.ts                    ← All backend API calls
│   │   ├── types.ts                  ← TypeScript types
│   │   └── utils.ts                  ← Helper functions
│   │
│   ├── store/
│   │   ├── chatStore.ts              ← Zustand: chat messages + session
│   │   └── settingsStore.ts          ← Zustand: language, theme
│   │
│   └── i18n/
│       ├── en.json                   ← English UI strings
│       ├── hi.json                   ← Hindi UI strings
│       ├── mr.json                   ← Marathi UI strings
│       ├── bn.json                   ← Bengali UI strings
│       ├── te.json                   ← Telugu UI strings
│       └── ta.json                   ← Tamil UI strings
```

---

## ⚙️ Setup & Installation

```bash
# Create Next.js app
npx create-next-app@latest frontend --typescript --tailwind --eslint --app
cd frontend

# Install all dependencies
npm install \
  @radix-ui/react-dialog @radix-ui/react-dropdown-menu @radix-ui/react-select \
  @radix-ui/react-badge @radix-ui/react-scroll-area @radix-ui/react-tabs \
  class-variance-authority clsx tailwind-merge lucide-react \
  next-themes next-intl \
  axios react-hook-form zod @hookform/resolvers \
  zustand date-fns \
  framer-motion

# Install shadcn/ui
npx shadcn@latest init
# Choose: New York style, slate color, yes to CSS variables

# Add shadcn components
npx shadcn@latest add button card input badge dialog select tabs \
  scroll-area separator avatar tooltip

# Create .env.local
echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > .env.local
echo "NEXT_PUBLIC_APP_NAME=IRCTC-Query" >> .env.local
```

---

## 🔧 Configuration Files

### `next.config.ts`

```typescript
import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  env: {
    NEXT_PUBLIC_API_URL: process.env.NEXT_PUBLIC_API_URL,
  },
};

export default nextConfig;
```

### `.env.local`

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_APP_NAME=IRCTC-Query
```

---

## 📐 TypeScript Types

### `src/lib/types.ts`

```typescript
// ─── Language ──────────────────────────────────────────────
export type Language = "en" | "hi" | "mr" | "bn" | "te" | "ta";

export const LANGUAGE_NAMES: Record<Language, string> = {
  en: "English",
  hi: "हिंदी",
  mr: "मराठी",
  bn: "বাংলা",
  te: "తెలుగు",
  ta: "தமிழ்",
};

// ─── Chat ──────────────────────────────────────────────────
export type MessageRole = "user" | "assistant" | "system";

export interface ChatMessage {
  id: string;
  role: MessageRole;
  content: string;
  timestamp: Date;
  intent?: string;
  toolCalled?: string;
  source?: "slm" | "api" | "rag" | "db" | "mock";
  isMock?: boolean;
  // Structured data if the response has railway results
  trainResults?: Train[];
  liveStatus?: LiveStatus;
  fareResult?: Fare;
  seatResult?: SeatAvailability;
  pnrResult?: PNRStatus;
}

// ─── Train ─────────────────────────────────────────────────
export interface Train {
  trainNumber: string;
  trainName: string;
  sourceCode: string;
  sourceName: string;
  destinationCode: string;
  destinationName: string;
  departureTime: string;
  arrivalTime: string;
  duration: string;
  distanceKm: number;
  availableClasses: string[];
  runningDays: string[];
}

export interface TrainStop {
  stationCode: string;
  stationName: string;
  arrival: string;
  departure: string;
  distanceKm: number;
  stopSequence: number;
}

// ─── Live Status ───────────────────────────────────────────
export interface LiveStatus {
  trainNumber: string;
  trainName: string;
  currentStation: string;
  nextStation: string;
  delayMinutes: number;
  status: "ON_TIME" | "DELAYED" | "CANCELLED" | "ARRIVED";
  expectedArrival?: string;
  lastUpdated: string;
}

// ─── Fare ──────────────────────────────────────────────────
export interface Fare {
  trainNumber: string;
  source: string;
  destination: string;
  travelClass: string;
  baseFare: number;
  totalFare: number;
  quota: string;
  tatkalFare?: number;
}

// ─── Seat Availability ─────────────────────────────────────
export interface SeatAvailability {
  trainNumber: string;
  date: string;
  classes: {
    className: string;
    available: number;
    status: "AVAILABLE" | "RAC" | "WL" | "REGRET";
    waitlistNumber?: number;
  }[];
}

// ─── PNR ───────────────────────────────────────────────────
export interface PNRStatus {
  pnr: string;
  trainNumber: string;
  trainName: string;
  journeyDate: string;
  source: string;
  destination: string;
  bookingStatus: string;
  currentStatus: string;
  coach?: string;
  berth?: string;
  passengers: {
    name: string;
    bookingStatus: string;
    currentStatus: string;
  }[];
}

// ─── Booking (Mock) ────────────────────────────────────────
export interface MockBookingRequest {
  trainNumber: string;
  sourceCode: string;
  destinationCode: string;
  journeyDate: string;
  travelClass: string;
  passengers: {
    name: string;
    age: number;
    gender: "M" | "F" | "Other";
    berthPreference?: string;
  }[];
}

export interface MockBookingResult {
  bookingId: string;
  mockPnr: string;
  trainNumber: string;
  trainName: string;
  status: "CONFIRMED";
  isMock: true;
  passengers: { name: string; berth: string; coach: string }[];
  totalFare: number;
  message: string;  // Always includes "THIS IS A DEMO BOOKING"
}

// ─── API Responses ─────────────────────────────────────────
export interface ChatApiResponse {
  response: string;
  sessionId: string;
  detectedLanguage: Language;
  intent?: string;
  toolCalled?: string;
  source: string;
  isMock: boolean;
}
```

---

## 🌐 API Client

### `src/lib/api.ts`

```typescript
import axios from "axios";
import type { ChatApiResponse, Train, LiveStatus, Fare, SeatAvailability, PNRStatus, MockBookingRequest, MockBookingResult } from "./types";

const api = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000",
  timeout: 30000,
  headers: { "Content-Type": "application/json" },
});

// ─── Chat ──────────────────────────────────────────────────
export async function sendChatMessage(
  message: string,
  sessionId?: string,
  languageHint?: string
): Promise<ChatApiResponse> {
  const { data } = await api.post("/api/chat", {
    message,
    session_id: sessionId,
    language_hint: languageHint,
  });
  return data;
}

// ─── Train Search ──────────────────────────────────────────
export async function searchTrains(
  source: string,
  destination: string,
  date?: string
): Promise<Train[]> {
  const { data } = await api.get("/api/search/trains", {
    params: { source, destination, date },
  });
  return data.data || [];
}

// ─── Live Status ───────────────────────────────────────────
export async function getTrainLiveStatus(trainNumber: string): Promise<LiveStatus> {
  const { data } = await api.get(`/api/train/${trainNumber}/live`);
  return data.data;
}

// ─── Fare ──────────────────────────────────────────────────
export async function getTrainFare(
  trainNumber: string,
  source: string,
  destination: string,
  travelClass: string = "SL",
  quota: string = "GN"
): Promise<Fare> {
  const { data } = await api.get(`/api/train/${trainNumber}/fare`, {
    params: { source, destination, travel_class: travelClass, quota },
  });
  return data.data;
}

// ─── Seat Availability ─────────────────────────────────────
export async function getSeatAvailability(
  trainNumber: string,
  source: string,
  destination: string,
  date: string,
  travelClass: string = "SL"
): Promise<SeatAvailability> {
  const { data } = await api.get(`/api/train/${trainNumber}/seats`, {
    params: { source, destination, date, travel_class: travelClass },
  });
  return data.data;
}

// ─── PNR ───────────────────────────────────────────────────
export async function checkPNRStatus(pnr: string): Promise<PNRStatus> {
  const { data } = await api.get(`/api/pnr/${pnr}`);
  return data.data;
}

// ─── Station Autocomplete ──────────────────────────────────
export async function searchStations(query: string): Promise<{ code: string; name: string }[]> {
  const { data } = await api.get("/api/lookup/stations", { params: { q: query } });
  return data.data || [];
}

// ─── Mock Booking ──────────────────────────────────────────
export async function createMockBooking(booking: MockBookingRequest): Promise<MockBookingResult> {
  const { data } = await api.post("/api/booking", booking);
  return data;
}

// ─── Health ────────────────────────────────────────────────
export async function checkHealth(): Promise<boolean> {
  try {
    await api.get("/api/health");
    return true;
  } catch {
    return false;
  }
}
```

---

## 🏪 State Management

### `src/store/chatStore.ts`

```typescript
import { create } from "zustand";
import { persist } from "zustand/middleware";
import type { ChatMessage, Language } from "@/lib/types";
import { v4 as uuidv4 } from "uuid";

interface ChatStore {
  messages: ChatMessage[];
  sessionId: string | null;
  language: Language;
  isLoading: boolean;
  
  addMessage: (msg: Omit<ChatMessage, "id" | "timestamp">) => void;
  setSessionId: (id: string) => void;
  setLanguage: (lang: Language) => void;
  setLoading: (loading: boolean) => void;
  clearChat: () => void;
}

export const useChatStore = create<ChatStore>()(
  persist(
    (set) => ({
      messages: [],
      sessionId: null,
      language: "en",
      isLoading: false,
      
      addMessage: (msg) =>
        set((state) => ({
          messages: [
            ...state.messages,
            { ...msg, id: uuidv4(), timestamp: new Date() },
          ],
        })),
      
      setSessionId: (id) => set({ sessionId: id }),
      setLanguage: (lang) => set({ language: lang }),
      setLoading: (loading) => set({ isLoading: loading }),
      clearChat: () => set({ messages: [], sessionId: null }),
    }),
    {
      name: "irctc-chat-storage",
      partialize: (state) => ({
        messages: state.messages.slice(-50), // Keep last 50 messages
        sessionId: state.sessionId,
        language: state.language,
      }),
    }
  )
);
```

---

## 📄 Pages

### `src/app/layout.tsx`

```tsx
import type { Metadata } from "next";
import { Inter } from "next/font/google";
import { ThemeProvider } from "@/components/ThemeProvider";
import "./globals.css";

const inter = Inter({ subsets: ["latin"], variable: "--font-inter" });

export const metadata: Metadata = {
  title: "IRCTC-Query — Multilingual Railway AI Assistant",
  description: "Ask railway questions in 6 Indian languages. Find trains, check PNR, live status, fares and more.",
  keywords: "IRCTC, train booking, Indian Railways, PNR status, railway assistant, Hindi, Marathi",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body className={`${inter.variable} font-sans antialiased`}>
        <ThemeProvider attribute="class" defaultTheme="dark" enableSystem>
          {children}
        </ThemeProvider>
      </body>
    </html>
  );
}
```

### `src/app/chat/page.tsx`

```tsx
"use client";
import { useState, useRef, useEffect } from "react";
import { ChatWindow } from "@/components/chat/ChatWindow";
import { ChatInput } from "@/components/chat/ChatInput";
import { LanguageSelector } from "@/components/chat/LanguageSelector";
import { Navbar } from "@/components/layout/Navbar";
import { useChatStore } from "@/store/chatStore";
import { sendChatMessage } from "@/lib/api";
import type { Language } from "@/lib/types";

export default function ChatPage() {
  const { messages, sessionId, language, isLoading, addMessage, setSessionId, setLanguage, setLoading } = useChatStore();
  
  const handleSendMessage = async (text: string) => {
    if (!text.trim() || isLoading) return;
    
    // Add user message immediately
    addMessage({ role: "user", content: text });
    setLoading(true);
    
    try {
      const response = await sendChatMessage(text, sessionId || undefined, language);
      
      // Save session ID from first response
      if (!sessionId) setSessionId(response.sessionId);
      
      // Add assistant response
      addMessage({
        role: "assistant",
        content: response.response,
        intent: response.intent,
        toolCalled: response.toolCalled,
        source: response.source as any,
        isMock: response.isMock,
      });
    } catch (error) {
      addMessage({
        role: "assistant",
        content: "Sorry, I couldn't connect to the server. Please try again.",
      });
    } finally {
      setLoading(false);
    }
  };
  
  return (
    <div className="flex flex-col h-screen bg-background">
      <Navbar />
      
      <div className="flex flex-1 overflow-hidden">
        {/* Language selector sidebar */}
        <aside className="w-64 border-r border-border p-4 hidden md:block">
          <h3 className="text-sm font-semibold text-muted-foreground mb-3">Language / भाषा</h3>
          <LanguageSelector value={language} onChange={setLanguage} />
          
          <div className="mt-6">
            <h3 className="text-sm font-semibold text-muted-foreground mb-2">Quick Queries</h3>
            <div className="space-y-2">
              {[
                "Mumbai to Delhi trains",
                "Check PNR status",
                "Train 12952 live status",
                "Tatkal booking rules",
              ].map((q) => (
                <button
                  key={q}
                  className="w-full text-left text-xs p-2 rounded-md hover:bg-accent transition-colors"
                  onClick={() => handleSendMessage(q)}
                >
                  {q}
                </button>
              ))}
            </div>
          </div>
        </aside>
        
        {/* Main chat area */}
        <main className="flex-1 flex flex-col overflow-hidden">
          <ChatWindow messages={messages} isLoading={isLoading} />
          <ChatInput onSend={handleSendMessage} isLoading={isLoading} language={language} />
        </main>
      </div>
    </div>
  );
}
```

---

## 🧩 Components

### `src/components/chat/ChatMessage.tsx`

```tsx
import { cn } from "@/lib/utils";
import type { ChatMessage as ChatMessageType } from "@/lib/types";
import { Badge } from "@/components/ui/badge";
import { AlertTriangle, Bot, User } from "lucide-react";
import { format } from "date-fns";

interface Props {
  message: ChatMessageType;
}

export function ChatMessage({ message }: Props) {
  const isUser = message.role === "user";
  
  return (
    <div className={cn("flex gap-3 mb-4", isUser ? "flex-row-reverse" : "flex-row")}>
      {/* Avatar */}
      <div className={cn(
        "w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0",
        isUser ? "bg-primary text-primary-foreground" : "bg-orange-500/20 text-orange-400"
      )}>
        {isUser ? <User size={16} /> : <Bot size={16} />}
      </div>
      
      {/* Bubble */}
      <div className={cn("max-w-[75%] space-y-1", isUser ? "items-end" : "items-start")}>
        <div className={cn(
          "rounded-2xl px-4 py-3 text-sm",
          isUser
            ? "bg-primary text-primary-foreground rounded-tr-none"
            : "bg-card border border-border rounded-tl-none"
        )}>
          {message.content}
          
          {/* Mock booking warning */}
          {message.isMock && (
            <div className="mt-2 flex items-center gap-1 text-yellow-500 text-xs">
              <AlertTriangle size={12} />
              <span>This is a simulated demo booking — not a real reservation.</span>
            </div>
          )}
        </div>
        
        {/* Meta: intent, tool, source badges */}
        {!isUser && (message.intent || message.source) && (
          <div className="flex gap-1 flex-wrap">
            {message.intent && (
              <Badge variant="outline" className="text-xs">{message.intent}</Badge>
            )}
            {message.toolCalled && (
              <Badge variant="secondary" className="text-xs">🔧 {message.toolCalled}</Badge>
            )}
            {message.source && message.source !== "slm" && (
              <Badge variant="secondary" className="text-xs capitalize">{message.source}</Badge>
            )}
          </div>
        )}
        
        {/* Timestamp */}
        <p className="text-xs text-muted-foreground px-1">
          {format(new Date(message.timestamp), "HH:mm")}
        </p>
      </div>
    </div>
  );
}
```

### `src/components/chat/ChatInput.tsx`

```tsx
"use client";
import { useState, useRef, KeyboardEvent } from "react";
import { Button } from "@/components/ui/button";
import { Mic, Send, StopCircle } from "lucide-react";
import { cn } from "@/lib/utils";
import type { Language } from "@/lib/types";

const PLACEHOLDERS: Record<Language, string> = {
  en: "Ask me about trains, PNR status, fares...",
  hi: "ट्रेन, PNR स्टेटस, किराए के बारे में पूछें...",
  mr: "ट्रेन, PNR स्टेटस, भाड्याबद्दल विचारा...",
  bn: "ট্রেন, PNR স্ট্যাটাস, ভাড়া সম্পর্কে জিজ্ঞেস করুন...",
  te: "ట్రైన్, PNR స్థితి, చార్జీల గురించి అడగండి...",
  ta: "ரயில், PNR நிலை, கட்டணங்கள் பற்றி கேளுங்கள்...",
};

interface Props {
  onSend: (message: string) => void;
  isLoading: boolean;
  language: Language;
}

export function ChatInput({ onSend, isLoading, language }: Props) {
  const [text, setText] = useState("");
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  
  const handleSend = () => {
    const trimmed = text.trim();
    if (!trimmed || isLoading) return;
    onSend(trimmed);
    setText("");
    if (textareaRef.current) {
      textareaRef.current.style.height = "auto";
    }
  };
  
  const handleKeyDown = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };
  
  const handleChange = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    setText(e.target.value);
    // Auto-resize
    e.target.style.height = "auto";
    e.target.style.height = `${Math.min(e.target.scrollHeight, 120)}px`;
  };
  
  return (
    <div className="border-t border-border p-4">
      <div className="flex gap-2 items-end max-w-4xl mx-auto">
        <div className="flex-1 relative">
          <textarea
            ref={textareaRef}
            value={text}
            onChange={handleChange}
            onKeyDown={handleKeyDown}
            placeholder={PLACEHOLDERS[language]}
            rows={1}
            disabled={isLoading}
            className={cn(
              "w-full resize-none rounded-xl border border-border bg-card",
              "px-4 py-3 pr-12 text-sm",
              "focus:outline-none focus:ring-2 focus:ring-primary",
              "disabled:opacity-50 placeholder:text-muted-foreground",
              "transition-all duration-200"
            )}
            style={{ minHeight: "48px", maxHeight: "120px" }}
          />
        </div>
        
        <Button
          onClick={handleSend}
          disabled={!text.trim() || isLoading}
          size="icon"
          className="h-12 w-12 rounded-xl flex-shrink-0 bg-primary hover:bg-primary/90"
        >
          {isLoading ? (
            <div className="h-4 w-4 animate-spin rounded-full border-2 border-white border-t-transparent" />
          ) : (
            <Send size={18} />
          )}
        </Button>
      </div>
      
      <p className="text-xs text-muted-foreground text-center mt-2">
        Press Enter to send · Shift+Enter for new line
      </p>
    </div>
  );
}
```

### `src/components/chat/LanguageSelector.tsx`

```tsx
"use client";
import type { Language } from "@/lib/types";
import { LANGUAGE_NAMES } from "@/lib/types";
import { cn } from "@/lib/utils";

interface Props {
  value: Language;
  onChange: (lang: Language) => void;
}

const LANGUAGE_FLAGS: Record<Language, string> = {
  en: "🇬🇧",
  hi: "🇮🇳",
  mr: "🇮🇳",
  bn: "🇮🇳",
  te: "🇮🇳",
  ta: "🇮🇳",
};

export function LanguageSelector({ value, onChange }: Props) {
  const languages = Object.entries(LANGUAGE_NAMES) as [Language, string][];
  
  return (
    <div className="grid grid-cols-2 gap-2">
      {languages.map(([lang, name]) => (
        <button
          key={lang}
          onClick={() => onChange(lang)}
          className={cn(
            "flex items-center gap-2 p-2 rounded-lg text-xs font-medium transition-all",
            value === lang
              ? "bg-primary text-primary-foreground"
              : "bg-card hover:bg-accent border border-border"
          )}
        >
          <span>{LANGUAGE_FLAGS[lang]}</span>
          <span>{name}</span>
        </button>
      ))}
    </div>
  );
}
```

### `src/components/trains/TrainCard.tsx`

```tsx
import type { Train } from "@/lib/types";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Clock, MapPin, ArrowRight } from "lucide-react";

interface Props {
  train: Train;
  onSelect?: (train: Train) => void;
}

export function TrainCard({ train, onSelect }: Props) {
  return (
    <Card className="hover:shadow-md transition-shadow cursor-pointer border-border">
      <CardContent className="p-4">
        {/* Header: train name + number */}
        <div className="flex items-center justify-between mb-3">
          <div>
            <h3 className="font-semibold text-sm">{train.trainName}</h3>
            <p className="text-xs text-muted-foreground">#{train.trainNumber}</p>
          </div>
          <div className="flex gap-1">
            {train.availableClasses.map((cls) => (
              <Badge key={cls} variant="outline" className="text-xs">{cls}</Badge>
            ))}
          </div>
        </div>
        
        {/* Route + timing */}
        <div className="flex items-center gap-3">
          <div className="text-center">
            <p className="font-bold text-base">{train.departureTime}</p>
            <p className="text-xs text-muted-foreground">{train.sourceCode}</p>
          </div>
          
          <div className="flex-1 flex flex-col items-center">
            <p className="text-xs text-muted-foreground">{train.duration}</p>
            <div className="flex items-center gap-1 w-full">
              <div className="h-px flex-1 bg-border" />
              <ArrowRight size={12} className="text-muted-foreground" />
              <div className="h-px flex-1 bg-border" />
            </div>
            <p className="text-xs text-muted-foreground">{train.distanceKm} km</p>
          </div>
          
          <div className="text-center">
            <p className="font-bold text-base">{train.arrivalTime}</p>
            <p className="text-xs text-muted-foreground">{train.destinationCode}</p>
          </div>
        </div>
        
        {/* Running days */}
        <div className="mt-3 flex items-center justify-between">
          <div className="flex gap-1">
            {["Su","Mo","Tu","We","Th","Fr","Sa"].map((day, i) => (
              <span key={day} className={`text-xs w-6 h-6 rounded-full flex items-center justify-center
                ${train.runningDays.includes(day)
                  ? "bg-green-500/20 text-green-400"
                  : "text-muted-foreground"}`}>
                {day[0]}
              </span>
            ))}
          </div>
          
          {onSelect && (
            <Button size="sm" variant="outline" onClick={() => onSelect(train)}>
              Check Availability
            </Button>
          )}
        </div>
      </CardContent>
    </Card>
  );
}
```

---

## 🎨 Design System

### Color Palette (Dark Mode)

```css
/* globals.css */
@layer base {
  :root {
    --background: 222.2 84% 4.9%;
    --foreground: 210 40% 98%;
    --card: 222.2 84% 6%;
    --card-foreground: 210 40% 98%;
    --primary: 24 100% 50%;       /* Orange — Indian Railways color */
    --primary-foreground: 0 0% 100%;
    --secondary: 217.2 32.6% 17.5%;
    --muted: 217.2 32.6% 17.5%;
    --muted-foreground: 215 20.2% 65.1%;
    --accent: 217.2 32.6% 17.5%;
    --border: 217.2 32.6% 17.5%;
    --ring: 24 100% 50%;
  }
}
```

### Key Design Rules
1. **Primary accent color = Indian Railways Orange** (`#FF5200`)
2. **Dark mode by default** — like a modern railway app
3. **Card-based train results** — clean, scannable
4. **Chat bubbles** — user right (orange), assistant left (card)
5. **Typing indicator** — 3 animated dots while waiting
6. **Language switch** — instant, no page reload
7. **Mock booking banner** — always bright yellow warning

---

## 🚀 Running Locally

```bash
# Install
npm install

# Development server
npm run dev

# Open browser
open http://localhost:3000
```

---

## 📄 Pages Summary

| Page | Route | What It Shows |
|---|---|---|
| Home | `/` | Redirects to `/chat` |
| Chat | `/chat` | Main multilingual chat interface |
| Search | `/search` | Train search results (from URL params) |
| Train Detail | `/train/[number]` | Full schedule, live status, fare, availability |
| PNR | `/pnr` | PNR status checker form |
| Booking | `/booking` | Mock booking flow (DEMO only) |

---

## ⚠️ Important Rules

1. **NEVER show mock bookings without a clear "DEMO - NOT A REAL BOOKING" warning banner**
2. **ALWAYS show the language the response was detected in**
3. **ALWAYS show a source badge** (Live API / Database / AI / Policy Document)
4. **NEVER show raw JSON to users** — format it as readable text/cards
5. **ALWAYS handle backend offline** — show friendly error message
6. **Backend URL** is always `http://localhost:8000` — set in `.env.local`

---

## 📬 Contact
Send questions to lead (Junaid). Don't guess on mock booking warnings or language detection display.
