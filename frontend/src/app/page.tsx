'use client';

import React, { useState, useRef, useEffect } from 'react';
import { useChatStream } from '../hooks/useChatStream';
import { LiveStatusCard } from '../components/cards/LiveStatusCard';
import { TrainSearchCard } from '../components/cards/TrainSearchCard';
import { PNRStatusCard } from '../components/cards/PNRStatusCard';
import { PolicyCard } from '../components/cards/PolicyCard';
import { IRCTCBookingCard } from '../components/cards/IRCTCBookingCard';
import { TelemetryInspector } from '../components/telemetry/TelemetryInspector';

const LANGUAGES = [
  { code: 'hi', label: 'हिन्दी (Hindi)' },
  { code: 'hinglish', label: 'Hinglish' },
  { code: 'en', label: 'English' },
  { code: 'mr', label: 'मराठी (Marathi)' },
  { code: 'bn', label: 'বাংলা (Bengali)' },
  { code: 'ta', label: 'தமிழ் (Tamil)' },
  { code: 'te', label: 'తెలుగు (Telugu)' },
];

const SUGGESTIONS = [
  { text: 'Train 12951 abhi kahan pahunchi hai?', label: '📍 12951 Status' },
  { text: 'मुंबई से नई दिल्ली की ट्रेन बताओ कल', label: '🚆 Mumbai ➔ Delhi' },
  { text: 'PNR 4521896325 ka status batao', label: '🎫 PNR 4521896325' },
  { text: 'Tatkal ticket cancel karne par kitna refund milta hai?', label: '📜 Tatkal Policy' },
  { text: 'Book 3A ticket for 12951 tomorrow', label: '🛒 Book 12951' },
];

