'use client';

import React from 'react';
import Link from 'next/link';

export const IRCTCFooter: React.FC = () => {
  return (
    <footer style={{ background: '#082b5e', color: '#cbd5e1', padding: '32px 24px 20px', marginTop: 'auto', borderTop: '4px solid #fb792b' }}>
      <div style={{ maxWidth: '1200px', margin: '0 auto', display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))', gap: '24px', fontSize: '13px' }}>
        <div>
          <div style={{ fontSize: '16px', fontWeight: 800, color: '#ffffff', marginBottom: '12px' }}>
            IRCTC Autonomous AI Portal
          </div>
          <p style={{ lineHeight: 1.6, color: '#94a3b8' }}>
            Official Next-Gen Multilingual Indian Railways Assistant powered by fine-tuned TinyLlama LoRA SLM, RailRadar 2026 telemetry, and In-App Razorpay Reservations.
          </p>
        </div>

        <div>
          <div style={{ fontSize: '14px', fontWeight: 700, color: '#ffffff', marginBottom: '10px' }}>
            त्वरित लिंक (Quick Links)
          </div>
          <ul style={{ listStyle: 'none', display: 'flex', flexDirection: 'column', gap: '8px' }}>
            <li><Link href="/trains" style={{ color: '#93c5fd' }}>• Train Search & Seat Availability</Link></li>
            <li><Link href="/pnr" style={{ color: '#93c5fd' }}>• 10-Digit PNR & RAC Confirmation</Link></li>
            <li><Link href="/live" style={{ color: '#93c5fd' }}>• Live GPS Train Running Status</Link></li>
            <li><Link href="/stations" style={{ color: '#93c5fd' }}>• Station Live Departure Boards</Link></li>
            <li><Link href="/bookings" style={{ color: '#93c5fd' }}>• Download Electronic Reservation Slip</Link></li>
          </ul>
        </div>

        <div>
          <div style={{ fontSize: '14px', fontWeight: 700, color: '#ffffff', marginBottom: '10px' }}>
            सुरक्षा व प्रमाणन (Security & Partners)
          </div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '6px', color: '#94a3b8' }}>
            <span>🔒 256-Bit SSL Encrypted Booking</span>
            <span>💳 Razorpay Verified Payment Gateway</span>
            <span>🛰️ RailRadar 2026 Real-Time PRS Telemetry</span>
            <span>🇮🇳 Indian Railways Official Guidelines Compliant</span>
          </div>
        </div>
      </div>

      <div style={{ maxWidth: '1200px', margin: '24px auto 0', borderTop: '1px solid rgba(255,255,255,0.1)', paddingTop: '16px', textAlign: 'center', fontSize: '11px', color: '#64748b' }}>
        Copyright © 2026 Indian Railway Catering and Tourism Corporation Ltd. All Rights Reserved. Designed for Smart Mobility.
      </div>
    </footer>
  );
};
