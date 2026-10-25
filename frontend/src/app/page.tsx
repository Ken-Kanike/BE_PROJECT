'use client';

import React, { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import { 
  Train, 
  Search, 
  BarChart3, 
  ArrowLeftRight, 
  ArrowRight, 
  Calendar, 
  MapPin, 
  Radio, 
  ClipboardList, 
  Landmark, 
  Ticket, 
  ShieldCheck, 
  Users, 
  Globe, 
  Clock,
  Sparkles,
  CheckCircle2
} from 'lucide-react';
import { useLanguage } from '../context/LanguageContext';

export default function HomePage() {
  const router = useRouter();
  const { t, language } = useLanguage();
  const [activeTab, setActiveTab] = useState<'booking' | 'pnr' | 'chart'>('booking');

  // Form states
  const [sourceStation, setSourceStation] = useState('New Delhi (NDLS)');
  const [destStation, setDestStation] = useState('Mumbai Central (MMCT)');
  const [journeyDate, setJourneyDate] = useState('2026-10-26');
  const [travelClass, setTravelClass] = useState('ALL');
  const [quota, setQuota] = useState('GN');
  const [isDivyangjan, setIsDivyangjan] = useState(false);
  const [isFlexible, setIsFlexible] = useState(false);
  const [isBerthOnly, setIsBerthOnly] = useState(false);

  // Update default station labels if language is Hindi
  useEffect(() => {
    if (language === 'hi') {
      if (sourceStation === 'New Delhi (NDLS)') setSourceStation('नई दिल्ली (NDLS)');
      if (destStation === 'Mumbai Central (MMCT)') setDestStation('मुंबई सेंट्रल (MMCT)');
    } else if (language === 'en') {
      if (sourceStation === 'नई दिल्ली (NDLS)') setSourceStation('New Delhi (NDLS)');
      if (destStation === 'मुंबई सेंट्रल (MMCT)') setDestStation('Mumbai Central (MMCT)');
    }
  }, [language]);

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
    <div className="landing-page-wrapper">
      {/* Official Government Advisory Notice Strip */}
      <div className="irctc-advisory-strip">
        <div className="advisory-content">
          <div className="advisory-badge">
            <Sparkles size={12} />
            <span>OFFICIAL</span>
          </div>
          <span className="advisory-text">
            {t('portalWelcome')}
          </span>
        </div>
        <Link href="/trains" className="advisory-link">
          <span>{t('btnFindTrains')}</span>
          <ArrowRight size={13} />
        </Link>
      </div>

      {/* HERO SECTION WITH RESIDENTIAL 3-TAB RESERVATION CARD & FORMAL HEADLINE */}
      <section className="irctc-hero-section">
        <div className="hero-stacked-container">
          {/* Top: Hero Headline & Value Props */}
          <div className="hero-brand-centered">
            <div className="hero-trust-tag">
              <ShieldCheck size={14} style={{ color: '#34d399' }} />
              <span>{t('govTitle')}</span>
            </div>

            <h1 className="hero-headline">
              {t('heroHeadline')}
            </h1>

            <p className="hero-subheadline">
              {t('heroSubheadline')}
            </p>

            <div className="hero-features-chips">
              <div className="chip-badge">
                <Clock size={13} style={{ color: '#60a5fa' }} />
                <span>Sub-15ms Telemetry</span>
              </div>
              <div className="chip-badge">
                <Globe size={13} style={{ color: '#34d399' }} />
                <span>7 Indic Languages</span>
              </div>
              <div className="chip-badge">
                <Radio size={13} style={{ color: '#fbbf24' }} />
                <span>RailRadar 2026 Live GPS</span>
              </div>
              <div className="chip-badge">
                <CheckCircle2 size={13} style={{ color: '#a78bfa' }} />
                <span>CRIS / IRCTC Verified</span>
              </div>
            </div>
          </div>

          {/* Bottom: 3-Tab Reservation Box centered below headline */}
          <div className="reservation-card-container hero-card-centered">
            {/* Card Tabs Header */}
            <div className="reservation-card-tabs" role="tablist">
              <button
                type="button"
                onClick={() => setActiveTab('booking')}
                className={`tab-btn ${activeTab === 'booking' ? 'active' : ''}`}
                role="tab"
                aria-selected={activeTab === 'booking'}
              >
                <Train size={15} />
                <span>{t('tabBooking')}</span>
              </button>
              <button
                type="button"
                onClick={() => setActiveTab('pnr')}
                className={`tab-btn ${activeTab === 'pnr' ? 'active' : ''}`}
                role="tab"
                aria-selected={activeTab === 'pnr'}
              >
                <Search size={15} />
                <span>{t('tabPnr')}</span>
              </button>
              <button
                type="button"
                onClick={() => setActiveTab('chart')}
                className={`tab-btn ${activeTab === 'chart' ? 'active' : ''}`}
                role="tab"
                aria-selected={activeTab === 'chart'}
              >
                <BarChart3 size={15} />
                <span>{t('tabChart')}</span>
              </button>
            </div>

            {/* TAB 1: BOOKING RESERVATION BODY */}
            {activeTab === 'booking' && (
              <div className="reservation-card-body">
                <div className="reservation-title">
                  {t('formTitle')}
                </div>

                {/* From & To Station Row */}
                <div className="form-group-row">
                  <div className="input-with-icon">
                    <MapPin size={15} className="input-icon text-blue-600" />
                    <input
                      type="text"
                      placeholder={t('fromPlaceholder')}
                      value={sourceStation}
                      onChange={(e) => setSourceStation(e.target.value)}
                      className="station-input-box"
                      aria-label={t('fromLabel')}
                    />
                  </div>
                  <button
                    type="button"
                    onClick={handleSwapStations}
                    className="swap-btn"
                    title={t('swapStations')}
                    aria-label={t('swapStations')}
                  >
                    <ArrowLeftRight size={15} />
                  </button>
                  <div className="input-with-icon">
                    <MapPin size={15} className="input-icon text-amber-600" />
                    <input
                      type="text"
                      placeholder={t('toPlaceholder')}
                      value={destStation}
                      onChange={(e) => setDestStation(e.target.value)}
                      className="station-input-box"
                      aria-label={t('toLabel')}
                    />
                  </div>
                </div>

                {/* Date, Class & Quota 3-Column Row */}
                <div className="form-grid-3">
                  <div>
                    <label className="form-label">
                      {t('journeyDate')} *
                    </label>
                    <div className="input-with-icon">
                      <Calendar size={15} className="input-icon" />
                      <input
                        type="date"
                        value={journeyDate}
                        onChange={(e) => setJourneyDate(e.target.value)}
                        className="station-input-box"
                        style={{ width: '100%' }}
                        aria-label={t('journeyDate')}
                      />
                    </div>
                  </div>
                  <div>
                    <label className="form-label">
                      {t('travelClass')}
                    </label>
                    <select
                      value={travelClass}
                      onChange={(e) => setTravelClass(e.target.value)}
                      className="form-select-box"
                      aria-label={t('travelClass')}
                    >
                      <option value="ALL">{t('allClasses')}</option>
                      <option value="1A">AC First Class (1A)</option>
                      <option value="2A">AC 2 Tier (2A)</option>
                      <option value="3A">AC 3 Tier (3A)</option>
                      <option value="SL">Sleeper (SL)</option>
                      <option value="CC">AC Chair Car (CC)</option>
                      <option value="EC">Exec. Chair Car (EC)</option>
                    </select>
                  </div>
                  <div>
                    <label className="form-label">
                      {t('quota')}
                    </label>
                    <select
                      value={quota}
                      onChange={(e) => setQuota(e.target.value)}
                      className="form-select-box"
                      aria-label={t('quota')}
                    >
                      <option value="GN">{t('quotaGeneral')}</option>
                      <option value="TQ">{t('quotaTatkal')}</option>
                      <option value="PT">{t('quotaPremiumTatkal')}</option>
                      <option value="LD">{t('quotaLadies')}</option>
                      <option value="HP">{t('quotaDivyangjan')}</option>
                    </select>
                  </div>
                </div>

                {/* Concession Checkboxes */}
                <div className="concession-checkboxes">
                  <label className="concession-item">
                    <input
                      type="checkbox"
                      checked={isDivyangjan}
                      onChange={(e) => setIsDivyangjan(e.target.checked)}
                    />
                    <span>{t('concessionDivyangjan')}</span>
                  </label>
                  <label className="concession-item">
                    <input
                      type="checkbox"
                      checked={isFlexible}
                      onChange={(e) => setIsFlexible(e.target.checked)}
                    />
                    <span>{t('concessionFlexible')}</span>
                  </label>
                  <label className="concession-item">
                    <input
                      type="checkbox"
                      checked={isBerthOnly}
                      onChange={(e) => setIsBerthOnly(e.target.checked)}
                    />
                    <span>{t('concessionBerthOnly')}</span>
                  </label>
                </div>

                {/* Orange CTA Button */}
                <button
                  type="button"
                  onClick={handleFindTrains}
                  className="find-trains-btn"
                  id="btn-home-find-trains"
                >
                  <Search size={16} />
                  <span>{t('btnFindTrains')}</span>
                  <ArrowRight size={16} />
                </button>
              </div>
            )}

            {/* TAB 2: PNR STATUS BODY */}
            {activeTab === 'pnr' && (
              <div className="reservation-card-body">
                <div className="reservation-title">
                  {t('pnrTitle')}
                </div>
                <p className="tab-instruction-text">
                  {t('pnrSubtitle')}
                </p>
                <form onSubmit={handlePNRSubmit}>
                  <div className="input-with-icon" style={{ marginBottom: '14px' }}>
                    <Search size={16} className="input-icon" />
                    <input
                      type="text"
                      placeholder={t('pnrPlaceholder')}
                      maxLength={10}
                      value={pnrInput}
                      onChange={(e) => setPnrInput(e.target.value)}
                      className="station-input-box"
                      style={{ width: '100%', fontSize: '15px', letterSpacing: '1px' }}
                      aria-label="10-digit PNR"
                    />
                  </div>
                  <button type="submit" className="find-trains-btn">
                    <Search size={16} />
                    <span>{t('btnCheckPnr')}</span>
                    <ArrowRight size={16} />
                  </button>
                </form>
              </div>
            )}

            {/* TAB 3: CHART / VACANCY BODY */}
            {activeTab === 'chart' && (
              <div className="reservation-card-body">
                <div className="reservation-title">
                  {t('chartTitle')}
                </div>
                <p className="tab-instruction-text">
                  {t('chartSubtitle')}
                </p>
                <div className="input-with-icon" style={{ marginBottom: '14px' }}>
                  <Train size={16} className="input-icon" />
                  <input
                    type="text"
                    placeholder={t('trainNumberPlaceholder')}
                    defaultValue="12951"
                    className="station-input-box"
                    style={{ width: '100%' }}
                    aria-label="Train number for vacancy"
                  />
                </div>
                <button
                  type="button"
                  onClick={() => router.push('/trains?from=MMCT&to=NDLS')}
                  className="find-trains-btn"
                >
                  <BarChart3 size={16} />
                  <span>{t('btnViewVacancy')}</span>
                  <ArrowRight size={16} />
                </button>
              </div>
            )}
          </div>
        </div>
      </section>

      {/* STATS SUMMARY RIBBON */}
      <section className="irctc-stats-section">
        <div className="stats-container">
          <div className="stat-card">
            <div className="stat-icon-wrapper bg-blue-50 text-blue-700">
              <Users size={22} />
            </div>
            <div>
              <div className="stat-number">{t('statPassengers')}</div>
              <div className="stat-label">{t('statPassengersLabel')}</div>
            </div>
          </div>

          <div className="stat-card">
            <div className="stat-icon-wrapper bg-emerald-50 text-emerald-700">
              <Train size={22} />
            </div>
            <div>
              <div className="stat-number">{t('statTrains')}</div>
              <div className="stat-label">{t('statTrainsLabel')}</div>
            </div>
          </div>

          <div className="stat-card">
            <div className="stat-icon-wrapper bg-purple-50 text-purple-700">
              <Globe size={22} />
            </div>
            <div>
              <div className="stat-number">{t('statLanguages')}</div>
              <div className="stat-label">{t('statLanguagesLabel')}</div>
            </div>
          </div>

          <div className="stat-card">
            <div className="stat-icon-wrapper bg-amber-50 text-amber-700">
              <ShieldCheck size={22} />
            </div>
            <div>
              <div className="stat-number">{t('statSecurity')}</div>
              <div className="stat-label">{t('statSecurityLabel')}</div>
            </div>
          </div>
        </div>
      </section>

      {/* QUICK HIGHLIGHTS / FEATURE TILES */}
      <section className="irctc-features-section">
        <div className="features-grid">
          {/* Card 1 */}
          <Link href="/live" className="irctc-feature-tile">
            <div className="tile-icon-box text-blue-600">
              <Radio size={24} />
            </div>
            <div className="tile-title">{t('featureLiveGpsTitle')}</div>
            <div className="tile-desc">
              {t('featureLiveGpsDesc')}
            </div>
            <div className="tile-action">
              <span>{t('navLive')}</span>
              <ArrowRight size={13} />
            </div>
          </Link>

          {/* Card 2 */}
          <Link href="/pnr" className="irctc-feature-tile">
            <div className="tile-icon-box text-emerald-600">
              <ClipboardList size={24} />
            </div>
            <div className="tile-title">{t('featurePnrTitle')}</div>
            <div className="tile-desc">
              {t('featurePnrDesc')}
            </div>
            <div className="tile-action">
              <span>{t('navPnr')}</span>
              <ArrowRight size={13} />
            </div>
          </Link>

          {/* Card 3 */}
          <Link href="/stations" className="irctc-feature-tile">
            <div className="tile-icon-box text-amber-600">
              <Landmark size={24} />
            </div>
            <div className="tile-title">{t('featureStationBoardTitle')}</div>
            <div className="tile-desc">
              {t('featureStationBoardDesc')}
            </div>
            <div className="tile-action">
              <span>{t('navStations')}</span>
              <ArrowRight size={13} />
            </div>
          </Link>

          {/* Card 4 */}
          <Link href="/bookings" className="irctc-feature-tile">
            <div className="tile-icon-box text-purple-600">
              <Ticket size={24} />
            </div>
            <div className="tile-title">{t('featureErsTitle')}</div>
            <div className="tile-desc">
              {t('featureErsDesc')}
            </div>
            <div className="tile-action">
              <span>{t('navBookings')}</span>
              <ArrowRight size={13} />
            </div>
          </Link>
        </div>
      </section>
    </div>
  );
}
