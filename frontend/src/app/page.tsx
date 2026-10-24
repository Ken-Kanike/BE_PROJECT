'use client';

import React, { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';

export default function HomePage() {
  const router = useRouter();
  const [activeTab, setActiveTab] = useState<'booking' | 'pnr' | 'chart'>('booking');

  // Form states
  const [sourceStation, setSourceStation] = useState('नई दिल्ली (NDLS)');
  const [destStation, setDestStation] = useState('मुंबई सेंट्रल (MMCT)');
  const [journeyDate, setJourneyDate] = useState('2026-10-26');
  const [travelClass, setTravelClass] = useState('ALL');
  const [quota, setQuota] = useState('GN');
  const [isDivyangjan, setIsDivyangjan] = useState(false);
  const [isFlexible, setIsFlexible] = useState(false);
  const [isBerthOnly, setIsBerthOnly] = useState(false);

  // PNR Tab state
  const [pnrInput, setPnrInput] = useState('');

  // Autonomous Copilot Autofill listener
  useEffect(() => {
    const handleAutofill = (e: CustomEvent) => {
      const f = e.detail;
      if (f.source) setSourceStation(f.source);
      if (f.destination) setDestStation(f.destination);
      if (f.date) setJourneyDate(f.date);
      if (f.travel_class) setTravelClass(f.travel_class);
      if (f.quota) setQuota(f.quota);
    };
    window.addEventListener('IRCTC_AUTOFILL_FORM' as any, handleAutofill as any);
    return () => window.removeEventListener('IRCTC_AUTOFILL_FORM' as any, handleAutofill as any);
  }, []);

  const handleSwapStations = () => {
    const temp = sourceStation;
    setSourceStation(destStation);
    setDestStation(temp);
  };

  const handleFindTrains = () => {
    const srcCode = sourceStation.includes('NDLS') ? 'NDLS' : (sourceStation.includes('MMCT') ? 'MMCT' : sourceStation);
    const dstCode = destStation.includes('MMCT') ? 'MMCT' : (destStation.includes('NDLS') ? 'NDLS' : destStation);
    router.push(`/trains?from=${encodeURIComponent(srcCode)}&to=${encodeURIComponent(dstCode)}&date=${journeyDate}&class=${travelClass}&quota=${quota}`);
  };

  const handlePNRSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!pnrInput.trim()) return;
    router.push(`/pnr?pnr=${pnrInput.trim()}`);
  };

  return (
    <div>
      {/* Beta Notice Strip (Matching Screenshot) */}
      <div style={{ background: '#f8fafc', borderBottom: '1px solid #e2e8f0', padding: '10px 24px', display: 'flex', alignItems: 'center', justifyContent: 'space-between', fontSize: '13px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          <span style={{ background: '#2563eb', color: '#fff', fontSize: '11px', fontWeight: 800, padding: '2px 8px', borderRadius: '4px' }}>
            NEW
          </span>
          <span style={{ color: '#1e40af', fontWeight: 600 }}>
            भारतीय रेल / IRCTC 2026 AI पोर्टल में आपका स्वागत है। बोलकर या टाइप कर टिकट बुक करें।
          </span>
        </div>
        <Link href="/trains" style={{ background: '#213d77', color: '#fff', padding: '6px 14px', borderRadius: '4px', fontWeight: 700, fontSize: '12px' }}>
          ➔ ट्रेन खोजें (Search Trains)
        </Link>
      </div>

      {/* HERO SECTION WITH VANDE BHARAT & 3-TAB RESERVATION CARD */}
      <section className="irctc-hero-section">
        <div className="reservation-card-container">
          {/* Card Tabs Header */}
          <div className="reservation-card-tabs">
            <button
              onClick={() => setActiveTab('booking')}
              className={`tab-btn ${activeTab === 'booking' ? 'active' : ''}`}
            >
              <span>🚆</span>
              <span>टिकट आरक्षण</span>
            </button>
            <button
              onClick={() => setActiveTab('pnr')}
              className={`tab-btn ${activeTab === 'pnr' ? 'active' : ''}`}
            >
              <span>📋</span>
              <span>पीएनआर स्थिति</span>
            </button>
            <button
              onClick={() => setActiveTab('chart')}
              className={`tab-btn ${activeTab === 'chart' ? 'active' : ''}`}
            >
              <span>📊</span>
              <span>चार्ट / वेकेंसी</span>
            </button>
          </div>

          {/* TAB 1: BOOKING RESERVATION BODY */}
          {activeTab === 'booking' && (
            <div className="reservation-card-body">
              <div className="reservation-title">
                टिकट आरक्षण (Book Train Ticket)
              </div>

              {/* From & To Station Row */}
              <div className="form-group-row">
                <input
                  type="text"
                  placeholder="से (From Station)"
                  value={sourceStation}
                  onChange={(e) => setSourceStation(e.target.value)}
                  className="station-input-box"
                />
                <button
                  type="button"
                  onClick={handleSwapStations}
                  className="swap-btn"
                  title="Swap Stations"
                >
                  ⇄
                </button>
                <input
                  type="text"
                  placeholder="तक (To Destination)"
                  value={destStation}
                  onChange={(e) => setDestStation(e.target.value)}
                  className="station-input-box"
                />
              </div>

              {/* Date & Class Row */}
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '10px', marginBottom: '14px' }}>
                <div>
                  <label style={{ display: 'block', fontSize: '11px', color: '#64748b', fontWeight: 700, marginBottom: '4px' }}>
                    यात्रा तिथि (Date of Journey) *
                  </label>
                  <input
                    type="date"
                    value={journeyDate}
                    onChange={(e) => setJourneyDate(e.target.value)}
                    className="station-input-box"
                    style={{ width: '100%' }}
                  />
                </div>
                <div>
                  <label style={{ display: 'block', fontSize: '11px', color: '#64748b', fontWeight: 700, marginBottom: '4px' }}>
                    श्रेणी (Class)
                  </label>
                  <select
                    value={travelClass}
                    onChange={(e) => setTravelClass(e.target.value)}
                    className="form-select-box"
                  >
                    <option value="ALL">सभी श्रेणियाँ (All Classes)</option>
                    <option value="1A">AC First Class (1A)</option>
                    <option value="2A">AC 2 Tier (2A)</option>
                    <option value="3A">AC 3 Tier (3A)</option>
                    <option value="SL">Sleeper (SL)</option>
                    <option value="CC">AC Chair Car (CC)</option>
                    <option value="EC">Exec. Chair Car (EC)</option>
                  </select>
                </div>
              </div>

              {/* Quota Row */}
              <div style={{ marginBottom: '14px' }}>
                <label style={{ display: 'block', fontSize: '11px', color: '#64748b', fontWeight: 700, marginBottom: '4px' }}>
                  कोटा (Quota)
                </label>
                <select
                  value={quota}
                  onChange={(e) => setQuota(e.target.value)}
                  className="form-select-box"
                >
                  <option value="GN">सामान्य (GENERAL)</option>
                  <option value="TQ">तत्काल (TATKAL)</option>
                  <option value="PT">प्रीमियम तत्काल (PREMIUM TATKAL)</option>
                  <option value="LD">महिला (LADIES)</option>
                  <option value="HP">दिव्यांगजन (DIVYANGJAN)</option>
                </select>
              </div>

              {/* Concession Checkboxes */}
              <div className="concession-checkboxes">
                <label className="concession-item">
                  <input
                    type="checkbox"
                    checked={isDivyangjan}
                    onChange={(e) => setIsDivyangjan(e.target.checked)}
                  />
                  <span>दिव्यांगजन रियायत</span>
                </label>
                <label className="concession-item">
                  <input
                    type="checkbox"
                    checked={isFlexible}
                    onChange={(e) => setIsFlexible(e.target.checked)}
                  />
                  <span>फ्लेक्सिबल तिथि</span>
                </label>
                <label className="concession-item">
                  <input
                    type="checkbox"
                    checked={isBerthOnly}
                    onChange={(e) => setIsBerthOnly(e.target.checked)}
                  />
                  <span>उपलब्ध बर्थ वाली ट्रेन</span>
                </label>
              </div>

              {/* Orange CTA Button */}
              <button
                type="button"
                onClick={handleFindTrains}
                className="find-trains-btn"
              >
                ट्रेन खोजें (Find Trains) ➔
              </button>
            </div>
          )}

          {/* TAB 2: PNR STATUS BODY */}
          {activeTab === 'pnr' && (
            <div className="reservation-card-body">
              <div className="reservation-title">
                10-अंक PNR स्थिति जांचें (PNR Enquiry)
              </div>
              <p style={{ fontSize: '13px', color: '#64748b', marginBottom: '16px', textAlign: 'center' }}>
                अपना 10-अंक PNR नंबर दर्ज करें और तत्काल चार्ट स्थिति व कन्फर्मेशन संभावना देखें।
              </p>
              <form onSubmit={handlePNRSubmit}>
                <input
                  type="text"
                  placeholder="उदा. 4521896325 (10-Digit PNR)"
                  maxLength={10}
                  value={pnrInput}
                  onChange={(e) => setPnrInput(e.target.value)}
                  className="station-input-box"
                  style={{ width: '100%', marginBottom: '14px', fontSize: '16px', letterSpacing: '1px' }}
                />
                <button type="submit" className="find-trains-btn">
                  पीएनआर स्थिति देखें ➔
                </button>
              </form>
            </div>
          )}

          {/* TAB 3: CHART / VACANCY BODY */}
          {activeTab === 'chart' && (
            <div className="reservation-card-body">
              <div className="reservation-title">
                चार्ट / वेकेंसी (Online Reservation Chart)
              </div>
              <p style={{ fontSize: '13px', color: '#64748b', marginBottom: '16px', textAlign: 'center' }}>
                ट्रेन संख्या व बोर्डिंग स्टेशन दर्ज कर बची हुई खाली सीटें देखें।
              </p>
              <input
                type="text"
                placeholder="ट्रेन संख्या (उदा. 12951)"
                defaultValue="12951"
                className="station-input-box"
                style={{ width: '100%', marginBottom: '14px' }}
              />
              <button
                type="button"
                onClick={() => router.push('/trains?from=MMCT&to=NDLS')}
                className="find-trains-btn"
              >
                वेकेंसी देखें ➔
              </button>
            </div>
          )}
        </div>
      </section>

      {/* QUICK HIGHLIGHTS / FEATURE TILES */}
      <section style={{ maxWidth: '1200px', margin: '32px auto', padding: '0 24px' }}>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(260px, 1fr))', gap: '20px' }}>
          {/* Card 1 */}
          <Link href="/live" className="irctc-card" style={{ display: 'block', transition: 'transform 0.2s' }}>
            <div style={{ fontSize: '24px', marginBottom: '8px' }}>🛰️</div>
            <div style={{ fontSize: '16px', fontWeight: 800, color: '#213d77' }}>लाइव GPS ट्रेन रनिंग</div>
            <div style={{ fontSize: '12px', color: '#64748b', marginTop: '4px' }}>
              RailRadar 2026 लाइव उपग्रह टेलीमेट्री से ट्रेन का स्थान व देरी मिनटों में जानें।
            </div>
          </Link>

          {/* Card 2 */}
          <Link href="/pnr" className="irctc-card" style={{ display: 'block', transition: 'transform 0.2s' }}>
            <div style={{ fontSize: '24px', marginBottom: '8px' }}>📋</div>
            <div style={{ fontSize: '16px', fontWeight: 800, color: '#213d77' }}>PNR कन्फर्मेशन प्रिडिक्टर</div>
            <div style={{ fontSize: '12px', color: '#64748b', marginTop: '4px' }}>
              मशीन लर्निंग मॉडल द्वारा वेटिंग लिस्ट (WL) व RAC टिकट के कन्फर्म होने की सटीक संभावना।
            </div>
          </Link>

          {/* Card 3 */}
          <Link href="/stations" className="irctc-card" style={{ display: 'block', transition: 'transform 0.2s' }}>
            <div style={{ fontSize: '24px', marginBottom: '8px' }}>🚉</div>
            <div style={{ fontSize: '16px', fontWeight: 800, color: '#213d77' }}>स्टेशन लाइव प्रस्थान बोर्ड</div>
            <div style={{ fontSize: '12px', color: '#64748b', marginTop: '4px' }}>
              नई दिल्ली, मुंबई व अन्य स्टेशनों पर अगले 4 घंटे में आने-जाने वाली सभी गाड़ियां।
            </div>
          </Link>

          {/* Card 4 */}
          <Link href="/bookings" className="irctc-card" style={{ display: 'block', transition: 'transform 0.2s' }}>
            <div style={{ fontSize: '24px', marginBottom: '8px' }}>🎫</div>
            <div style={{ fontSize: '16px', fontWeight: 800, color: '#213d77' }}>ई-टिकट डाउनलोड (ERS)</div>
            <div style={{ fontSize: '12px', color: '#64748b', marginTop: '4px' }}>
              आधिकारिक क्यूआर कोड युक्त इलेक्ट्रॉनिक रिजर्वेशन स्लिप देखें व प्रिंट करें।
            </div>
          </Link>
        </div>
      </section>
    </div>
  );
}
