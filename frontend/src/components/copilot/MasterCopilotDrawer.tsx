'use client';

import React, { useState, useEffect, useRef } from 'react';
import Link from 'next/link';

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
        alert('अपडेट विफल रहा');
      }
    } catch {
      alert('सर्वर त्रुटि');
    } finally {
      setIsSaving(false);
    }
  };

  return (
    <div style={{ marginTop: '10px', background: '#f8fafc', borderRadius: '8px', padding: '12px', border: '1.5px solid #213d77', color: '#1e293b' }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '8px', borderBottom: '1px solid #e2e8f0', paddingBottom: '4px' }}>
        <strong style={{ fontSize: '12px', color: '#213d77' }}>👤 व्यक्तिगत प्रोफ़ाइल विवरण (In-Chat Edit)</strong>
        <Link href="/settings" style={{ fontSize: '10px', color: '#2563eb', fontWeight: 700, textDecoration: 'none' }}>
          पूर्ण सेटिंग्स ➔
        </Link>
      </div>

      {saved && (
        <div style={{ background: '#dcfce7', color: '#15803d', padding: '4px 8px', borderRadius: '4px', fontSize: '11px', fontWeight: 700, marginBottom: '8px' }}>
          ✅ प्रोफ़ाइल सफलतापूर्वक सुरक्षित हो गई!
        </div>
      )}

      <form onSubmit={handleSave} style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '6px' }}>
          <div>
            <label style={{ fontSize: '10px', fontWeight: 700, color: '#64748b' }}>पूरा नाम</label>
            <input
              type="text"
              value={formData.full_name}
              onChange={(e) => setFormData({ ...formData, full_name: e.target.value })}
              style={{ width: '100%', padding: '4px 6px', fontSize: '11px', borderRadius: '4px', border: '1px solid #cbd5e1' }}
            />
          </div>
          <div>
            <label style={{ fontSize: '10px', fontWeight: 700, color: '#64748b' }}>उम्र</label>
            <input
              type="number"
              value={formData.age}
              onChange={(e) => setFormData({ ...formData, age: parseInt(e.target.value) || 20 })}
              style={{ width: '100%', padding: '4px 6px', fontSize: '11px', borderRadius: '4px', border: '1px solid #cbd5e1' }}
            />
          </div>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '6px' }}>
          <div>
            <label style={{ fontSize: '10px', fontWeight: 700, color: '#64748b' }}>लिंग</label>
            <select
              value={formData.gender}
              onChange={(e) => setFormData({ ...formData, gender: e.target.value })}
              style={{ width: '100%', padding: '4px 6px', fontSize: '11px', borderRadius: '4px', border: '1px solid #cbd5e1', background: '#fff' }}
            >
              <option value="M">पुरुष (Male)</option>
              <option value="F">महिला (Female)</option>
              <option value="T">अन्य (Other)</option>
            </select>
          </div>
          <div>
            <label style={{ fontSize: '10px', fontWeight: 700, color: '#64748b' }}>पसंदीदा बर्थ</label>
            <select
              value={formData.berth_preference}
              onChange={(e) => setFormData({ ...formData, berth_preference: e.target.value })}
              style={{ width: '100%', padding: '4px 6px', fontSize: '11px', borderRadius: '4px', border: '1px solid #cbd5e1', background: '#fff' }}
            >
              <option value="LB">लोअर बर्थ (LB)</option>
              <option value="MB">मिडिल बर्थ (MB)</option>
              <option value="UB">अपर बर्थ (UB)</option>
              <option value="SL">साइड लोअर (SL)</option>
              <option value="SU">साइड अपर (SU)</option>
            </select>
          </div>
        </div>

        <div>
          <label style={{ fontSize: '10px', fontWeight: 700, color: '#64748b' }}>मोबाइल नंबर</label>
          <input
            type="tel"
            value={formData.mobile}
            onChange={(e) => setFormData({ ...formData, mobile: e.target.value })}
            style={{ width: '100%', padding: '4px 6px', fontSize: '11px', borderRadius: '4px', border: '1px solid #cbd5e1' }}
          />
        </div>

        <div>
          <label style={{ fontSize: '10px', fontWeight: 700, color: '#64748b' }}>पता (Address)</label>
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
            padding: '6px',
            borderRadius: '4px',
            fontSize: '11px',
            fontWeight: 800,
            cursor: 'pointer',
            marginTop: '2px'
          }}
        >
          {isSaving ? '⏳ सहेजा जा रहा है...' : '💾 विवरण सहेजें (Save Profile)'}
        </button>
      </form>
    </div>
  );
};

