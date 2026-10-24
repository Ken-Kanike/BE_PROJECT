'use client';

import React, { useState, useEffect, useRef } from 'react';

interface CopilotDrawerProps {
  isOpen: boolean;
  onClose: () => void;
  language: string;
  onLanguageChange: (lang: string) => void;
  onOpenDocumentDrop: (docType?: string) => void;
  onOpenCheckout: (trainNo?: string) => void;
}

interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: string;
  cardType?: string;
  cardData?: any;
}

export const MasterCopilotDrawer: React.FC<CopilotDrawerProps> = ({
  isOpen,
  onClose,
  language,
  onLanguageChange,
  onOpenDocumentDrop,
  onOpenCheckout
}) => {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: 'welcome',
      role: 'assistant',
      content: language === 'ta'
        ? 'வணக்கம்! நான் உங்கள் IRCTC ரயில்வே உதவியாளர். ரயில் இயங்கும் நிலை, PNR நிலை, அல்லது டிக்கெட் பதிவு பற்றி என்னிடம் கேட்கலாம்.'
        : 'नमस्ते! मैं आपका IRCTC सारथी AI सहायक हूँ। आप बोलकर या लिखकर ट्रेन की स्थिति, PNR पूछताछ, या टिकट बुकिंग में सहायता ले सकते हैं।',
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    }
  ]);
  const [inputQuery, setInputQuery] = useState('');
  const [isStreaming, setIsStreaming] = useState(false);
  const [isListening, setIsListening] = useState(false);
  const [currentStepMsg, setCurrentStepMsg] = useState('');
  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, currentStepMsg]);

  // Voice Recognition via Web Speech API
  const handleVoiceToggle = () => {
    if (!('webkitSpeechRecognition' in window || 'SpeechRecognition' in window)) {
      alert('Speech recognition is not supported in this browser. Please type your query.');
      return;
    }

    if (isListening) {
      setIsListening(false);
      return;
    }

    const SpeechRecognition = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
    const recognition = new SpeechRecognition();
    recognition.continuous = false;
    recognition.interimResults = false;

    const langCodes: Record<string, string> = {
      hi: 'hi-IN',
      en: 'en-IN',
      ta: 'ta-IN',
      te: 'te-IN',
      gu: 'gu-IN',
      mr: 'mr-IN',
      bn: 'bn-IN'
    };
    recognition.lang = langCodes[language] || 'hi-IN';

    recognition.onstart = () => setIsListening(true);
    recognition.onend = () => setIsListening(false);
    recognition.onerror = () => setIsListening(false);

    recognition.onresult = (event: any) => {
      const transcript = event.results[0][0].transcript;
      setInputQuery(transcript);
      handleSendMessage(transcript);
    };

    recognition.start();
  };

  const handleSendMessage = async (queryText?: string) => {
    const textToSend = (queryText || inputQuery).trim();
    if (!textToSend || isStreaming) return;

    setInputQuery('');
    const userMsg: Message = {
      id: Date.now().toString(),
      role: 'user',
      content: textToSend,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    };
    setMessages((prev) => [...prev, userMsg]);
    setIsStreaming(true);
    setCurrentStepMsg('AI Agent reasoning...');

    try {
      const response = await fetch('http://127.0.0.1:8000/api/chat?stream=false', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          session_id: 'copilot_session_live',
          query: textToSend,
          language: language
        })
      });

      if (!response.ok) {
        throw new Error('Backend failed to respond.');
      }

      const resData = await response.json();
      setIsStreaming(false);
      setCurrentStepMsg('');

      const assistantMsg: Message = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: resData.text_response || 'सहायता उपलब्ध है।',
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
        cardType: resData.card_type,
        cardData: resData.card_data
      };
      setMessages((prev) => [...prev, assistantMsg]);

      // Broadcast UI Actions to the entire application
      if (resData.ui_actions && Array.isArray(resData.ui_actions)) {
        window.dispatchEvent(new CustomEvent('COPILOT_UI_ACTIONS', { detail: resData.ui_actions }));
      }

      // Check if Document Drop popup requested
      if (resData.card_type === 'DOCUMENT_DROP_REQUEST') {
        onOpenDocumentDrop('CONCESSION_PROOF');
      }
    } catch (err: any) {
      setIsStreaming(false);
      setCurrentStepMsg('');
      setMessages((prev) => [
        ...prev,
        {
          id: (Date.now() + 1).toString(),
          role: 'assistant',
          content: '⚠️ क्षमा करें, सेवा अभी उपलब्ध नहीं है। कृपया पुनः प्रयास करें।',
          timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
        }
      ]);
    }
  };

  return (
    <aside className={`copilot-drawer ${isOpen ? '' : 'closed'}`}>
      {/* Header */}
      <div className="copilot-header">
        <div className="copilot-title">
          <span>🤖</span>
          <div>
            <div>IRCTC सारथी (Saarthi)</div>
            <div style={{ fontSize: '11px', color: '#93c5fd', fontWeight: 600 }}>8-Agent Multilingual Swarm</div>
          </div>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <select
            value={language}
            onChange={(e) => onLanguageChange(e.target.value)}
            style={{ fontSize: '11px', padding: '3px 6px', borderRadius: '4px', background: '#082b5e', color: '#fff', border: '1px solid #93c5fd' }}
          >
            <option value="hi">हिन्दी</option>
            <option value="en">English</option>
            <option value="ta">தமிழ்</option>
            <option value="mr">मराठी</option>
            <option value="gu">ગુજરાતી</option>
            <option value="bn">বাংলা</option>
            <option value="te">తెలుగు</option>
          </select>
          <button onClick={onClose} style={{ background: 'transparent', border: 'none', color: '#ffffff', fontSize: '20px', cursor: 'pointer' }}>
            ✕
          </button>
        </div>
      </div>

      {/* Quick Prompt Chips */}
      <div style={{ padding: '8px 12px', background: '#e2e8f0', display: 'flex', gap: '6px', overflowX: 'auto', fontSize: '11px', whiteSpace: 'nowrap' }}>
        <button
          onClick={() => handleSendMessage(language === 'ta' ? 'மும்பை முதல் சென்னை ரயில்கள்' : 'मुंबई से दिल्ली की ट्रेनें')}
          style={{ background: '#fff', border: '1px solid #cbd5e1', padding: '4px 8px', borderRadius: '12px', cursor: 'pointer', fontWeight: 600 }}
        >
          🚆 {language === 'ta' ? 'மும்பை ➔ சென்னை' : 'मुंबई ➔ दिल्ली'}
        </button>
        <button
          onClick={() => handleSendMessage('12951 status')}
          style={{ background: '#fff', border: '1px solid #cbd5e1', padding: '4px 8px', borderRadius: '12px', cursor: 'pointer', fontWeight: 600 }}
        >
          📍 #12951 Live GPS
        </button>
        <button
          onClick={() => handleSendMessage('PNR 4521896325')}
          style={{ background: '#fff', border: '1px solid #cbd5e1', padding: '4px 8px', borderRadius: '12px', cursor: 'pointer', fontWeight: 600 }}
        >
          📋 PNR Status
        </button>
        <button
          onClick={() => handleSendMessage('Senior citizen concession proof')}
          style={{ background: '#fff', border: '1px solid #cbd5e1', padding: '4px 8px', borderRadius: '12px', cursor: 'pointer', fontWeight: 600 }}
        >
          📎 रियायत अपलोड
        </button>
      </div>

      {/* Chat Messages Area */}
      <div className="copilot-chat-area">
        {messages.map((m) => (
          <div key={m.id} className={`chat-bubble ${m.role === 'user' ? 'chat-user' : 'chat-agent'}`}>
            <div>{m.content}</div>

            {/* In-chat action buttons */}
            {m.cardType === 'TRAIN_SEARCH_RESULTS' && (
              <div style={{ marginTop: '8px' }}>
                <button
                  onClick={() => onOpenCheckout('12951')}
                  style={{ background: '#fb792b', color: '#fff', border: 'none', padding: '6px 12px', borderRadius: '4px', fontSize: '11px', fontWeight: 700, cursor: 'pointer' }}
                >
                  💳 In-App Book 12951
                </button>
              </div>
            )}

            <div style={{ fontSize: '9px', color: m.role === 'user' ? '#93c5fd' : '#94a3b8', marginTop: '4px', textAlign: 'right' }}>
              {m.timestamp}
            </div>
          </div>
        ))}

        {isStreaming && (
          <div style={{ alignSelf: 'flex-start', background: '#f1f5f9', padding: '8px 12px', borderRadius: '8px', fontSize: '12px', color: '#213d77', fontWeight: 600 }}>
            ⏳ {currentStepMsg}
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Input Bar */}
      <div className="copilot-input-bar">
        <button
          onClick={handleVoiceToggle}
          className={`voice-mic-btn ${isListening ? 'listening' : ''}`}
          title={isListening ? 'Listening... click to stop' : 'Click to Speak'}
        >
          {isListening ? '🔴' : '🎙️'}
        </button>

        <input
          type="text"
          value={inputQuery}
          onChange={(e) => setInputQuery(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && handleSendMessage()}
          placeholder={language === 'ta' ? 'ரயில், PNR, அல்லது கேட்கவும்...' : 'ट्रेन, PNR, या टिकट के बारे में पूछें...'}
          className="copilot-input"
        />

        <button
          onClick={() => handleSendMessage()}
          disabled={!inputQuery.trim() || isStreaming}
          style={{ background: '#213d77', color: '#fff', border: 'none', padding: '10px 14px', borderRadius: '6px', fontWeight: 700, cursor: 'pointer' }}
        >
          ➔
        </button>
      </div>
    </aside>
  );
};
