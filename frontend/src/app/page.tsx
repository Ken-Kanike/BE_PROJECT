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
  { text: 'Train 12951 abhi kahan pahunchi hai?', label: '📍 12951 Live Status' },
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

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isStreaming]);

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

    recognition.onerror = () => {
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
    <div className="app-shell">
      {/* 1. TOP NAVBAR */}
      <header className="top-navbar">
        <div className="brand-wrapper">
          <div className="brand-icon">🚆</div>
          <div className="brand-title-group">
            <h1>
              <span>IRCTC-Query</span>
              <span className="badge-swarm">8-Agent Swarm</span>
            </h1>
            <p className="brand-subtitle">
              Multilingual Indian Railways AI • Indic Voice & Text • RailRadar 2026 Live
            </p>
          </div>
        </div>

        <div className="nav-actions">
          {/* Language Selector */}
          <select
            value={selectedLang}
            onChange={(e) => setSelectedLang(e.target.value)}
            className="language-selector"
          >
            {LANGUAGES.map((l) => (
              <option key={l.code} value={l.code}>
                {l.label}
              </option>
            ))}
          </select>

          {/* Status Indicator */}
          <div className="status-indicator-pill">
            <span className="pulse-dot" />
            <span>Live APIs Active</span>
          </div>

          {/* Mobile Tab Switcher */}
          <div className="mobile-tab-switch">
            <button
              onClick={() => setMobileTab('chat')}
              className={`mobile-tab-btn ${mobileTab === 'chat' ? 'active' : ''}`}
            >
              💬 Chat
            </button>
            <button
              onClick={() => setMobileTab('telemetry')}
              className={`mobile-tab-btn ${mobileTab === 'telemetry' ? 'active' : ''}`}
            >
              ⚡ Swarm
            </button>
          </div>
        </div>
      </header>

      {/* 2. DUAL-PANE BODY */}
      <main className="dual-pane-body">
        {/* LEFT PANE: Chat Canvas */}
        <section
          className="chat-canvas-pane"
          style={{ display: mobileTab === 'chat' ? 'flex' : undefined }}
        >
          {/* Scrollable Messages Area */}
          <div className="chat-messages-container">
            {messages.map((msg) => (
              <div
                key={msg.id}
                className={`message-row ${msg.sender === 'user' ? 'user' : 'assistant'}`}
              >
                {msg.sender === 'assistant' && (
                  <div className="avatar bot">🤖</div>
                )}

                <div className={`message-bubble ${msg.sender === 'user' ? 'user' : 'assistant'}`}>
                  <p className="message-text">{msg.text}</p>

                  {/* Render Structured Railway Cards */}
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

                  <div className="message-time">{msg.timestamp}</div>
                </div>

                {msg.sender === 'user' && (
                  <div className="avatar user">👤</div>
                )}
              </div>
            ))}

            {isStreaming && (
              <div className="message-row assistant">
                <div className="avatar bot">🤖</div>
                <div className="streaming-active-pill">
                  <div className="radar-spinner" />
                  <span>
                    {telemetry.message || 'Multi-Agent Swarm Reasoning in progress...'}
                  </span>
                </div>
              </div>
            )}

            <div ref={messagesEndRef} />
          </div>

          {/* Quick Suggestions Chips */}
          <div className="suggestion-bar">
            <span className="suggestion-label">Quick:</span>
            {SUGGESTIONS.map((s, idx) => (
              <button
                key={idx}
                onClick={() => {
                  setInputQuery(s.text);
                  sendMessage(s.text, selectedLang);
                }}
                disabled={isStreaming}
                className="chip-btn"
              >
                {s.label}
              </button>
            ))}
          </div>

          {/* Bottom Chat Input Dock */}
          <div className="input-dock">
            <form onSubmit={handleFormSubmit} className="input-form">
              <button
                type="button"
                onClick={handleVoiceInput}
                className={`mic-btn ${isRecording ? 'recording' : ''}`}
                title="Voice input in selected regional language"
              >
                {isRecording ? '🔴' : '🎙️'}
              </button>

              <input
                type="text"
                value={inputQuery}
                onChange={(e) => setInputQuery(e.target.value)}
                placeholder={
                  selectedLang === 'hi'
                    ? 'ट्रेन नंबर, PNR या यात्रा संबंधी प्रश्न पूछें...'
                    : selectedLang === 'mr'
                    ? 'गाडी क्रमांक, PNR किंवा प्रश्न विचारा...'
                    : 'Ask train live status, PNR, search, or IRCTC rules...'
                }
                disabled={isStreaming}
                className="chat-input"
              />

              <button
                type="submit"
                disabled={!inputQuery.trim() || isStreaming}
                className="send-btn"
              >
                <span>Send</span>
                <span>➔</span>
              </button>
            </form>
          </div>
        </section>

        {/* RIGHT PANE: Multi-Agent Swarm Telemetry */}
        <section
          style={{ display: mobileTab === 'telemetry' ? 'flex' : undefined }}
          className="telemetry-pane-container"
        >
          <TelemetryInspector telemetry={telemetry} isStreaming={isStreaming} />
        </section>
      </main>
    </div>
  );
}