export const MasterCopilotDrawer: React.FC<CopilotDrawerProps> = ({
  isOpen,
  onClose,
  language,
  onLanguageChange
}) => {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: 'welcome',
      role: 'assistant',
      content: language === 'ta'
        ? 'வணக்கம்! நான் உங்கள் IRCTC சாரதி AI உதவியாளர். ரயில் தேடல், நேரலை நிலை, PNR அல்லது டிக்கெட் முன்பதிவுக்கு எந்த மொழியிலும் என்னிடம் கூறலாம்.'
        : 'नमस्ते! मैं आपका IRCTC सारथी AI सहायक हूँ। आप किसी भी भाषा में बोलकर या लिखकर ट्रेन खोजने, स्थिति जांचने या पूरा टिकट इन-ऐप बुक करने में सहायता ले सकते हैं।',
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    }
  ]);
  const [inputQuery, setInputQuery] = useState('');
  const [isStreaming, setIsStreaming] = useState(false);
  const [isListening, setIsListening] = useState(false);
  const [currentStepMsg, setCurrentStepMsg] = useState('');
  const [uploadingDoc, setUploadingDoc] = useState(false);
  const [uploadedDocName, setUploadedDocName] = useState('');
  const [payingBookingId, setPayingBookingId] = useState<string | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const recognitionRef = useRef<any>(null);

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
    recognition.continuous = true;
    recognition.interimResults = true;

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
      let combinedTranscript = '';
      for (let i = 0; i < event.results.length; i++) {
        combinedTranscript += event.results[i][0].transcript + ' ';
      }
      const finalClean = combinedTranscript.trim();
      if (finalClean) {
        setInputQuery(finalClean);
      }
      // CRITICAL FIX: Do NOT auto-send! Let text remain in inputQuery for user review until Send button is clicked!
    };

    recognitionRef.current = recognition;
    try {
      recognition.start();
      setIsListening(true);
    } catch (err) {
      console.warn('Speech start error', err);
    }
  };

  const handleSendMessage = async (queryText?: string) => {
    // If voice recognition is currently listening, stop it on send
    if (recognitionRef.current) {
      try {
        recognitionRef.current.stop();
      } catch (e) {}
    }
    setIsListening(false);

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

      // Immediate state sync if profile details were extracted/updated by agent
      if (resData.card_type === 'INLINE_PROFILE_CARD' && resData.card_data) {
        try {
          localStorage.setItem('irctc_user_profile', JSON.stringify(resData.card_data));
          window.dispatchEvent(new CustomEvent('PROFILE_UPDATED', { detail: resData.card_data }));
        } catch {}
      }

      // Note: Only background autofill is dispatched; NO page navigation or modal popups over chat
      if (resData.ui_actions && Array.isArray(resData.ui_actions)) {
        window.dispatchEvent(new CustomEvent('COPILOT_UI_ACTIONS', { detail: resData.ui_actions }));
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

  // Inline Document Upload Handler
  const handleInlineFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    setUploadingDoc(true);
    const formData = new FormData();
    formData.append('file', file);
    formData.append('document_type', 'CONCESSION_PROOF');
    formData.append('passenger_name', 'Passenger');

    try {
      const res = await fetch('http://127.0.0.1:8000/api/upload/document', {
        method: 'POST',
        body: formData
      });
      if (res.ok) {
        const data = await res.json();
        setUploadedDocName(data.filename || file.name);
        setUploadingDoc(false);
        // Inform the AI copilot that document is attached
        handleSendMessage('मैंने रियायत प्रमाण पत्र अपलोड कर दिया है। कृपया टिकट तैयार करें।');
      } else {
        alert('दस्तावेज़ अपलोड विफल रहा। कृपया पुनः प्रयास करें।');
        setUploadingDoc(false);
      }
    } catch (err) {
      console.error(err);
      alert('अपलोड त्रुटि।');
      setUploadingDoc(false);
    }
  };

  // Inline Razorpay In-App Payment Handler
  const handleInlineRazorpayPay = async (cardData: any, msgId: string) => {
    setPayingBookingId(cardData.booking_id);

    try {
      // 1. Create order on backend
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

      if (!orderRes.ok) {
        throw new Error('Order creation failed');
      }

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

        if (!verifyRes.ok) {
          throw new Error('Payment verification failed');
        }

        const verifyData = await verifyRes.json();
        setPayingBookingId(null);

        // Update the message inline to confirmed booking card!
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
        // Fallback test mode
        await executeVerification('pay_TEST_' + Date.now(), 'demo_signature_ok');
      }
    } catch (err: any) {
      setPayingBookingId(null);
      alert(err.message || 'Payment initiation failed.');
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
            <div style={{ fontSize: '11px', color: '#93c5fd', fontWeight: 600 }}>
              Autonomous 8-Agent Swarm (In-Chat Booking)
            </div>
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
          onClick={() => handleSendMessage(language === 'ta' ? 'மும்பையிலிருந்து சென்னை செல்ல வேண்டும்' : 'मुंबई से दिल्ली की ट्रेनें')}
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
          onClick={() => handleSendMessage('PNR 4522988041')}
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
        <button
          onClick={() => handleSendMessage('मुझे अपनी डिटेल्स अपडेट करनी है')}
          style={{ background: '#eff6ff', border: '1px solid #93c5fd', padding: '4px 8px', borderRadius: '12px', cursor: 'pointer', fontWeight: 700, color: '#1e40af' }}
        >
          👤 प्रोफ़ाइल / विवरण बदलें
        </button>
      </div>

      {/* Chat Messages Area */}
      <div className="copilot-chat-area">
        {messages.map((m) => (
          <div key={m.id} className={`chat-bubble ${m.role === 'user' ? 'chat-user' : 'chat-agent'}`}>
            <div style={{ lineHeight: '1.45', whiteSpace: 'pre-wrap' }}>{m.content}</div>

            {/* 1. INLINE TRAIN SELECTION CARD */}
            {(m.cardType === 'INLINE_TRAIN_SELECTION' || m.cardType === 'TRAIN_SEARCH_RESULTS') && m.cardData && (
              <div style={{ marginTop: '10px', background: '#ffffff', borderRadius: '8px', padding: '10px', border: '1px solid #cbd5e1', color: '#1e293b' }}>
                <div style={{ fontSize: '11px', color: '#64748b', fontWeight: 700, marginBottom: '6px' }}>
                  उपलब्ध ट्रेनें ({m.cardData.source_station} ➔ {m.cardData.destination_station}):
                </div>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
                  {(m.cardData.trains || []).slice(0, 3).map((t: any, tIdx: number) => (
                    <div key={tIdx} style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', background: '#f8fafc', padding: '6px 10px', borderRadius: '6px', border: '1px solid #e2e8f0', fontSize: '12px' }}>
                      <div>
                        <strong>#{t.train_number}</strong> {t.train_name}
                        <div style={{ fontSize: '10px', color: '#64748b' }}>
                          ⏰ {t.departure_time} ➔ {t.arrival_time} ({t.duration})
                        </div>
                      </div>
                      <button
                        onClick={() => handleSendMessage(`ट्रेन #${t.train_number} (${t.train_name}) बुक करें`)}
                        style={{ background: '#213d77', color: '#fff', border: 'none', padding: '4px 10px', borderRadius: '4px', fontSize: '11px', fontWeight: 700, cursor: 'pointer' }}
                      >
                        चुनें ➔
                      </button>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* 2. INLINE CONCESSION / DOCUMENT DROP CARD */}
            {(m.cardType === 'INLINE_DOCUMENT_DROP' || m.cardType === 'DOCUMENT_DROP_REQUEST') && (
              <div style={{ marginTop: '10px', background: '#f0fdf4', borderRadius: '8px', padding: '12px', border: '1.5px dashed #22c55e', color: '#166534' }}>
                <div style={{ fontSize: '12px', fontWeight: 800, marginBottom: '4px' }}>
                  📎 रियायत प्रमाण पत्र / आधार कार्ड अपलोड (In-Chat Drop Tool)
                </div>
                <div style={{ fontSize: '11px', color: '#15803d', marginBottom: '8px' }}>
                  वरिष्ठ नागरिक या दिव्यांगजन छूट के लिए अपना दस्तावेज़ चुनें (PDF, JPG, PNG):
                </div>

                {uploadedDocName ? (
                  <div style={{ background: '#dcfce7', padding: '6px 10px', borderRadius: '4px', fontSize: '11px', fontWeight: 700, color: '#15803d' }}>
                    ✅ दस्तावेज़ संलग्न: {uploadedDocName}
                  </div>
                ) : (
                  <label style={{ display: 'inline-block', background: '#16a34a', color: '#fff', padding: '6px 14px', borderRadius: '6px', fontSize: '12px', fontWeight: 700, cursor: 'pointer' }}>
                    {uploadingDoc ? '⏳ अपलोड हो रहा है...' : '📁 दस्तावेज़ चुनें व जोड़ें'}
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
                  <div style={{ fontSize: '13px', fontWeight: 800, color: '#213d77' }}>
                    🎫 आरक्षण सारांश (Booking Ready)
                  </div>
                  <div style={{ fontSize: '11px', fontWeight: 700, background: '#fef3c7', color: '#b45309', padding: '2px 6px', borderRadius: '4px' }}>
                    {m.cardData.travel_class || '3A'} | {m.cardData.quota || 'GN'}
                  </div>
                </div>

                <div style={{ fontSize: '11px', color: '#475569', display: 'flex', flexDirection: 'column', gap: '3px', marginBottom: '8px' }}>
                  <div><strong>ट्रेन:</strong> #{m.cardData.train_number} - {m.cardData.train_name}</div>
                  <div><strong>मार्ग:</strong> {m.cardData.source} ➔ {m.cardData.destination}</div>
                  <div><strong>यात्रा तिथि:</strong> {m.cardData.journey_date}</div>
                  <div>
                    <strong>यात्री:</strong>{' '}
                    {m.cardData.passengers?.map((p: any) => `${p.name} (${p.age}/${p.gender}, ${p.berth_preference || 'LB'})`).join(', ')}
                  </div>
                  <div style={{ fontSize: '14px', fontWeight: 900, color: '#047857', marginTop: '4px' }}>
                    कुल किराया: ₹{m.cardData.total_fare}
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
                  {payingBookingId === m.cardData.booking_id ? '⏳ भुगतान सत्यापित हो रहा है...' : `💳 ₹${m.cardData.total_fare} का भुगतान करें (Razorpay In-App)`}
                </button>
              </div>
            )}

            {/* 4. INLINE BOOKING CONFIRMED CARD */}
            {m.cardType === 'INLINE_BOOKING_CONFIRMED' && m.cardData && (
              <div style={{ marginTop: '10px', background: '#ecfdf5', borderRadius: '8px', padding: '12px', border: '1.5px solid #10b981', color: '#065f46' }}>
                <div style={{ fontSize: '13px', fontWeight: 900, marginBottom: '6px' }}>
                  ✅ टिकट सफलतापूर्वक बुक हो गया! (Booking Confirmed)
                </div>
                <div style={{ fontSize: '11px', display: 'flex', flexDirection: 'column', gap: '3px', marginBottom: '10px' }}>
                  <div><strong>10-अंकीय PNR:</strong> <span style={{ letterSpacing: '1px', fontWeight: 900, color: '#047857' }}>{m.cardData.pnr_number}</span></div>
                  <div><strong>कोच / बर्थ:</strong> {m.cardData.coach}-{m.cardData.berth}</div>
                  <div><strong>ट्रेन:</strong> #{m.cardData.train_number} ({m.cardData.source} ➔ {m.cardData.destination})</div>
                  <div><strong>स्थिति:</strong> CNF / CONFIRMED (PAID)</div>
                </div>

                <Link
                  href={`/bookings/${m.cardData.pnr_number}`}
                  style={{
                    display: 'block',
                    textAlign: 'center',
                    background: '#213d77',
                    color: '#ffffff',
                    padding: '7px 12px',
                    borderRadius: '6px',
                    fontSize: '11px',
                    fontWeight: 800,
                    textDecoration: 'none'
                  }}
                >
                  📄 आधिकारिक ई-टिकट (ERS) देखें व प्रिंट करें ➔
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
                      content: `✅ आपकी प्रोफ़ाइल सफलतापूर्वक सुरक्षित कर ली गई है (${savedData.full_name}, ${savedData.age} वर्ष, ${savedData.berth_preference || 'LB'} बर्थ)।`,
                      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
                    }
                  ]);
                }}
              />
            )}

            {/* 6. AWAITING PASSENGERS ACTION BAR */}
            {m.cardType === 'AWAITING_PASSENGERS_PROMPT' && m.cardData && (
              <div style={{ marginTop: '10px', background: '#f8fafc', borderRadius: '8px', padding: '10px', border: '1px solid #cbd5e1' }}>
                <div style={{ fontSize: '11px', color: '#475569', marginBottom: '8px', fontWeight: 700 }}>
                  ⚡ त्वरित विकल्प (Quick Actions):
                </div>
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px' }}>
                  <button
                    onClick={() => handleSendMessage('हाँ, मेरे लिए बुक करो')}
                    style={{
                      background: '#213d77',
                      color: '#ffffff',
                      border: 'none',
                      padding: '6px 12px',
                      borderRadius: '4px',
                      fontSize: '11px',
                      fontWeight: 700,
                      cursor: 'pointer'
                    }}
                  >
                    👤 मेरे लिए बुक करें (Use My Profile)
                  </button>
                  <button
                    onClick={() => handleSendMessage('मुझे अपनी डिटेल्स अपडेट करनी है')}
                    style={{
                      background: '#ffffff',
                      color: '#213d77',
                      border: '1px solid #213d77',
                      padding: '6px 12px',
                      borderRadius: '4px',
                      fontSize: '11px',
                      fontWeight: 700,
                      cursor: 'pointer'
                    }}
                  >
                    ✏️ प्रोफ़ाइल विवरण बदलें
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
          placeholder={language === 'ta' ? 'ரயில், PNR, அல்லது பயணியின் பெயர்...' : 'ट्रेन, PNR, या यात्री विवरण (उदा. राहुल, २८)...'}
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
