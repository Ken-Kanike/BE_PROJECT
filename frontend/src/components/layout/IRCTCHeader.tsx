'use client';

import React from 'react';
import Link from 'next/link';
import { usePathname } from 'next/navigation';

interface HeaderProps {
  onToggleCopilot?: () => void;
}

export const IRCTCHeader: React.FC<HeaderProps> = ({ onToggleCopilot }) => {
  const pathname = usePathname();

  return (
    <header>
      {/* Brand & Emblem Row */}
      <div className="irctc-main-header">
        <Link href="/" className="brand-section">
          <div className="railway-emblem">
            <span>भारतीय<br/>रेल</span>
          </div>
          <div className="irctc-logo-box">
            <span className="irctc-logo-text">IRCTC</span>
            <span className="irctc-sub-text">Indian Railway Catering and Tourism Corporation</span>
          </div>
        </Link>

        <div style={{ display: 'flex', alignItems: 'center', gap: '14px' }}>
          <button
            onClick={onToggleCopilot}
            className="copilot-nav-btn"
            title="Open AI Railway Copilot"
          >
            <span>🤖 सारथी AI Copilot</span>
            <span style={{ background: 'rgba(255,255,255,0.25)', padding: '2px 6px', borderRadius: '4px', fontSize: '11px' }}>
              8-Agent Swarm
            </span>
          </button>
        </div>
      </div>

      {/* Main Navigation Bar */}
      <nav className="irctc-nav-bar">
        <div className="nav-links">
          <Link href="/" className={`nav-item ${pathname === '/' ? 'active' : ''}`}>
            🏠 होम (Home)
          </Link>
          <Link href="/trains" className={`nav-item ${pathname === '/trains' ? 'active' : ''}`}>
            🚆 टिकट आरक्षण (Trains & Seats)
          </Link>
          <Link href="/pnr" className={`nav-item ${pathname === '/pnr' ? 'active' : ''}`}>
            📋 पीएनआर स्थिति (PNR Status)
          </Link>
          <Link href="/live" className={`nav-item ${pathname === '/live' ? 'active' : ''}`}>
            🛰️ लाइव ट्रेन स्थिति (Live GPS)
          </Link>
          <Link href="/stations" className={`nav-item ${pathname === '/stations' ? 'active' : ''}`}>
            🚉 स्टेशन बोर्ड (Station Board)
          </Link>
          <Link href="/bookings" className={`nav-item ${pathname === '/bookings' ? 'active' : ''}`}>
            🎫 मेरी बुकिंग (My Bookings)
          </Link>
          <Link href="/settings" className={`nav-item ${pathname === '/settings' ? 'active' : ''}`}>
            👤 प्रोफ़ाइल व सेटिंग्स (Profile & Settings)
          </Link>
        </div>
      </nav>
    </header>
  );
};
