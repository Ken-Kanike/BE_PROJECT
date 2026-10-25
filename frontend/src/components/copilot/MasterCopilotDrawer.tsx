'use client';

import React, { useState, useEffect, useRef } from 'react';
import Link from 'next/link';
import { 
  Bot, 
  Sparkles, 
  X, 
  Train, 
  Radio, 
  Search, 
  FileText, 
  User, 
  UserCheck, 
  Edit3, 
  Clock, 
  CheckCircle2, 
  Upload, 
  CreditCard, 
  Ticket, 
  ArrowRight, 
  Mic, 
  Send, 
  Loader2, 
  Save, 
  Zap,
  Trash2
} from 'lucide-react';
import { useLanguage, LanguageCode } from '../../context/LanguageContext';

interface CopilotDrawerProps {
  isOpen: boolean;
  onClose: () => void;
  language: string;
  onLanguageChange: (lang: string) => void;
  onOpenDocumentDrop?: (docType?: string) => void;
  onOpenCheckout?: (trainNo?: string) => void;
}

interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: string;
  cardType?: string;
  cardData?: any;
}

const InlineProfileCard: React.FC<{ initialProfile: any; onProfileUpdated?: (savedData: any) => void }> = ({
  initialProfile,
  onProfileUpdated
}) => {
  const { language } = useLanguage();
  const isHi = language === 'hi';

  const [formData, setFormData] = useState({
    full_name: initialProfile?.full_name || 'Rahul Sharma',
    age: initialProfile?.age || 28,
    gender: initialProfile?.gender || 'M',
    mobile: initialProfile?.mobile || '9876543210',
    address: initialProfile?.address || 'New Delhi, India',
    berth_preference: initialProfile?.berth_preference || 'LB'
  });
  const [isSaving, setIsSaving] = useState(false);
  const [saved, setSaved] = useState(false);

  useEffect(() => {
    if (initialProfile) {
      setFormData((prev) => ({
        ...prev,
        full_name: initialProfile.full_name || prev.full_name,
        age: initialProfile.age || prev.age,
        gender: initialProfile.gender || prev.gender,
        mobile: initialProfile.mobile || prev.mobile,
        address: initialProfile.address || prev.address,
        berth_preference: initialProfile.berth_preference || prev.berth_preference
      }));
    } else {
      try {
        const local = localStorage.getItem('irctc_user_profile');
        if (local) {
          const parsed = JSON.parse(local);
          setFormData((prev) => ({ ...prev, ...parsed }));
        }
      } catch {}
    }
  }, [initialProfile]);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSaving(true);
    try {
      let res = await fetch('/api/profile', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(formData)
      });
      if (!res.ok) {
        res = await fetch('http://127.0.0.1:8000/api/profile', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(formData)
        });
      }
      if (res.ok) {
        const data = await res.json();
        const savedData = { ...formData, ...(data.profile || {}) };
        setFormData(savedData);
        localStorage.setItem('irctc_user_profile', JSON.stringify(savedData));
        window.dispatchEvent(new CustomEvent('PROFILE_UPDATED', { detail: savedData }));
        setSaved(true);
        setTimeout(() => setSaved(false), 3500);
        if (onProfileUpdated) {
          onProfileUpdated(savedData);
        }
      } else {
        alert(isHi ? 'अपडेट विफल रहा' : 'Update failed');
      }
    } catch {
      alert(isHi ? 'सर्वर त्रुटि' : 'Server error');
    } finally {
      setIsSaving(false);
    }
  };

  return (
    <div style={{ marginTop: '10px', background: '#f8fafc', borderRadius: '8px', padding: '12px', border: '1.5px solid #213d77', color: '#1e293b' }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '8px', borderBottom: '1px solid #e2e8f0', paddingBottom: '4px' }}>
        <div style={{ fontSize: '12px', fontWeight: 800, color: '#213d77', display: 'flex', alignItems: 'center', gap: '6px' }}>
          <Edit3 size={13} />
          <span>{isHi ? 'यात्री प्रोफ़ाइल विवरण' : 'Passenger Profile Details'}</span>
        </div>
        {saved && (
          <span style={{ fontSize: '10px', color: '#16a34a', fontWeight: 700, display: 'flex', alignItems: 'center', gap: '3px' }}>
            <CheckCircle2 size={11} />
            {isHi ? 'सुरक्षित हो गया' : 'Saved'}
          </span>
        )}
      </div>

      <form onSubmit={handleSave} style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
        <div>
          <label style={{ fontSize: '10px', fontWeight: 700, color: '#64748b' }}>{isHi ? 'पूरा नाम' : 'Full Name'}</label>
          <input
            type="text"
            value={formData.full_name}
            onChange={(e) => setFormData({ ...formData, full_name: e.target.value })}
            style={{ width: '100%', padding: '4px 6px', fontSize: '11px', borderRadius: '4px', border: '1px solid #cbd5e1' }}
            required
          />
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '6px' }}>
          <div>
            <label style={{ fontSize: '10px', fontWeight: 700, color: '#64748b' }}>{isHi ? 'उम्र' : 'Age'}</label>
            <input
              type="number"
              value={formData.age}
              onChange={(e) => setFormData({ ...formData, age: parseInt(e.target.value) || 18 })}
              style={{ width: '100%', padding: '4px 6px', fontSize: '11px', borderRadius: '4px', border: '1px solid #cbd5e1' }}
              min={1}
              max={120}
              required
            />
          </div>
          <div>
            <label style={{ fontSize: '10px', fontWeight: 700, color: '#64748b' }}>{isHi ? 'लिंग' : 'Gender'}</label>
            <select
              value={formData.gender}
              onChange={(e) => setFormData({ ...formData, gender: e.target.value })}
              style={{ width: '100%', padding: '4px 6px', fontSize: '11px', borderRadius: '4px', border: '1px solid #cbd5e1', background: '#fff' }}
            >
              <option value="M">{isHi ? 'पुरुष' : 'Male'}</option>
              <option value="F">{isHi ? 'महिला' : 'Female'}</option>
              <option value="T">{isHi ? 'अन्य' : 'Transgender'}</option>
            </select>
          </div>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '6px' }}>
          <div>
            <label style={{ fontSize: '10px', fontWeight: 700, color: '#64748b' }}>{isHi ? 'बर्थ पसंद' : 'Berth Preference'}</label>
            <select
              value={formData.berth_preference}
              onChange={(e) => setFormData({ ...formData, berth_preference: e.target.value })}
              style={{ width: '100%', padding: '4px 6px', fontSize: '11px', borderRadius: '4px', border: '1px solid #cbd5e1', background: '#fff' }}
            >
              <option value="LB">Lower Berth (LB)</option>
              <option value="MB">Middle Berth (MB)</option>
              <option value="UB">Upper Berth (UB)</option>
              <option value="SL">Side Lower (SL)</option>
              <option value="SU">Side Upper (SU)</option>
            </select>
          </div>
          <div>
            <label style={{ fontSize: '10px', fontWeight: 700, color: '#64748b' }}>{isHi ? 'मोबाइल' : 'Mobile'}</label>
            <input
              type="tel"
              value={formData.mobile}
              onChange={(e) => setFormData({ ...formData, mobile: e.target.value })}
              style={{ width: '100%', padding: '4px 6px', fontSize: '11px', borderRadius: '4px', border: '1px solid #cbd5e1' }}
            />
          </div>
        </div>

        <div>
          <label style={{ fontSize: '10px', fontWeight: 700, color: '#64748b' }}>{isHi ? 'पता' : 'Address'}</label>
          <input
            type="text"
            value={formData.address}
            onChange={(e) => setFormData({ ...formData, address: e.target.value })}
            style={{ width: '100%', padding: '4px 6px', fontSize: '11px', borderRadius: '4px', border: '1px solid #cbd5e1' }}
          />
        </div>

        <button
          type="submit"
          disabled={isSaving}
          style={{
            background: '#fb792b',
            color: '#fff',
            border: 'none',
            padding: '7px',
            borderRadius: '4px',
            fontSize: '11px',
            fontWeight: 800,
            cursor: 'pointer',
            marginTop: '4px',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            gap: '6px'
          }}
        >
          {isSaving ? (
            <>
              <Loader2 size={12} className="animate-spin" />
              <span>{isHi ? 'सहेजा जा रहा है...' : 'Saving...'}</span>
            </>
          ) : (
            <>
              <Save size={12} />
              <span>{isHi ? 'विवरण सहेजें' : 'Save Profile Details'}</span>
            </>
          )}
        </button>
      </form>
    </div>
  );
};

