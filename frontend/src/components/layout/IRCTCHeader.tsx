'use client';

import React from 'react';
import Link from 'next/link';
import Image from 'next/image';
import { usePathname } from 'next/navigation';
import { 
  Home, 
  Train, 
  Search, 
  Radio, 
  Landmark, 
  Ticket, 
  User, 
  Bot,
  Sparkles
} from 'lucide-react';
import { useLanguage } from '../../context/LanguageContext';

interface HeaderProps {
  onToggleCopilot?: () => void;
}

export const IRCTCHeader: React.FC<HeaderProps> = ({ onToggleCopilot }) => {
  const pathname = usePathname();
  const { t } = useLanguage();

  return (
    <header className="irctc-header-wrapper">
      {/* Brand & Emblem Row */}
      <div className="irctc-main-header">
        <Link href="/" className="brand-section" aria-label="IRCTC Home">
          <div className="irctc-logo-container">
            <Image
              src="/irctc-logo.svg"
              alt="Official IRCTC Logo"
              width={48}
              height={52}
              priority
              className="irctc-official-logo"
            />
          </div>
          <div className="irctc-logo-box">
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <span className="irctc-logo-text">{t('portalTitle')}</span>
              <span className="irctc-gov-badge">{t('govTitle')}</span>
            </div>
            <span className="irctc-sub-text">{t('portalSubtitle')}</span>
          </div>
        </Link>

        <div className="header-actions">
          <button
            onClick={onToggleCopilot}
            className="copilot-nav-btn"
            title="Open AI Railway Copilot"
            aria-label="Toggle AI Railway Copilot"
          >
            <Bot size={18} />
            <span className="copilot-btn-label">{t('copilotBtnText')}</span>
            <span className="copilot-pill">
              <Sparkles size={11} />
              {t('copilotBadge')}
            </span>
          </button>
        </div>
      </div>

      {/* Main Navigation Bar */}
      <nav className="irctc-nav-bar" aria-label="Primary Navigation">
        <div className="nav-links">
          <Link href="/" className={`nav-item ${pathname === '/' ? 'active' : ''}`}>
            <Home size={15} />
            <span>{t('navHome')}</span>
          </Link>
          <Link href="/trains" className={`nav-item ${pathname === '/trains' ? 'active' : ''}`}>
            <Train size={15} />
            <span>{t('navTrains')}</span>
          </Link>
          <Link href="/pnr" className={`nav-item ${pathname === '/pnr' ? 'active' : ''}`}>
            <Search size={15} />
            <span>{t('navPnr')}</span>
          </Link>
          <Link href="/live" className={`nav-item ${pathname === '/live' ? 'active' : ''}`}>
            <Radio size={15} />
            <span>{t('navLive')}</span>
          </Link>
          <Link href="/stations" className={`nav-item ${pathname === '/stations' ? 'active' : ''}`}>
            <Landmark size={15} />
            <span>{t('navStations')}</span>
          </Link>
          <Link href="/bookings" className={`nav-item ${pathname === '/bookings' ? 'active' : ''}`}>
            <Ticket size={15} />
            <span>{t('navBookings')}</span>
          </Link>
          <Link href="/settings" className={`nav-item ${pathname === '/settings' ? 'active' : ''}`}>
            <User size={15} />
            <span>{t('navSettings')}</span>
          </Link>
        </div>
      </nav>
    </header>
  );
};
