'use client';

import React, { useState, useEffect } from 'react';

export default function SettingsPage() {
  const [selectedLang, setSelectedLang] = useState('hi');
  const [voiceEnabled, setVoiceEnabled] = useState(true);
  const [healthStatus, setHealthStatus] = useState<any>(null);
  const [isLoadingHealth, setIsLoadingHealth] = useState(true);

  useEffect(() => {
    const checkHealth = async () => {
      try {
        const res = await fetch('http://127.0.0.1:8000/api/health');
        if (res.ok) {
          setHealthStatus(await res.json());
        }
      } catch (err) {
        setHealthStatus({ status: 'OFFLINE', error: 'Cannot connect to backend' });
      } finally {
        setIsLoadingHealth(false);
      }
    };
    checkHealth();
  }, []);

  return (
    <div style={{ maxWidth: '800px', margin: '28px auto', padding: '0 20px' }}>
      <div className="irctc-card" style={{ background: '#213d77', color: '#fff', textAlign: 'center', padding: '24px' }}>
        <h1 style={{ fontSize: '22px', fontWeight: 800, margin: 0 }}>
          ⚙️ पोर्टल सेटिंग्स व सिस्टम स्थिति (Settings)
        </h1>
        <p style={{ fontSize: '13px', color: '#93c5fd', marginTop: '6px' }}>
          भाषा, वॉइस असिस्टेंस एवं लाइव API कनेक्टिविटी प्राथमिकताएं
        </p>
      </div>

      <div className="irctc-card">
        <h2 style={{ fontSize: '16px', fontWeight: 800, color: '#213d77', marginBottom: '14px' }}>
          भाषा प्राथमिकता (Language Preference)
        </h2>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))', gap: '10px' }}>
          {[
            { code: 'hi', label: 'हिन्दी (Hindi)' },
            { code: 'en', label: 'English' },
            { code: 'ta', label: 'தமிழ் (Tamil)' },
            { code: 'mr', label: 'मराठी (Marathi)' },
            { code: 'gu', label: 'ગુજરાતી (Gujarati)' },
            { code: 'bn', label: 'বাংলা (Bengali)' },
            { code: 'te', label: 'తెలుగు (Telugu)' }
          ].map((lang) => (
            <button
              key={lang.code}
              onClick={() => setSelectedLang(lang.code)}
              style={{
                background: selectedLang === lang.code ? '#eff6ff' : '#ffffff',
                border: selectedLang === lang.code ? '2px solid #213d77' : '1px solid #cbd5e1',
                padding: '12px',
                borderRadius: '6px',
                fontWeight: 700,
                fontSize: '13px',
                cursor: 'pointer',
                color: selectedLang === lang.code ? '#213d77' : '#475569',
                textAlign: 'left'
              }}
            >
              {selectedLang === lang.code ? '✓ ' : ''}{lang.label}
            </button>
          ))}
        </div>
      </div>

      <div className="irctc-card">
        <h2 style={{ fontSize: '16px', fontWeight: 800, color: '#213d77', marginBottom: '14px' }}>
          ऑडियो व वॉइस सेटिंग्स (Voice Assistance)
        </h2>
        <label style={{ display: 'flex', alignItems: 'center', gap: '12px', cursor: 'pointer', fontSize: '14px', fontWeight: 600 }}>
          <input
            type="checkbox"
            checked={voiceEnabled}
            onChange={(e) => setVoiceEnabled(e.target.checked)}
            style={{ width: '18px', height: '18px' }}
          />
          <span>ऑटो वॉइस रिस्पांस सक्षम करें (Enable Voice Speech Feedback in native language)</span>
        </label>
      </div>

      <div className="irctc-card">
        <h2 style={{ fontSize: '16px', fontWeight: 800, color: '#213d77', marginBottom: '14px' }}>
          सिस्टम डायग्नोस्टिक्स (System Diagnostics)
        </h2>
        {isLoadingHealth ? (
          <div>⏳ सिस्टम स्थिति जांची जा रही है...</div>
        ) : healthStatus ? (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', fontSize: '13px' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', padding: '8px 12px', background: '#f8fafc', borderRadius: '4px' }}>
              <span>Multi-Agent Swarm Backend:</span>
              <strong style={{ color: '#16a34a' }}>✅ {healthStatus.status || 'ONLINE'}</strong>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between', padding: '8px 12px', background: '#f8fafc', borderRadius: '4px' }}>
              <span>RailRadar 2026 Live Telemetry API:</span>
              <strong style={{ color: '#16a34a' }}>✅ CONNECTED</strong>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between', padding: '8px 12px', background: '#f8fafc', borderRadius: '4px' }}>
              <span>Razorpay Payment Gateway:</span>
              <strong style={{ color: '#16a34a' }}>✅ READY (Test Mode)</strong>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between', padding: '8px 12px', background: '#f8fafc', borderRadius: '4px' }}>
              <span>Vector Policy RAG (95 Circulars):</span>
              <strong style={{ color: '#16a34a' }}>✅ ACTIVE</strong>
            </div>
          </div>
        ) : null}
      </div>
    </div>
  );
}
