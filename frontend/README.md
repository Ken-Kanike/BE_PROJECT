# 🎨 IRCTC-Query Frontend — Complete Build Guide
## Next.js 14 PWA (Installable Mobile Web) + Free Vercel Hosting + Optional Kotlin Android App

> **FOR THE FRONTEND & UI/UX DEVELOPER (Member 3):**
> **Zero Paid Hosting ($0 Cost on Vercel). High-Aesthetic Mobile-First Experience.**
> This guide details how to build the responsive frontend using **Next.js 14 (App Router) + PWA** (installable on Android & iOS as a mobile app) and an optional native **Kotlin Android App** architecture.

---

## 🌟 1. Technology Selection: Next.js PWA + Free Vercel Cloud

| Dimension | Specification | Why It Wins |
|---|---|---|
| **Framework** | **Next.js 14 (App Router)** | Fast SSR/SSG, optimized font loading, and server actions |
| **Mobile App (PWA)** | **next-pwa** (Progressive Web App) | Can be installed directly onto Android & iOS smartphones with home-screen icon |
| **Styling** | **Vanilla CSS & CSS Modules** | Ultra-clean glassmorphic UI, custom gradients, micro-animations, no bloat |
| **Voice Input** | **Web Audio API / MediaRecorder** | Native microphone access in mobile & desktop browsers |
| **Cloud Hosting** | **Vercel (Free Tier)** | **$0/month forever**, zero-config deployment, permanent HTTPS URL |

---

## 📱 2. Two Options for Mobile Presentation

### Option A: Next.js PWA (Recommended — 1 Codebase for Web & Phone)
* Works on laptops, tablets, and smartphones.
* Users visiting the website see an **"Install App"** prompt on Chrome/Safari.
* Once installed, it runs in full-screen standalone mode **exactly like an Android APK**, complete with an app icon and splash screen.

### Option B: Native Kotlin Android App (Optional for Final Review)
If your college professors specifically mandate a `.apk` file for Android, Section 6 provides the complete **Jetpack Compose + Retrofit2** architecture ready to compile in Android Studio.

---

## 🗂️ 3. Next.js PWA Project Structure

```
frontend/
├── README.md                          ← THIS FILE
├── package.json
├── next.config.js                     ← PWA service worker configuration
├── public/
│   ├── manifest.json                  ← PWA manifest (app name, icons, splash)
│   ├── icons/                         ← 192x192 & 512x512 app icons
│   └── favicon.ico
│
└── src/
    ├── app/
    │   ├── layout.tsx                 ← Root layout with fonts & language context
    │   ├── page.tsx                   ← Main Assistant Dashboard
    │   ├── live-track/page.tsx        ← Dedicated live train map tracker
    │   └── pnr/page.tsx               ← Dedicated PNR lookup view
    │
    ├── components/
    │   ├── ChatContainer.tsx          ← Multi-turn chat message timeline
    │   ├── ChatInput.tsx              ← Text box + Voice Mic button + Send
    │   ├── LanguageSwitcher.tsx       ← 6-Language selector (EN, HI, MR, BN, TE, TA)
    │   ├── VoiceMicModal.tsx          ← Audio recording wave visualizer
    │   ├── cards/
    │   │   ├── LiveStatusCard.tsx     ← Real-time delay tag, current stop, speed
    │   │   ├── TrainSearchResult.tsx  ← Schedule, class availability, fare
    │   │   ├── PNRStatusCard.tsx      ← RAC/CNF status, coach & berth badge
    │   │   └── IRCTCBookingCard.tsx   ← Official pre-filled IRCTC checkout button
    │   └── common/
    │       ├── Header.tsx             ← IRCTC branding & connection badge
    │       └── RouteTimeline.tsx      ← Vertical station progress indicator
    │
    ├── hooks/
    │   ├── useChat.ts                 ← Handles streaming API responses & state
    │   ├── useVoiceRecorder.ts        ← Records microphone audio chunks
    │   └── useLanguage.ts             ← Manages active language state
    │
    └── styles/
        ├── globals.css                ← Glassmorphism tokens, dark theme palette
        └── components.module.css      ← Scoped micro-animations & layout
```

---

## 🎨 4. Key UI Components & Design System

### 1. Curated Color Palette & Glassmorphic Aesthetics
* **Theme:** Deep Railway Midnight Dark Mode
* **Background:** `#0B0F19` with subtle radial gradient glow `#1E293B`
* **Brand Primary:** `#2563EB` (Railway Blue) with glowing neon highlight `#38BDF8`
* **Success / Confirmed:** `#10B981` (Bright Emerald Green)
* **Delay / Waiting / RAC:** `#F59E0B` (Amber Orange)
* **Surfaces:** `rgba(30, 41, 59, 0.7)` with `backdrop-filter: blur(16px)`

---

### 2. Multi-Turn Interactive Chat (`ChatContainer.tsx`)
* User message bubbles aligned right with subtle gradient.
* AI response bubbles aligned left featuring:
  * Multilingual text rendered in native Indic fonts (Noto Sans Devanagari, Bengali, Telugu, Tamil).
  * **Embedded Action Cards:** Instead of plain text, live data renders as rich visual widgets!

