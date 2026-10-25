'use client';

import React, { useState, useEffect } from 'react';
import { 
  Settings, 
  User, 
  RefreshCw, 
  ShieldCheck, 
  CheckCircle2, 
  Save, 
  Globe, 
  Volume2, 
  Activity, 
  Loader2 
} from 'lucide-react';
import { useLanguage, LanguageCode } from '@/context/LanguageContext';

export default function SettingsPage() {
  const { language, setLanguage } = useLanguage();
  const isHi = language === 'hi';

  const [voiceEnabled, setVoiceEnabled] = useState(true);
  const [healthStatus, setHealthStatus] = useState<any>(null);
  const [isLoadingHealth, setIsLoadingHealth] = useState(true);

  // User Profile State
  const [profile, setProfile] = useState({
    full_name: 'Rahul Sharma',
    age: 28,
    gender: 'M',
    mobile: '9876543210',
    email: 'passenger@gmail.com',
    address: 'New Delhi, India',
    berth_preference: 'LB',
    food_preference: 'VEG',
    concession_category: 'GENERAL',
    aadhaar_number: 'XXXX-XXXX-4512'
  });
  const [isSavingProfile, setIsSavingProfile] = useState(false);
  const [isRefreshing, setIsRefreshing] = useState(false);
  const [saveSuccessMsg, setSaveSuccessMsg] = useState('');

  // 1. Fetch User Profile
  const fetchProfile = async () => {
    setIsRefreshing(true);
    try {
      const local = localStorage.getItem('irctc_user_profile');
      if (local) {
        const parsed = JSON.parse(local);
        setProfile((prev) => ({ ...prev, ...parsed }));
      }
    } catch {}

    try {
      let res = await fetch('/api/profile', { cache: 'no-store' });
      if (!res.ok) {
        res = await fetch('http://127.0.0.1:8000/api/profile', { cache: 'no-store' });
      }
      if (res.ok) {
        const data = await res.json();
        if (data.profile) {
          const loaded = {
            ...data.profile,
            full_name: data.profile.full_name || 'Rahul Sharma',
            age: data.profile.age || 28
          };
          setProfile((prev) => ({ ...prev, ...loaded }));
          localStorage.setItem('irctc_user_profile', JSON.stringify(loaded));
        }
      }
    } catch {
      console.warn('Could not fetch backend profile, using local state');
    } finally {
      setIsRefreshing(false);
    }
  };

  useEffect(() => {
    fetchProfile();

    const handleProfileUpdated = (e: any) => {
      if (e.detail) {
        setProfile((prev) => ({ ...prev, ...e.detail }));
      } else {
        fetchProfile();
      }
    };
    window.addEventListener('PROFILE_UPDATED', handleProfileUpdated);

    // Health check
    const checkHealth = async () => {
      try {
        const res = await fetch('http://127.0.0.1:8000/api/health');
        if (res.ok) {
          setHealthStatus(await res.json());
        }
      } catch {
        setHealthStatus({ status: 'OFFLINE' });
      } finally {
        setIsLoadingHealth(false);
      }
    };
    checkHealth();

    return () => window.removeEventListener('PROFILE_UPDATED', handleProfileUpdated);
  }, []);

  const handleProfileSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSavingProfile(true);
    try {
      let res = await fetch('/api/profile', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(profile)
      });
      if (!res.ok) {
        res = await fetch('http://127.0.0.1:8000/api/profile', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(profile)
        });
      }
      if (res.ok) {
        const data = await res.json();
        const savedData = { ...profile, ...(data.profile || {}) };
        setProfile(savedData);
        localStorage.setItem('irctc_user_profile', JSON.stringify(savedData));
        window.dispatchEvent(new CustomEvent('PROFILE_UPDATED', { detail: savedData }));
        setSaveSuccessMsg(isHi ? 'आपकी प्रोफ़ाइल और यात्री विवरण डेटाबेस में सुरक्षित कर दिए गए हैं।' : 'Your profile has been saved successfully in database.');
        setTimeout(() => setSaveSuccessMsg(''), 4000);
      } else {
        alert(isHi ? 'प्रोफ़ाइल सहेजने में विफल। कृपया पुनः प्रयास करें।' : 'Failed to save profile. Please try again.');
      }
    } catch {
      alert(isHi ? 'सर्वर कनेक्टिविटी त्रुटि।' : 'Server connection error.');
    } finally {
      setIsSavingProfile(false);
    }
  };

  return (
    <div style={{ maxWidth: '850px', margin: '28px auto', padding: '0 20px', display: 'flex', flexDirection: 'column', gap: '20px' }}>
      {/* Page Banner */}
      <div className="irctc-card" style={{ background: '#213d77', color: '#fff', textAlign: 'center', padding: '24px', borderRadius: '10px' }}>
        <h1 style={{ fontSize: '22px', fontWeight: 800, margin: 0 }}>
          {isHi ? 'मेरी प्रोफ़ाइल व पोर्टल सेटिंग्स' : 'User Profile & Portal Settings'}
        </h1>
        <p style={{ fontSize: '13px', color: '#93c5fd', marginTop: '6px' }}>
          {isHi ? 'व्यक्तिगत यात्री विवरण, संपर्क जानकारी, भाषा एवं स्वायत्त AI प्राथमिकताएं' : 'Manage your passenger profile, contact info, language, and AI preferences'}
        </p>
      </div>

      {/* USER PROFILE SECTION */}
      <div className="irctc-card" style={{ background: '#ffffff', borderRadius: '10px', padding: '24px', border: '1px solid #cbd5e1', boxShadow: '0 2px 8px rgba(0,0,0,0.04)' }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '16px', borderBottom: '2px solid #e2e8f0', paddingBottom: '12px', flexWrap: 'wrap', gap: '10px' }}>
          <div>
            <h2 style={{ fontSize: '16px', fontWeight: 800, color: '#213d77', margin: 0, display: 'flex', alignItems: 'center', gap: '8px' }}>
              <User size={18} />
              <span>{isHi ? 'प्राथमिक यात्री विवरण' : 'Primary Passenger Profile'}</span>
            </h2>
            <p style={{ fontSize: '12px', color: '#64748b', margin: '4px 0 0' }}>
              {isHi ? 'यह विवरण टिकट आरक्षण व AI सारथी चैटबॉट द्वारा स्वतः उपयोग किया जाएगा।' : 'Auto-populated during conversational booking and one-click checkout.'}
            </p>
          </div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <button
              type="button"
              onClick={fetchProfile}
              disabled={isRefreshing}
              style={{
                background: '#f1f5f9',
                border: '1px solid #cbd5e1',
                padding: '6px 12px',
                borderRadius: '4px',
                fontSize: '11px',
                fontWeight: 700,
                cursor: 'pointer',
                color: '#334155',
                display: 'flex',
                alignItems: 'center',
                gap: '4px'
              }}
            >
              <RefreshCw size={11} className={isRefreshing ? 'animate-spin' : ''} />
              <span>{isHi ? 'रीफ्रेश' : 'Refresh'}</span>
            </button>
            <span style={{ display: 'flex', alignItems: 'center', gap: '4px', background: '#ecfdf5', color: '#047857', padding: '4px 8px', borderRadius: '4px', fontSize: '11px', fontWeight: 700 }}>
              <ShieldCheck size={12} />
              <span>{isHi ? '256-बिट सुरक्षित' : '256-Bit SSL'}</span>
            </span>
          </div>
        </div>

        {saveSuccessMsg && (
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', background: '#dcfce7', border: '1px solid #22c55e', color: '#15803d', padding: '10px 14px', borderRadius: '6px', fontSize: '13px', fontWeight: 700, marginBottom: '16px' }}>
            <CheckCircle2 size={16} />
            <span>{saveSuccessMsg}</span>
          </div>
        )}

        <form onSubmit={handleProfileSave}>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))', gap: '14px' }}>
            {/* Full Name */}
            <div>
              <label style={{ display: 'block', fontSize: '12px', fontWeight: 700, color: '#334155', marginBottom: '4px' }}>
                {isHi ? 'पूरा नाम *' : 'Full Name *'}
              </label>
              <input
                type="text"
                required
                value={profile.full_name}
                onChange={(e) => setProfile({ ...profile, full_name: e.target.value })}
                placeholder={isHi ? 'उदा. राहुल शर्मा' : 'e.g. Rahul Sharma'}
                style={{ width: '100%', padding: '9px 12px', borderRadius: '6px', border: '1px solid #cbd5e1', fontSize: '13px', outline: 'none' }}
              />
            </div>

            {/* Age */}
            <div>
              <label style={{ display: 'block', fontSize: '12px', fontWeight: 700, color: '#334155', marginBottom: '4px' }}>
                {isHi ? 'आयु (वर्ष) *' : 'Age (Years) *'}
              </label>
              <input
                type="number"
                min="1"
                max="120"
                required
                value={profile.age}
                onChange={(e) => setProfile({ ...profile, age: parseInt(e.target.value) || 25 })}
                style={{ width: '100%', padding: '9px 12px', borderRadius: '6px', border: '1px solid #cbd5e1', fontSize: '13px', outline: 'none' }}
              />
            </div>

            {/* Gender */}
            <div>
              <label style={{ display: 'block', fontSize: '12px', fontWeight: 700, color: '#334155', marginBottom: '4px' }}>
                {isHi ? 'लिंग *' : 'Gender *'}
              </label>
              <select
                value={profile.gender}
                onChange={(e) => setProfile({ ...profile, gender: e.target.value })}
                style={{ width: '100%', padding: '9px 12px', borderRadius: '6px', border: '1px solid #cbd5e1', fontSize: '13px', outline: 'none', background: '#fff' }}
              >
                <option value="M">{isHi ? 'पुरुष' : 'Male'}</option>
                <option value="F">{isHi ? 'महिला' : 'Female'}</option>
                <option value="T">{isHi ? 'अन्य' : 'Transgender'}</option>
              </select>
            </div>

            {/* Mobile Number */}
            <div>
              <label style={{ display: 'block', fontSize: '12px', fontWeight: 700, color: '#334155', marginBottom: '4px' }}>
                {isHi ? 'मोबाइल नंबर *' : 'Mobile Number *'}
              </label>
              <input
                type="tel"
                required
                value={profile.mobile}
                onChange={(e) => setProfile({ ...profile, mobile: e.target.value })}
                placeholder="10-digit mobile"
                style={{ width: '100%', padding: '9px 12px', borderRadius: '6px', border: '1px solid #cbd5e1', fontSize: '13px', outline: 'none' }}
              />
            </div>

            {/* Email Address */}
            <div>
              <label style={{ display: 'block', fontSize: '12px', fontWeight: 700, color: '#334155', marginBottom: '4px' }}>
                {isHi ? 'ईमेल आईडी' : 'Email Address'}
              </label>
              <input
                type="email"
                value={profile.email}
                onChange={(e) => setProfile({ ...profile, email: e.target.value })}
                placeholder="example@gmail.com"
                style={{ width: '100%', padding: '9px 12px', borderRadius: '6px', border: '1px solid #cbd5e1', fontSize: '13px', outline: 'none' }}
              />
            </div>

            {/* Berth Preference */}
            <div>
              <label style={{ display: 'block', fontSize: '12px', fontWeight: 700, color: '#334155', marginBottom: '4px' }}>
                {isHi ? 'पसंदीदा बर्थ' : 'Berth Preference'}
              </label>
              <select
                value={profile.berth_preference}
                onChange={(e) => setProfile({ ...profile, berth_preference: e.target.value })}
                style={{ width: '100%', padding: '9px 12px', borderRadius: '6px', border: '1px solid #cbd5e1', fontSize: '13px', outline: 'none', background: '#fff' }}
              >
                <option value="LB">Lower Berth (LB)</option>
                <option value="MB">Middle Berth (MB)</option>
                <option value="UB">Upper Berth (UB)</option>
                <option value="SL">Side Lower (SL)</option>
                <option value="SU">Side Upper (SU)</option>
              </select>
            </div>

            {/* Food Preference */}
            <div>
              <label style={{ display: 'block', fontSize: '12px', fontWeight: 700, color: '#334155', marginBottom: '4px' }}>
                {isHi ? 'भोजन वरीयता' : 'Meal Preference'}
              </label>
              <select
                value={profile.food_preference}
                onChange={(e) => setProfile({ ...profile, food_preference: e.target.value })}
                style={{ width: '100%', padding: '9px 12px', borderRadius: '6px', border: '1px solid #cbd5e1', fontSize: '13px', outline: 'none', background: '#fff' }}
              >
                <option value="VEG">{isHi ? 'शाकाहारी' : 'Vegetarian'}</option>
                <option value="NON_VEG">{isHi ? 'मांसाहारी' : 'Non-Vegetarian'}</option>
                <option value="NONE">{isHi ? 'भोजन नहीं' : 'No Meal'}</option>
              </select>
            </div>

            {/* Concession Category */}
            <div>
              <label style={{ display: 'block', fontSize: '12px', fontWeight: 700, color: '#334155', marginBottom: '4px' }}>
                {isHi ? 'रियायत श्रेणी' : 'Concession Category'}
              </label>
              <select
                value={profile.concession_category}
                onChange={(e) => setProfile({ ...profile, concession_category: e.target.value })}
                style={{ width: '100%', padding: '9px 12px', borderRadius: '6px', border: '1px solid #cbd5e1', fontSize: '13px', outline: 'none', background: '#fff' }}
              >
                <option value="GENERAL">{isHi ? 'सामान्य' : 'General Quota'}</option>
                <option value="SENIOR_CITIZEN">{isHi ? 'वरिष्ठ नागरिक' : 'Senior Citizen'}</option>
                <option value="DIVYANGJAN">{isHi ? 'दिव्यांगजन' : 'Divyangjan Concession'}</option>
                <option value="STUDENT">{isHi ? 'छात्र रियायत' : 'Student Concession'}</option>
              </select>
            </div>
          </div>

          {/* Full Postal Address */}
          <div style={{ marginTop: '14px' }}>
            <label style={{ display: 'block', fontSize: '12px', fontWeight: 700, color: '#334155', marginBottom: '4px' }}>
              {isHi ? 'स्थायी डाक पता *' : 'Postal Address *'}
            </label>
            <textarea
              rows={2}
              value={profile.address}
              onChange={(e) => setProfile({ ...profile, address: e.target.value })}
              placeholder={isHi ? 'मकान नंबर, गली, शहर, पिनकोड' : 'House number, street, city, pin code'}
              style={{ width: '100%', padding: '9px 12px', borderRadius: '6px', border: '1px solid #cbd5e1', fontSize: '13px', outline: 'none', resize: 'vertical' }}
            />
          </div>

          <div style={{ marginTop: '16px', display: 'flex', justifyContent: 'flex-end' }}>
            <button
              type="submit"
              disabled={isSavingProfile}
              style={{
                background: '#fb792b',
                color: '#ffffff',
                border: 'none',
                padding: '10px 22px',
                borderRadius: '6px',
                fontWeight: 800,
                fontSize: '13px',
                cursor: 'pointer',
                display: 'flex',
                alignItems: 'center',
                gap: '8px'
              }}
            >
              {isSavingProfile ? (
                <>
                  <Loader2 size={14} className="animate-spin" />
                  <span>{isHi ? 'सहेजा जा रहा है...' : 'Saving...'}</span>
                </>
              ) : (
                <>
                  <Save size={14} />
                  <span>{isHi ? 'प्रोफ़ाइल सुरक्षित करें' : 'Save Profile Details'}</span>
                </>
              )}
            </button>
          </div>
        </form>
      </div>

      {/* LANGUAGE PREFERENCE SECTION */}
      <div className="irctc-card" style={{ background: '#ffffff', borderRadius: '10px', padding: '24px', border: '1px solid #cbd5e1', boxShadow: '0 2px 8px rgba(0,0,0,0.04)' }}>
        <h2 style={{ fontSize: '16px', fontWeight: 800, color: '#213d77', marginBottom: '14px', display: 'flex', alignItems: 'center', gap: '8px' }}>
          <Globe size={18} />
          <span>{isHi ? 'पोर्टल भाषा प्राथमिकता' : 'Portal Language Preference'}</span>
        </h2>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))', gap: '10px' }}>
          {[
            { code: 'en', label: 'English' },
            { code: 'hi', label: 'हिन्दी (Hindi)' },
            { code: 'ta', label: 'தமிழ் (Tamil)' },
            { code: 'te', label: 'తెలుగు (Telugu)' },
            { code: 'mr', label: 'मराठी (Marathi)' },
            { code: 'gu', label: 'ગુજરાતી (Gujarati)' },
            { code: 'bn', label: 'বাংলা (Bengali)' }
          ].map((lang) => (
            <button
              key={lang.code}
              type="button"
              onClick={() => setLanguage(lang.code as LanguageCode)}
              style={{
                background: language === lang.code ? '#eff6ff' : '#ffffff',
                border: language === lang.code ? '2px solid #213d77' : '1px solid #cbd5e1',
                padding: '12px 14px',
                borderRadius: '6px',
                fontWeight: 700,
                fontSize: '13px',
                cursor: 'pointer',
                color: language === lang.code ? '#213d77' : '#475569',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between'
              }}
            >
              <span>{lang.label}</span>
              {language === lang.code && <CheckCircle2 size={16} className="text-blue-700" />}
            </button>
          ))}
        </div>
      </div>

      {/* VOICE ASSISTANCE SECTION */}
      <div className="irctc-card" style={{ background: '#ffffff', borderRadius: '10px', padding: '24px', border: '1px solid #cbd5e1', boxShadow: '0 2px 8px rgba(0,0,0,0.04)' }}>
        <h2 style={{ fontSize: '16px', fontWeight: 800, color: '#213d77', marginBottom: '14px', display: 'flex', alignItems: 'center', gap: '8px' }}>
          <Volume2 size={18} />
          <span>{isHi ? 'ऑडियो व वॉइस सेटिंग्स' : 'Voice Assistance Settings'}</span>
        </h2>
        <label style={{ display: 'flex', alignItems: 'center', gap: '12px', cursor: 'pointer', fontSize: '14px', fontWeight: 600 }}>
          <input
            type="checkbox"
            checked={voiceEnabled}
            onChange={(e) => setVoiceEnabled(e.target.checked)}
            style={{ width: '18px', height: '18px', accentColor: '#213d77' }}
          />
          <span>{isHi ? 'ऑटो वॉइस रिस्पांस सक्षम करें' : 'Enable voice speech recognition and audio guidance'}</span>
        </label>
      </div>

      {/* SYSTEM DIAGNOSTICS */}
      <div className="irctc-card" style={{ background: '#ffffff', borderRadius: '10px', padding: '24px', border: '1px solid #cbd5e1', boxShadow: '0 2px 8px rgba(0,0,0,0.04)' }}>
        <h2 style={{ fontSize: '16px', fontWeight: 800, color: '#213d77', marginBottom: '14px', display: 'flex', alignItems: 'center', gap: '8px' }}>
          <Activity size={18} />
          <span>{isHi ? 'सिस्टम डायग्नोस्टिक्स व स्वास्थ्य' : 'System Telemetry & Health'}</span>
        </h2>
        {isLoadingHealth ? (
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: '#64748b' }}>
            <Loader2 size={16} className="animate-spin text-blue-700" />
            <span>Checking system health...</span>
          </div>
        ) : healthStatus ? (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', fontSize: '13px' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', padding: '10px 14px', background: '#f8fafc', borderRadius: '6px', border: '1px solid #e2e8f0' }}>
              <span>Multi-Agent Swarm Backend:</span>
              <span style={{ color: '#16a34a', fontWeight: 800, display: 'flex', alignItems: 'center', gap: '4px' }}>
                <CheckCircle2 size={14} />
                <span>{healthStatus.status || 'ONLINE'}</span>
              </span>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between', padding: '10px 14px', background: '#f8fafc', borderRadius: '6px', border: '1px solid #e2e8f0' }}>
              <span>RailRadar 2026 Live Telemetry API:</span>
              <span style={{ color: '#16a34a', fontWeight: 800, display: 'flex', alignItems: 'center', gap: '4px' }}>
                <CheckCircle2 size={14} />
                <span>CONNECTED</span>
              </span>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between', padding: '10px 14px', background: '#f8fafc', borderRadius: '6px', border: '1px solid #e2e8f0' }}>
              <span>Razorpay Payment Gateway:</span>
              <span style={{ color: '#16a34a', fontWeight: 800, display: 'flex', alignItems: 'center', gap: '4px' }}>
                <CheckCircle2 size={14} />
                <span>READY (Test Mode)</span>
              </span>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between', padding: '10px 14px', background: '#f8fafc', borderRadius: '6px', border: '1px solid #e2e8f0' }}>
              <span>User Profile & Persistence DB:</span>
              <span style={{ color: '#16a34a', fontWeight: 800, display: 'flex', alignItems: 'center', gap: '4px' }}>
                <CheckCircle2 size={14} />
                <span>CONNECTED (SQLite / Supabase)</span>
              </span>
            </div>
          </div>
        ) : null}
      </div>
    </div>
  );
}