export const MasterCopilotDrawer: React.FC<CopilotDrawerProps> = ({
  isOpen,
  onClose,
  language: propLanguage,
  onLanguageChange
}) => {
  const { language, setLanguage, t } = useLanguage();
  const [messages, setMessages] = useState<Message[]>([]);
  const [inputQuery, setInputQuery] = useState('');
  const [isStreaming, setIsStreaming] = useState(false);
  const [isListening, setIsListening] = useState(false);
  const [currentStepMsg, setCurrentStepMsg] = useState('');
  const [uploadingDoc, setUploadingDoc] = useState(false);
  const [uploadedDocName, setUploadedDocName] = useState('');
  const [payingBookingId, setPayingBookingId] = useState<string | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const recognitionRef = useRef<any>(null);

  // Initialize or update welcome greeting when language changes
  useEffect(() => {
    setMessages((prev) => {
      if (prev.length === 0 || (prev.length === 1 && prev[0].id === 'welcome')) {
        return [
          {
            id: 'welcome',
            role: 'assistant',
            content: t('copilotGreeting'),
            timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
          }
        ];
      }
      return prev;
    });
  }, [language]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, currentStepMsg, isStreaming]);

  // Voice Recognition via Web Speech API
  const handleVoiceToggle = () => {
    if (!('webkitSpeechRecognition' in window || 'SpeechRecognition' in window)) {
      alert('Speech recognition is not supported in this browser. Please type your query.');
      return;
    }

    if (isListening) {
      if (recognitionRef.current) {
        try {
          recognitionRef.current.stop();
        } catch (e) {}
      }
      setIsListening(false);
      return;
    }

    const SpeechRecognition = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
    const recognition = new SpeechRecognition();
    recognitionRef.current = recognition;

    const langMap: Record<string, string> = {
      en: 'en-IN',
      hi: 'hi-IN',
      ta: 'ta-IN',
      te: 'te-IN',
      mr: 'mr-IN',
      gu: 'gu-IN',
      bn: 'bn-IN'
    };

    recognition.lang = langMap[language] || 'en-IN';
    recognition.continuous = false;
    recognition.interimResults = false;

    recognition.onstart = () => {
      setIsListening(true);
    };

    recognition.onresult = (event: any) => {
      const speechText = event.results[0][0].transcript;
      setInputQuery(speechText);
      setIsListening(false);
      handleSendMessage(speechText);
    };

    recognition.onerror = () => {
      setIsListening(false);
    };

    recognition.onend = () => {
      setIsListening(false);
    };

    try {
      recognition.start();
    } catch {
      setIsListening(false);
    }
  };

  const handleSendMessage = async (textToSend?: string) => {
    const query = (textToSend || inputQuery).trim();
    if (!query || isStreaming) return;

    const userMsg: Message = {
      id: Date.now().toString(),
      role: 'user',
      content: query,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    };

    setMessages((prev) => [...prev, userMsg]);
    setInputQuery('');
    setIsStreaming(true);
    setCurrentStepMsg(language === 'hi' ? 'विश्लेषण किया जा रहा है...' : 'Analyzing railway request...');

    try {
      const response = await fetch('http://127.0.0.1:8000/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          session_id: 'copilot_' + (typeof window !== 'undefined' ? window.navigator.userAgent.slice(0, 10) : 'user'),
          query: query,
          language: language
        })
      });

      if (!response.ok) {
        throw new Error('Backend error: ' + response.statusText);
      }

      const reader = response.body?.getReader();
      const decoder = new TextDecoder();
      let buffer = '';
      let receivedAssistantMessage = false;

      if (reader) {
        while (true) {
          const { done, value } = await reader.read();
          if (done) break;

          buffer += decoder.decode(value, { stream: true });
          const blocks = buffer.split(/\r?\n\r?\n/);
          buffer = blocks.pop() || '';

          for (const block of blocks) {
            const trimmed = block.trim();
            if (!trimmed) continue;

            const dataLines = trimmed
              .split(/\r?\n/)
              .filter((l) => l.startsWith('data:'))
              .map((l) => l.replace(/^data:\s*/, ''));

            if (dataLines.length > 0) {
              const jsonStr = dataLines.join('\n');
              try {
                const event = JSON.parse(jsonStr);
                if (event.step && event.message) {
                  setCurrentStepMsg(event.message);
                }

                if (event.status === 'COMPLETED') {
                  receivedAssistantMessage = true;
                  const assistantMsg: Message = {
                    id: (Date.now() + Math.random()).toString(),
                    role: 'assistant',
                    content: event.text_response || 'Request processed successfully.',
                    timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
                    cardType: event.card_type,
                    cardData: event.card_data
                  };
                  setMessages((prev) => [...prev, assistantMsg]);

                  if (event.ui_actions && Array.isArray(event.ui_actions)) {
                    for (const act of event.ui_actions) {
                      if (act.action === 'FORM_AUTOFILL') {
                        window.dispatchEvent(new CustomEvent('IRCTC_AUTOFILL_FORM', { detail: act.fields }));
                      }
                    }
                  }
                }
              } catch (parseErr) {
                console.error('SSE JSON parse error:', parseErr, jsonStr);
              }
            }
          }
        }

        // Flush any remaining trailing event in buffer
        if (buffer.trim()) {
          const dataLines = buffer
            .trim()
            .split(/\r?\n/)
            .filter((l) => l.startsWith('data:'))
            .map((l) => l.replace(/^data:\s*/, ''));

          if (dataLines.length > 0) {
            try {
              const event = JSON.parse(dataLines.join('\n'));
              if (event.status === 'COMPLETED') {
                receivedAssistantMessage = true;
                const assistantMsg: Message = {
                  id: (Date.now() + Math.random()).toString(),
                  role: 'assistant',
                  content: event.text_response || 'Request processed successfully.',
                  timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
                  cardType: event.card_type,
                  cardData: event.card_data
                };
                setMessages((prev) => [...prev, assistantMsg]);
              }
            } catch (e) {
              console.error(e);
            }
          }
        }

        if (!receivedAssistantMessage) {
          setMessages((prev) => [
            ...prev,
            {
              id: (Date.now() + Math.random()).toString(),
              role: 'assistant',
              content: language === 'hi' 
                ? 'अनुरोध संसाधित किया गया।' 
                : 'Request processed. Please check live train schedule or seat availability.',
              timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
            }
          ]);
        }
      }
    } catch (err: any) {
      console.error('Chat error:', err);
      setMessages((prev) => [
        ...prev,
        {
          id: (Date.now() + Math.random()).toString(),
          role: 'assistant',
          content: language === 'hi'
            ? 'सर्वर से कनेक्ट करने में त्रुटि। कृपया पुनः प्रयास करें।'
            : 'Could not connect to railway server. Please verify backend is running.',
          timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
        }
      ]);
    } finally {
      setIsStreaming(false);
      setCurrentStepMsg('');
    }
  };

  // Inline Document Upload Handler
  const handleInlineFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    setUploadingDoc(true);
    const formData = new FormData();
    formData.append('file', file);
    formData.append('document_type', 'CONCESSION_ID');
    formData.append('passenger_name', 'Senior Citizen');

    try {
      const res = await fetch('http://127.0.0.1:8000/api/upload/document', {
        method: 'POST',
        body: formData
      });
      if (res.ok) {
        setUploadedDocName(file.name);
        setUploadingDoc(false);
        handleSendMessage(language === 'hi' ? `मैंने प्रमाण पत्र (${file.name}) अपलोड कर दिया है।` : `I have uploaded the certificate (${file.name}).`);
      } else {
        alert('Upload failed.');
        setUploadingDoc(false);
      }
    } catch {
      alert('Upload error.');
      setUploadingDoc(false);
    }
  };

  // Inline Razorpay In-App Payment Handler
  const handleInlineRazorpayPay = async (cardData: any, msgId: string) => {
    setPayingBookingId(cardData.booking_id);

    try {
      const orderRes = await fetch('http://127.0.0.1:8000/api/payment/create-order', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          train_number: cardData.train_number,
          train_name: cardData.train_name,
          source: cardData.source,
          destination: cardData.destination,
          journey_date: cardData.journey_date,
          travel_class: cardData.travel_class || '3A',
          quota: cardData.quota || 'GN',
          passengers: cardData.passengers,
          contact_email: 'passenger.irctc@gmail.com',
          contact_phone: '9876543210'
        })
      });

      if (!orderRes.ok) throw new Error('Order creation failed');

      const orderData = await orderRes.json();
      const razorpayKey = orderData.key_id || 'rzp_test_fllYL7w4K3aJOZ';

      const executeVerification = async (payId: string, sig: string) => {
        const verifyRes = await fetch('http://127.0.0.1:8000/api/payment/verify', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            booking_id: orderData.booking_id,
            razorpay_order_id: orderData.order_id,
            razorpay_payment_id: payId,
            razorpay_signature: sig
          })
        });

        if (!verifyRes.ok) throw new Error('Payment verification failed');

        const verifyData = await verifyRes.json();
        setPayingBookingId(null);

        setMessages((prev) =>
          prev.map((m) =>
            m.id === msgId
              ? {
                  ...m,
                  cardType: 'INLINE_BOOKING_CONFIRMED',
                  cardData: {
                    ...cardData,
                    pnr_number: verifyData.pnr_number,
                    payment_id: payId,
                    coach: verifyData.coach || 'B2',
                    berth: verifyData.berth || '21 (LB)'
                  }
                }
              : m
          )
        );
      };

      if (typeof window !== 'undefined' && (window as any).Razorpay) {
        const options = {
          key: razorpayKey,
          amount: orderData.amount_paisa,
          currency: 'INR',
          name: 'Indian Railways / IRCTC',
          description: `Ticket #${cardData.train_number} - PNR ${orderData.pnr_number}`,
          order_id: orderData.order_id,
          handler: async function (resp: any) {
            await executeVerification(resp.razorpay_payment_id, resp.razorpay_signature);
          },
          prefill: {
            name: cardData.passengers?.[0]?.name || 'Passenger',
            email: 'passenger@gmail.com',
            contact: '9876543210'
          },
          theme: { color: '#213d77' }
        };
        const rzp = new (window as any).Razorpay(options);
        rzp.open();
        setPayingBookingId(null);
      } else {
        await executeVerification('pay_TEST_' + Date.now(), 'demo_signature_ok');
      }
    } catch (err: any) {
      setPayingBookingId(null);
      alert(err.message || 'Payment initiation failed.');
    }
  };

  return (
    <aside className={`copilot-drawer ${isOpen ? '' : 'closed'}`} aria-label="IRCTC Saarthi Copilot Drawer">
      {/* Header */}
      <div className="copilot-header">
        <div className="copilot-title">
          <Bot size={20} className="text-amber-400" />
          <div>
            <div style={{ fontWeight: 800 }}>{t('copilotDrawerTitle')}</div>
            <div style={{ fontSize: '11px', color: '#93c5fd', fontWeight: 600 }}>
              {t('copilotDrawerSubtitle')}
            </div>
          </div>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <select
            value={language}
            onChange={(e) => {
              const newL = e.target.value as LanguageCode;
              setLanguage(newL);
              if (onLanguageChange) onLanguageChange(newL);
            }}
            className="copilot-lang-select"
            aria-label="Copilot Language"
          >
            <option value="en">English</option>
            <option value="hi">हिन्दी</option>
            <option value="ta">தமிழ்</option>
            <option value="te">తెలుగు</option>
            <option value="mr">मराठी</option>
            <option value="gu">ગુજરાતી</option>
            <option value="bn">বাংলা</option>
          </select>
          <button 
            onClick={onClose} 
            className="copilot-close-btn"
            title="Close Drawer"
            aria-label="Close Drawer"
          >
            <X size={18} />
          </button>
        </div>
      </div>

      {/* Quick Prompt Chips */}
      <div className="copilot-quick-chips">
        <button
          type="button"
          onClick={() => handleSendMessage(language === 'hi' ? 'मुंबई से दिल्ली की ट्रेनें' : 'Trains from Mumbai to Delhi')}
          className="prompt-chip"
        >
          <Train size={12} className="text-blue-600" />
          <span>{t('quickChipMumbaiDelhi')}</span>
        </button>
        <button
          type="button"
          onClick={() => handleSendMessage('12951 status')}
          className="prompt-chip"
        >
          <Radio size={12} className="text-emerald-600" />
          <span>{t('quickChipLiveGps')}</span>
        </button>
        <button
          type="button"
          onClick={() => handleSendMessage('PNR 4522988041')}
          className="prompt-chip"
        >
          <Search size={12} className="text-amber-600" />
          <span>{t('quickChipPnr')}</span>
        </button>
        <button
          type="button"
          onClick={() => handleSendMessage(language === 'hi' ? 'मुझे अपनी डिटेल्स अपडेट करनी है' : 'I want to update my profile details')}
          className="prompt-chip chip-highlight"
        >
          <User size={12} className="text-blue-700" />
          <span>{t('btnEditProfile')}</span>
        </button>
      </div>

      {/* Chat Messages Area */}
      <div className="copilot-chat-area">
        {messages.map((m) => (
          <div key={m.id} className={`chat-bubble ${m.role === 'user' ? 'chat-user' : 'chat-agent'}`}>
            <div style={{ lineHeight: '1.45', whiteSpace: 'pre-wrap' }}>{m.content}</div>

            {/* 1. INLINE TRAIN SELECTION CARD */}
            {(m.cardType === 'INLINE_TRAIN_SELECTION' || m.cardType === 'TRAIN_SEARCH_RESULTS') && m.cardData && (
              <div className="inline-action-card">
                <div style={{ fontSize: '11px', color: '#64748b', fontWeight: 700, marginBottom: '6px' }}>
                  {language === 'hi' ? `उपलब्ध ट्रेनें (${m.cardData.source_station} ➔ ${m.cardData.destination_station}):` : `Available Trains (${m.cardData.source_station} to ${m.cardData.destination_station}):`}
                </div>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
                  {(m.cardData.trains || []).slice(0, 3).map((t: any, tIdx: number) => (
                    <div key={tIdx} style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', background: '#f8fafc', padding: '6px 10px', borderRadius: '6px', border: '1px solid #e2e8f0', fontSize: '12px' }}>
                      <div>
                        <strong>#{t.train_number}</strong> {t.train_name}
                        <div style={{ fontSize: '10px', color: '#64748b', display: 'flex', alignItems: 'center', gap: '4px', marginTop: '2px' }}>
                          <Clock size={10} />
                          <span>{t.departure_time} to {t.arrival_time} ({t.duration})</span>
                        </div>
                      </div>
                      <button
                        onClick={() => handleSendMessage(language === 'hi' ? `ट्रेन #${t.train_number} (${t.train_name}) बुक करें` : `Book train #${t.train_number} (${t.train_name})`)}
                        style={{ background: '#213d77', color: '#fff', border: 'none', padding: '5px 10px', borderRadius: '4px', fontSize: '11px', fontWeight: 700, cursor: 'pointer', display: 'flex', alignItems: 'center', gap: '4px' }}
                      >
                        <CheckCircle2 size={12} />
                        <span>{language === 'hi' ? 'चुनें' : 'Select'}</span>
                      </button>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* 2. INLINE CONCESSION / DOCUMENT DROP CARD */}
            {(m.cardType === 'INLINE_DOCUMENT_DROP' || m.cardType === 'DOCUMENT_DROP_REQUEST') && (
              <div style={{ marginTop: '10px', background: '#f0fdf4', borderRadius: '8px', padding: '12px', border: '1.5px dashed #22c55e', color: '#166534' }}>
                <div style={{ fontSize: '12px', fontWeight: 800, marginBottom: '4px', display: 'flex', alignItems: 'center', gap: '6px' }}>
                  <FileText size={14} />
                  <span>{language === 'hi' ? 'रियायत प्रमाण पत्र अपलोड' : 'Concession Document Upload'}</span>
                </div>
                <div style={{ fontSize: '11px', color: '#15803d', marginBottom: '8px' }}>
                  {language === 'hi' ? 'छूट के लिए अपना दस्तावेज़ चुनें (PDF, JPG, PNG):' : 'Upload ID or certificate proof for Senior Citizen / Divyangjan concession:'}
                </div>

                {uploadedDocName ? (
                  <div style={{ background: '#dcfce7', padding: '6px 10px', borderRadius: '4px', fontSize: '11px', fontWeight: 700, color: '#15803d', display: 'flex', alignItems: 'center', gap: '6px' }}>
                    <CheckCircle2 size={13} />
                    <span>{uploadedDocName}</span>
                  </div>
                ) : (
                  <label style={{ display: 'inline-flex', alignItems: 'center', gap: '6px', background: '#16a34a', color: '#fff', padding: '6px 14px', borderRadius: '6px', fontSize: '12px', fontWeight: 700, cursor: 'pointer' }}>
                    {uploadingDoc ? (
                      <>
                        <Loader2 size={12} className="animate-spin" />
                        <span>{language === 'hi' ? 'अपलोड हो रहा है...' : 'Uploading...'}</span>
                      </>
                    ) : (
                      <>
                        <Upload size={12} />
                        <span>{language === 'hi' ? 'दस्तावेज़ चुनें व जोड़ें' : 'Choose Document'}</span>
                      </>
                    )}
                    <input
                      type="file"
                      accept=".pdf,image/*"
                      onChange={handleInlineFileUpload}
                      style={{ display: 'none' }}
                      disabled={uploadingDoc}
                    />
                  </label>
                )}
              </div>
            )}

            {/* 3. INLINE CHECKOUT & RAZORPAY PAYMENT CARD */}
            {m.cardType === 'INLINE_CHECKOUT_CARD' && m.cardData && (
              <div style={{ marginTop: '10px', background: '#ffffff', borderRadius: '8px', padding: '12px', border: '2px solid #213d77', color: '#1e293b' }}>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', borderBottom: '1px solid #e2e8f0', paddingBottom: '6px', marginBottom: '8px' }}>
                  <div style={{ fontSize: '13px', fontWeight: 800, color: '#213d77', display: 'flex', alignItems: 'center', gap: '6px' }}>
                    <Ticket size={14} />
                    <span>{language === 'hi' ? 'आरक्षण सारांश (भुगतान हेतु तैयार)' : 'Reservation Summary (Ready)'}</span>
                  </div>
                  <div style={{ fontSize: '11px', fontWeight: 700, background: '#fef3c7', color: '#b45309', padding: '2px 6px', borderRadius: '4px' }}>
                    {m.cardData.travel_class || '3A'} | {m.cardData.quota || 'GN'}
                  </div>
                </div>

                <div style={{ fontSize: '11px', color: '#475569', display: 'flex', flexDirection: 'column', gap: '3px', marginBottom: '8px' }}>
                  <div><strong>{language === 'hi' ? 'ट्रेन:' : 'Train:'}</strong> #{m.cardData.train_number} - {m.cardData.train_name}</div>
                  <div><strong>{language === 'hi' ? 'मार्ग:' : 'Route:'}</strong> {m.cardData.source} to {m.cardData.destination}</div>
                  <div><strong>{language === 'hi' ? 'यात्रा तिथि:' : 'Date:'}</strong> {m.cardData.journey_date}</div>
                  <div>
                    <strong>{language === 'hi' ? 'यात्री:' : 'Passengers:'}</strong>{' '}
                    {m.cardData.passengers?.map((p: any) => `${p.name} (${p.age}/${p.gender}, ${p.berth_preference || 'LB'})`).join(', ')}
                  </div>
                  <div style={{ fontSize: '14px', fontWeight: 900, color: '#047857', marginTop: '4px' }}>
                    {language === 'hi' ? 'कुल किराया:' : 'Total Fare:'} ₹{m.cardData.total_fare}
                  </div>
                </div>

                <button
                  onClick={() => handleInlineRazorpayPay(m.cardData, m.id)}
                  disabled={payingBookingId === m.cardData.booking_id}
                  style={{
                    width: '100%',
                    background: '#fb792b',
                    color: '#ffffff',
                    border: 'none',
                    padding: '8px',
                    borderRadius: '6px',
                    fontSize: '12px',
                    fontWeight: 800,
                    cursor: 'pointer',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    gap: '6px'
                  }}
                >
                  {payingBookingId === m.cardData.booking_id ? (
                    <>
                      <Loader2 size={13} className="animate-spin" />
                      <span>{language === 'hi' ? 'सत्यापित हो रहा है...' : 'Verifying Payment...'}</span>
                    </>
                  ) : (
                    <>
                      <CreditCard size={13} />
                      <span>{language === 'hi' ? `₹${m.cardData.total_fare} का भुगतान करें (Razorpay)` : `Pay ₹${m.cardData.total_fare} via Razorpay`}</span>
                    </>
                  )}
                </button>
              </div>
            )}

            {/* 4. INLINE BOOKING CONFIRMED CARD */}
            {m.cardType === 'INLINE_BOOKING_CONFIRMED' && m.cardData && (
              <div style={{ marginTop: '10px', background: '#ecfdf5', borderRadius: '8px', padding: '12px', border: '1.5px solid #10b981', color: '#065f46' }}>
                <div style={{ fontSize: '13px', fontWeight: 900, marginBottom: '6px', display: 'flex', alignItems: 'center', gap: '6px' }}>
                  <CheckCircle2 size={15} style={{ color: '#059669' }} />
                  <span>{language === 'hi' ? 'टिकट सफलतापूर्वक बुक हो गया!' : 'Ticket Confirmed Successfully!'}</span>
                </div>
                <div style={{ fontSize: '11px', display: 'flex', flexDirection: 'column', gap: '3px', marginBottom: '10px' }}>
                  <div><strong>10-Digit PNR:</strong> <span style={{ letterSpacing: '1px', fontWeight: 900, color: '#047857' }}>{m.cardData.pnr_number}</span></div>
                  <div><strong>Coach / Berth:</strong> {m.cardData.coach}-{m.cardData.berth}</div>
                  <div><strong>Train:</strong> #{m.cardData.train_number} ({m.cardData.source} to {m.cardData.destination})</div>
                  <div><strong>Status:</strong> CNF / CONFIRMED (PAID)</div>
                </div>

                <Link
                  href={`/bookings/${m.cardData.pnr_number}`}
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    gap: '6px',
                    background: '#213d77',
                    color: '#ffffff',
                    padding: '8px 12px',
                    borderRadius: '6px',
                    fontSize: '11px',
                    fontWeight: 800,
                    textDecoration: 'none'
                  }}
                >
                  <FileText size={13} />
                  <span>{language === 'hi' ? 'आधिकारिक ई-टिकट (ERS) देखें व प्रिंट करें' : 'View & Print Official E-Ticket (ERS)'}</span>
                  <ArrowRight size={13} />
                </Link>
              </div>
            )}

            {/* 5. INLINE USER PROFILE CARD */}
            {m.cardType === 'INLINE_PROFILE_CARD' && (
              <InlineProfileCard
                initialProfile={m.cardData}
                onProfileUpdated={(savedData) => {
                  setMessages((prev) => [
                    ...prev,
                    {
                      id: Date.now().toString(),
                      role: 'assistant',
                      content: language === 'hi' 
                        ? `आपकी प्रोफ़ाइल सुरक्षित कर ली गई है (${savedData.full_name}, ${savedData.age} वर्ष, ${savedData.berth_preference || 'LB'} बर्थ)।`
                        : `Your profile has been saved successfully (${savedData.full_name}, ${savedData.age} yrs, ${savedData.berth_preference || 'LB'}).`,
                      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
                    }
                  ]);
                }}
              />
            )}

            {/* 6. AWAITING PASSENGERS ACTION BAR */}
            {m.cardType === 'AWAITING_PASSENGERS_PROMPT' && m.cardData && (
              <div style={{ marginTop: '10px', background: '#f8fafc', borderRadius: '8px', padding: '10px', border: '1px solid #cbd5e1' }}>
                <div style={{ fontSize: '11px', color: '#475569', marginBottom: '8px', fontWeight: 700, display: 'flex', alignItems: 'center', gap: '5px' }}>
                  <Zap size={13} className="text-amber-500" />
                  <span>{t('quickActionsLabel')}</span>
                </div>
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px' }}>
                  <button
                    onClick={() => handleSendMessage(language === 'hi' ? 'हाँ, मेरे लिए बुक करो' : 'Yes, book ticket for me')}
                    style={{
                      background: '#213d77',
                      color: '#ffffff',
                      border: 'none',
                      padding: '6px 12px',
                      borderRadius: '4px',
                      fontSize: '11px',
                      fontWeight: 700,
                      cursor: 'pointer',
                      display: 'flex',
                      alignItems: 'center',
                      gap: '5px'
                    }}
                  >
                    <UserCheck size={12} />
                    <span>{t('btnBookForMe')}</span>
                  </button>
                  <button
                    onClick={() => handleSendMessage(language === 'hi' ? 'मुझे अपनी डिटेल्स अपडेट करनी है' : 'I want to update my profile details')}
                    style={{
                      background: '#ffffff',
                      color: '#213d77',
                      border: '1px solid #213d77',
                      padding: '6px 12px',
                      borderRadius: '4px',
                      fontSize: '11px',
                      fontWeight: 700,
                      cursor: 'pointer',
                      display: 'flex',
                      alignItems: 'center',
                      gap: '5px'
                    }}
                  >
                    <Edit3 size={12} />
                    <span>{t('btnEditProfile')}</span>
                  </button>
                </div>
              </div>
            )}

            <div style={{ fontSize: '9px', color: m.role === 'user' ? '#93c5fd' : '#94a3b8', marginTop: '4px', textAlign: 'right' }}>
              {m.timestamp}
            </div>
          </div>
        ))}

        {isStreaming && (
          <div style={{ alignSelf: 'flex-start', background: '#f1f5f9', padding: '8px 12px', borderRadius: '8px', fontSize: '12px', color: '#213d77', fontWeight: 600, display: 'flex', alignItems: 'center', gap: '6px' }}>
            <Loader2 size={13} className="animate-spin text-blue-700" />
            <span>{currentStepMsg}</span>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Input Bar */}
      <div className="copilot-input-bar">
        <button
          type="button"
          onClick={handleVoiceToggle}
          className={`voice-mic-btn ${isListening ? 'listening' : ''}`}
          title={isListening ? 'Listening... click to stop' : 'Click to Speak'}
          aria-label="Voice input microphone"
        >
          <Mic size={16} />
        </button>

        <input
          type="text"
          value={inputQuery}
          onChange={(e) => setInputQuery(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && handleSendMessage()}
          placeholder={t('inputPlaceholder')}
          className="copilot-input"
          aria-label="Chat query input"
        />

        <button
          type="button"
          onClick={() => handleSendMessage()}
          disabled={!inputQuery.trim() || isStreaming}
          className="copilot-send-btn"
          aria-label="Send query"
        >
          <Send size={15} />
        </button>
      </div>
    </aside>
  );
};
