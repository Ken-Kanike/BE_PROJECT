'use client';

import React, { useState, useEffect } from 'react';
import { Calendar, Radio, Globe } from 'lucide-react';
import { useLanguage, LanguageCode } from '../../context/LanguageContext';

export const IRCTCTopUtilityBar: React.FC = () => {
  const { language, setLanguage, t } = useLanguage();
  const [timeStr, setTimeStr] = useState<string>('25-Oct-2026 [21:20:00]');
  const [fontSize, setFontSize] = useState<number>(14);

  useEffect(() => {
    const updateClock = () => {
      const now = new Date();
      const day = String(now.getDate()).padStart(2, '0');
      const months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
      const month = months[now.getMonth()];
      const year = now.getFullYear();
      const time = now.toTimeString().split(' ')[0];
      setTimeStr(`${day}-${month}-${year} [${time}]`);
    };
    updateClock();
    const interval = setInterval(updateClock, 1000);
    return () => clearInterval(interval);
  }, []);

  const handleFontResize = (delta: number) => {
    const newSize = Math.max(12, Math.min(18, fontSize + delta));
    setFontSize(newSize);
    document.documentElement.style.fontSize = `${newSize}px`;
  };

  return (
    <div className="irctc-top-bar">
      <div className="top-bar-left">
        <div style={{ display: 'flex', alignItems: 'center', gap: '6px', fontWeight: 700, color: '#213d77' }}>
          <Calendar size={14} className="topbar-icon" />
          <span>{timeStr}</span>
        </div>
        <span style={{ color: '#cbd5e1' }}>|</span>
        <div className="font-resizer">
          <span onClick={() => handleFontResize(-1)} title="Decrease Font">A-</span>
          <span onClick={() => handleFontResize(0)} title="Normal Font">A</span>
          <span onClick={() => handleFontResize(1)} title="Increase Font">A+</span>
        </div>
      </div>

      <div className="top-bar-right">
        <div style={{ display: 'flex', alignItems: 'center', gap: '6px', background: '#ecfdf5', color: '#047857', padding: '3px 10px', borderRadius: '4px', fontWeight: 600, fontSize: '11px', border: '1px solid #a7f3d0' }}>
          <Radio size={12} className="animate-pulse" />
          <span>{t('telemetryActive')}</span>
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
          <Globe size={14} style={{ color: '#213d77' }} />
          <select
            value={language}
            onChange={(e) => setLanguage(e.target.value as LanguageCode)}
            className="lang-selector"
            aria-label="Select Portal Language"
          >
            <option value="en">English</option>
            <option value="hi">हिन्दी (Hindi)</option>
            <option value="ta">தமிழ் (Tamil)</option>
            <option value="te">తెలుగు (Telugu)</option>
            <option value="mr">मराठी (Marathi)</option>
            <option value="gu">ગુજરાતી (Gujarati)</option>
            <option value="bn">বাংলা (Bengali)</option>
          </select>
        </div>
      </div>
    </div>
  );
};
