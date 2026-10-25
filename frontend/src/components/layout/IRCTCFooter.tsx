'use client';

import React from 'react';
import Link from 'next/link';
import Image from 'next/image';
import { ShieldCheck, CreditCard, Radio, Landmark, ArrowRight } from 'lucide-react';
import { useLanguage } from '../../context/LanguageContext';

export const IRCTCFooter: React.FC = () => {
  const { t } = useLanguage();

  return (
    <footer className="irctc-footer-wrapper">
      <div className="irctc-footer-container">
        {/* Col 1: About & Logo */}
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '14px' }}>
            <Image
              src="/irctc-logo.svg"
              alt="IRCTC Logo"
              width={38}
              height={44}
              style={{ filter: 'brightness(0) invert(1)' }}
            />
            <div>
              <div style={{ fontSize: '16px', fontWeight: 900, color: '#ffffff', letterSpacing: '0.5px' }}>
                {t('portalTitle')}
              </div>
              <div style={{ fontSize: '11px', color: '#93c5fd', fontWeight: 600 }}>
                {t('govTitle')}
              </div>
            </div>
          </div>
          <p style={{ lineHeight: 1.6, color: '#94a3b8', fontSize: '12px' }}>
            {t('footerAboutDesc')}
          </p>
        </div>

        {/* Col 2: Quick Links */}
        <div>
          <div className="footer-col-title">
            {t('footerQuickLinks')}
          </div>
          <ul className="footer-links-list">
            <li>
              <Link href="/trains">
                <ArrowRight size={13} />
                <span>{t('navTrains')}</span>
              </Link>
            </li>
            <li>
              <Link href="/pnr">
                <ArrowRight size={13} />
                <span>{t('navPnr')}</span>
              </Link>
            </li>
            <li>
              <Link href="/live">
                <ArrowRight size={13} />
                <span>{t('navLive')}</span>
              </Link>
            </li>
            <li>
              <Link href="/stations">
                <ArrowRight size={13} />
                <span>{t('navStations')}</span>
              </Link>
            </li>
            <li>
              <Link href="/bookings">
                <ArrowRight size={13} />
                <span>{t('navBookings')}</span>
              </Link>
            </li>
          </ul>
        </div>

        {/* Col 3: Security & Certifications */}
        <div>
          <div className="footer-col-title">
            {t('footerSecurity')}
          </div>
          <div className="footer-security-badges">
            <div className="security-item">
              <ShieldCheck size={16} style={{ color: '#34d399' }} />
              <span>{t('sslSecured')}</span>
            </div>
            <div className="security-item">
              <CreditCard size={16} style={{ color: '#60a5fa' }} />
              <span>{t('pciDssCertified')}</span>
            </div>
            <div className="security-item">
              <Radio size={16} style={{ color: '#fbbf24' }} />
              <span>{t('telemetryActive')}</span>
            </div>
            <div className="security-item">
              <Landmark size={16} style={{ color: '#a78bfa' }} />
              <span>{t('crisCompliant')}</span>
            </div>
          </div>
        </div>
      </div>

      <div className="footer-bottom-bar">
        <span>{t('footerCopyright')}</span>
      </div>
    </footer>
  );
};
