'use client';

import React, { useState, useEffect } from 'react';

interface TopBarProps {
  currentLanguage?: string;
  onLanguageChange?: (lang: string) => void;
}

export const IRCTCTopUtilityBar: React.FC<TopBarProps> = ({
  currentLanguage = 'hi',
  onLanguageChange
}) => {
  const [timeStr, setTimeStr] = useState<string>('24-Oct-2026 [16:30:00]');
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
        <span style={{ fontWeight: 700, color: '#213d77' }}>📅 {timeStr}</span>
        <span>|</span>
        <div className="font-resizer">
          <span onClick={() => handleFontResize(-1)} title="Decrease Font">A-</span>
          <span onClick={() => handleFontResize(0)} title="Normal Font">A</span>
          <span onClick={() => handleFontResize(1)} title="Increase Font">A+</span>
        </div>
      </div>

      <div className="top-bar-right">
        <span style={{ background: '#ecfdf5', color: '#047857', padding: '2px 8px', borderRadius: '4px', fontWeight: 600 }}>
          🔔 Live Indian Railways Telemetry Active
        </span>
        <select
          value={currentLanguage}
          onChange={(e) => onLanguageChange && onLanguageChange(e.target.value)}
          className="lang-selector"
        >
          <option value="hi">हिंदी (Hindi)</option>
          <option value="en">English</option>
          <option value="ta">தமிழ் (Tamil)</option>
          <option value="mr">मराठी (Marathi)</option>
          <option value="gu">ગુજરાતી (Gujarati)</option>
          <option value="bn">বাংলা (Bengali)</option>
          <option value="te">తెలుగు (Telugu)</option>
        </select>
      </div>
    </div>
  );
};