export default function Home() {
  const [selectedLang, setSelectedLang] = useState('hi');
  const [inputQuery, setInputQuery] = useState('');
  const [isRecording, setIsRecording] = useState(false);
  const [mobileTab, setMobileTab] = useState<'chat' | 'telemetry'>('chat');

  const { messages, telemetry, isStreaming, sendMessage } = useChatStream();
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Auto-scroll to bottom of messages
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isStreaming]);

  // Voice recording integration (Web Speech API)
  const handleVoiceInput = () => {
    if (!('webkitSpeechRecognition' in window || 'SpeechRecognition' in window)) {
      alert('Speech recognition is not supported in this browser. Please use Chrome or Edge.');
      return;
    }

    const SpeechRecognition = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
    const recognition = new SpeechRecognition();

    const langLocaleMap: Record<string, string> = {
      hi: 'hi-IN',
      hinglish: 'hi-IN',
      en: 'en-IN',
      mr: 'mr-IN',
      bn: 'bn-IN',
      ta: 'ta-IN',
      te: 'te-IN',
    };

    recognition.lang = langLocaleMap[selectedLang] || 'en-IN';
    recognition.interimResults = false;
    recognition.maxAlternatives = 1;

    recognition.onstart = () => {
      setIsRecording(true);
    };

    recognition.onresult = (event: any) => {
      const speechResult = event.results[0][0].transcript;
      setInputQuery(speechResult);
      sendMessage(speechResult, selectedLang);
      setIsRecording(false);
    };

    recognition.onerror = (event: any) => {
      console.warn('Speech recognition error:', event.error);
      setIsRecording(false);
    };

    recognition.onend = () => {
      setIsRecording(false);
    };

    recognition.start();
  };

  const handleFormSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!inputQuery.trim()) return;
    sendMessage(inputQuery, selectedLang);
    setInputQuery('');
  };

  return (
    <div className="flex flex-col h-screen max-h-screen bg-[#070B14] text-slate-100">
      {/* ============================================================== */}
      {/* 1. TOP NAVBAR / APP HEADER                                     */}
      {/* ============================================================== */}
      <header className="h-16 px-4 md:px-6 flex items-center justify-between border-b border-slate-800/80 bg-[#0A0F1D]/80 backdrop-blur-md z-20 shrink-0">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-blue-600 to-sky-400 flex items-center justify-center text-xl shadow-lg shadow-blue-500/20">
            🚆
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h1 className="font-extrabold text-base md:text-lg tracking-tight bg-gradient-to-r from-white via-slate-100 to-sky-300 bg-clip-text text-transparent">
                IRCTC-Query
              </h1>
              <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-blue-500/20 text-sky-400 border border-blue-500/30">
                Multi-Agent Swarm
              </span>
            </div>
            <p className="text-[11px] text-slate-400 hidden sm:block">
              Multilingual Indian Railways AI • 7 Indic Languages • Live NTES/RailRadar
            </p>
          </div>
        </div>

        {/* Right Tools: Language Selector + Status */}
        <div className="flex items-center gap-2.5">
          {/* Language Selector */}
          <select
            value={selectedLang}
            onChange={(e) => setSelectedLang(e.target.value)}
            className="bg-slate-900 border border-slate-700/80 text-xs font-semibold text-slate-200 rounded-xl px-2.5 py-1.5 focus:outline-none focus:border-sky-500 transition-colors"
          >
            {LANGUAGES.map((l) => (
              <option key={l.code} value={l.code}>
                {l.label}
              </option>
            ))}
          </select>

          {/* Cloud Badge */}
          <div className="hidden lg:flex items-center gap-1.5 px-2.5 py-1 rounded-xl bg-emerald-500/10 text-emerald-400 border border-emerald-500/30 text-[11px] font-semibold">
            <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
            <span>Live APIs Active</span>
          </div>

          {/* Mobile Tab Toggle */}
          <div className="flex md:hidden bg-slate-900 p-0.5 rounded-xl border border-slate-800 text-xs font-bold">
            <button
              onClick={() => setMobileTab('chat')}
              className={`px-2.5 py-1 rounded-lg transition-all ${mobileTab === 'chat' ? 'bg-blue-600 text-white' : 'text-slate-400'}`}
            >
              💬 Chat
            </button>
            <button
              onClick={() => setMobileTab('telemetry')}
              className={`px-2.5 py-1 rounded-lg transition-all ${mobileTab === 'telemetry' ? 'bg-blue-600 text-white' : 'text-slate-400'}`}
            >
              ⚡ Swarm
            </button>
          </div>
        </div>
      </header>

      {/* ============================================================== */}
      {/* 2. MAIN DUAL-PANE BODY                                         */}
      {/* ============================================================== */}
      <main className="flex-1 flex overflow-hidden">
        {/* LEFT PANE: Chat Timeline Canvas */}
        <section
          className={`flex-1 flex flex-col h-full border-r border-slate-800/80 bg-[#070B14] relative ${
            mobileTab === 'chat' ? 'flex' : 'hidden md:flex'
          }`}
        >
          {/* Scrollable Chat Area */}
          <div className="flex-1 overflow-y-auto p-4 md:p-6 space-y-4">
            {messages.map((msg) => (
              <div
                key={msg.id}
                className={`flex gap-3 max-w-3xl ${msg.sender === 'user' ? 'ml-auto justify-end' : 'mr-auto justify-start'}`}
              >
                {msg.sender === 'assistant' && (
                  <div className="w-8 h-8 rounded-xl bg-gradient-to-tr from-sky-600 to-blue-500 flex items-center justify-center text-sm shadow-md shrink-0 mt-0.5">
                    🤖
                  </div>
                )}

                <div
                  className={`p-4 rounded-2xl max-w-[90%] sm:max-w-[85%] text-sm leading-relaxed shadow-lg ${
                    msg.sender === 'user'
                      ? 'bg-blue-600 text-white rounded-br-none'
                      : 'bg-[#101A2C] border border-slate-800/80 text-slate-100 rounded-bl-none'
                  }`}
                >
                  <p className="whitespace-pre-wrap">{msg.text}</p>

                  {/* Render Structured Embedded Railway Cards */}
                  {msg.cardType === 'LIVE_TRAIN_STATUS' && msg.cardData && (
                    <LiveStatusCard data={msg.cardData} />
                  )}
                  {msg.cardType === 'TRAIN_SEARCH_RESULTS' && msg.cardData && (
                    <TrainSearchCard data={msg.cardData} />
                  )}
                  {msg.cardType === 'PNR_STATUS' && msg.cardData && (
                    <PNRStatusCard data={msg.cardData} />
                  )}
                  {msg.cardType === 'POLICY_ANSWER' && msg.cardData && (
                    <PolicyCard data={msg.cardData} />
                  )}
                  {msg.cardType === 'IRCTC_BOOKING' && msg.cardData && (
                    <IRCTCBookingCard data={msg.cardData} />
                  )}

                  <div className="text-[10px] text-right mt-1.5 opacity-60">
                    {msg.timestamp}
                  </div>
                </div>

                {msg.sender === 'user' && (
                  <div className="w-8 h-8 rounded-xl bg-slate-800 border border-slate-700 flex items-center justify-center text-sm shadow-md shrink-0 mt-0.5">
                    👤
                  </div>
                )}
              </div>
            ))}

            {isStreaming && (
              <div className="flex gap-3 mr-auto max-w-xl">
                <div className="w-8 h-8 rounded-xl bg-sky-600 flex items-center justify-center text-sm animate-pulse shrink-0">
                  ⚡
                </div>
                <div className="p-3.5 rounded-2xl bg-[#101A2C] border border-sky-500/30 text-xs text-sky-300 flex items-center gap-2 shadow-lg">
                  <span className="w-2 h-2 rounded-full bg-sky-400 animate-ping" />
                  <span>
                    {telemetry.message || 'Multi-Agent Swarm Reasoning in progress...'}
                  </span>
                </div>
              </div>
            )}

            <div ref={messagesEndRef} />
          </div>

          {/* Quick Suggestion Chips */}
          <div className="px-4 py-2 border-t border-slate-800/40 flex items-center gap-2 overflow-x-auto shrink-0 no-scrollbar">
            <span className="text-[11px] font-bold text-slate-400 shrink-0">Try:</span>
            {SUGGESTIONS.map((s, idx) => (
              <button
                key={idx}
                onClick={() => {
                  setInputQuery(s.text);
                  sendMessage(s.text, selectedLang);
                }}
                disabled={isStreaming}
                className="px-3 py-1 rounded-full text-xs font-medium bg-slate-900 hover:bg-slate-800 text-slate-300 border border-slate-800 hover:border-slate-700 whitespace-nowrap transition-all disabled:opacity-50"
              >
                {s.label}
              </button>
            ))}
          </div>

          {/* Bottom Chat Input Bar */}
          <div className="p-3 md:p-4 bg-[#0A0F1D] border-t border-slate-800/80 shrink-0">
            <form onSubmit={handleFormSubmit} className="flex items-center gap-2">
              {/* Mic Button */}
              <button
                type="button"
                onClick={handleVoiceInput}
                className={`w-11 h-11 rounded-xl flex items-center justify-center transition-all ${
                  isRecording
                    ? 'bg-rose-600 text-white animate-pulse shadow-lg shadow-rose-600/50'
                    : 'bg-slate-800/80 hover:bg-slate-700 text-slate-300 border border-slate-700'
                }`}
                title="Voice input in your selected language"
              >
                {isRecording ? '🔴' : '🎙️'}
              </button>

              {/* Text Input */}
              <input
                type="text"
                value={inputQuery}
                onChange={(e) => setInputQuery(e.target.value)}
                placeholder={
                  selectedLang === 'hi'
                    ? 'ट्रेन नंबर, PNR या यात्रा का प्रश्न पूछें...'
                    : selectedLang === 'mr'
                    ? 'गाडी क्रमांक, PNR किंवा प्रश्न विचारा...'
                    : 'Ask train status, PNR, schedule, or rules...'
                }
                disabled={isStreaming}
                className="flex-1 bg-slate-900 border border-slate-700/80 rounded-xl px-4 py-2.5 text-sm text-slate-100 placeholder-slate-500 focus:outline-none focus:border-sky-500 transition-colors disabled:opacity-60"
              />

              {/* Send Button */}
              <button
                type="submit"
                disabled={!inputQuery.trim() || isStreaming}
                className="h-11 px-5 rounded-xl font-bold text-sm bg-gradient-to-r from-blue-600 to-sky-500 hover:from-blue-500 hover:to-sky-400 text-white flex items-center gap-1.5 shadow-lg shadow-blue-500/20 disabled:opacity-50 disabled:cursor-not-allowed transition-all"
              >
                <span>Send</span>
                <span>➔</span>
              </button>
            </form>
          </div>
        </section>

        {/* RIGHT PANE: Multi-Agent Swarm Telemetry Inspector */}
        <section
          className={`w-full md:w-[420px] lg:w-[460px] h-full bg-[#0A0F1D] shrink-0 border-l border-slate-800/80 ${
            mobileTab === 'telemetry' ? 'flex' : 'hidden md:flex'
          }`}
        >
          <TelemetryInspector telemetry={telemetry} isStreaming={isStreaming} />
        </section>
      </main>
    </div>
  );
}