---

### 3. Real-Time Live Running Status Card (`LiveStatusCard.tsx`)
```
┌─────────────────────────────────────────────────────────────┐
│ 🚂 12951 • Tejas Rajdhani Express     [🟢 ON TIME]         │
│ Mumbai Central (MMCT) ➔ New Delhi (NDLS)                    │
├─────────────────────────────────────────────────────────────┤
│ 📍 Current Location: Surat (ST) - Platform 1                │
│ ⏱️ Departed: 19:35 (Scheduled 19:35) • Delay: 0 mins         │
│ ⏩ Next Station: Vadodara Junction (BRC) in 1h 42m          │
├─────────────────────────────────────────────────────────────┤
│ [●──MMCT]═════[●──ST (Now)]═══════════════[○──BRC]════[○──NDLS] │
└─────────────────────────────────────────────────────────────┘
```

---

### 4. Official IRCTC Deep-Link Booking Button (`IRCTCBookingCard.tsx`)
* Displays ticket journey summary (Train 12951, 3A, 2 Passengers, Date: 15 Oct).
* Features prominent, secure action button:
  ```html
  <a href={official_booking_url} target="_blank" class="irctc-checkout-btn">
    🎟️ Complete Booking on Official IRCTC ➔
  </a>
  ```
* On mobile devices, clicking this button automatically launches the **IRCTC Rail Connect mobile app** or opens `irctc.co.in` with pre-filled parameters.

---

### 5. Multilingual Voice Microphone (`VoiceMicModal.tsx`)
* Floating microphone button on the input bar.
* User taps once → browser asks for audio permission → records voice query.
* Displays live pulsating soundwave animation.
* On stop, sends audio blob to backend `/api/speech/transcribe` or uses the browser's native `webkitSpeechRecognition` for instant, zero-latency transcription!

---

## ⚡ 5. Step-by-Step Free Cloud Deployment (Vercel)

Deploy your frontend to a permanent live URL at $0 cost in **under 60 seconds**:

1. **Push your code to GitHub:**
   ```bash
   git add .
   git commit -m "Deploy Next.js Frontend"
   git push origin main
   ```
2. **Go to [vercel.com](https://vercel.com) (Free Tier):**
   * Sign in with GitHub.
   * Click **Add New → Project**.
   * Select your `BE_PROJECT` repository.
   * Root Directory: Click `Edit` and select **`frontend`**.
   * Framework Preset: **Next.js** (auto-detected).
3. **Add Environment Variable:**
   * `NEXT_PUBLIC_BACKEND_API_URL` = `https://your-backend.onrender.com` (Your live FastAPI URL).
4. **Click "Deploy":**
   * Vercel builds and deploys your site to an official HTTPS domain (e.g. `https://irctc-query.vercel.app`).
   * Share this link with your professors — they can open it on their phones and install the PWA instantly!

---

## 📱 6. Optional: Native Kotlin Android App (Jetpack Compose)

If your examiners specifically request an Android Studio `.apk` project:

### Architecture
* **Language:** Kotlin 1.9+
* **UI Toolkit:** Jetpack Compose (Declarative UI)
* **Networking:** Retrofit 2 + OkHttp 4 (calling your live FastAPI backend)
* **Speech Input:** Android `android.speech.SpeechRecognizer` (supports offline Hindi, Marathi, Bengali, Telugu, Tamil, and English language packs).

### Kotlin API Service Interface
```kotlin
package com.irctc.query.network

import retrofit2.Response
import retrofit2.http.Body
import retrofit2.http.POST

data class ChatRequest(
    val session_id: String,
    val query: String,
    val language: String
)

data class ChatResponse(
    val success: Boolean,
    val intent: String,
    val card_type: String,
    val text_response: String,
    val official_booking_url: String?
)

interface IrctcApiService {
    @POST("api/chat")
    suspend fun sendChat(@Body request: ChatRequest): Response<ChatResponse>
}
```

### Kotlin Jetpack Compose Voice Screen
```kotlin
@Composable
fun VoiceChatScreen(viewModel: ChatViewModel = viewModel()) {
    val messages by viewModel.messages.collectAsState()
    
    Scaffold(
        topBar = { TopAppBar(title = { Text("IRCTC-Query Multilingual") }) },
        bottomBar = {
            VoiceInputBar(onSendMessage = { query, lang -> 
                viewModel.sendQuery(query, lang) 
            })
        }
    ) { padding ->
        LazyColumn(modifier = Modifier.padding(padding)) {
            items(messages) { msg ->
                ChatBubble(message = msg)
            }
        }
    }
}
```
*Note: Both the Next.js PWA and Kotlin Android App connect to the exact same live FastAPI cloud backend!*

---

## 📖 7. Implementation Blueprint & Build Guide

For the exact Next.js 14 component breakdown, SSE streaming consumer hooks, rich interactive train cards, voice recorder implementation, and step-by-step setup:

👉 **See the complete [`frontend/BUILD_PLAN.md`](file:///c:/Users/junai/Desktop/BE_PROJECT/frontend/BUILD_PLAN.md)**

