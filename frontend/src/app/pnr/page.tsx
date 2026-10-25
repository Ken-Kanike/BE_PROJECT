'use client';

import React, { useState, useEffect, Suspense } from 'react';
import { useSearchParams } from 'next/navigation';
import { Search, Loader2, AlertTriangle, CheckCircle2, ArrowRight } from 'lucide-react';
import { useLanguage } from '@/context/LanguageContext';

function PNRTrackerContent() {
  const searchParams = useSearchParams();
  const { language } = useLanguage();
  const isHi = language === 'hi';

  const initialPnr = searchParams.get('pnr') || '4521896325';
  const [pnrNumber, setPnrNumber] = useState(initialPnr);
  const [pnrData, setPnrData] = useState<any>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [errorMsg, setErrorMsg] = useState('');

  const fetchPNR = async (pnrToSearch: string) => {
    if (!pnrToSearch || pnrToSearch.length < 10) return;
    setIsLoading(true);
    setErrorMsg('');
    try {
      const res = await fetch(`http://127.0.0.1:8000/api/pnr/${pnrToSearch}`);
      if (!res.ok) {
        throw new Error(isHi ? 'पीएनआर रिकॉर्ड नहीं मिला या सर्वर से उत्तर नहीं आया।' : 'PNR record not found or server timed out.');
      }
      const data = await res.json();
      setPnrData(data);
    } catch (err: any) {
      setErrorMsg(err.message || (isHi ? 'पीएनआर स्थिति प्राप्त करने में त्रुटि।' : 'Failed to fetch PNR status.'));
      setPnrData(null);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    if (initialPnr) {
      fetchPNR(initialPnr);
    }
  }, [initialPnr]);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    fetchPNR(pnrNumber.trim());
  };

  return (
    <div style={{ maxWidth: '850px', margin: '28px auto', padding: '0 20px' }}>
      <div className="irctc-card" style={{ background: '#213d77', color: '#fff', textAlign: 'center', padding: '24px', borderRadius: '10px' }}>
        <h1 style={{ fontSize: '22px', fontWeight: 800, margin: 0 }}>
          {isHi ? '10-अंक पीएनआर स्थिति व पुष्टि संभावना' : '10-Digit PNR Status & Confirmation Prediction'}
        </h1>
        <p style={{ fontSize: '13px', color: '#93c5fd', marginTop: '6px' }}>
          {isHi ? 'भारतीय रेल पीआरएस डेटाबेस से आधिकारिक स्थिति व मशीन लर्निंग कन्फर्मेशन संभावना' : 'Official status from Indian Railways PRS database with ML confirmation probability'}
        </p>

        <form onSubmit={handleSubmit} style={{ display: 'flex', gap: '8px', maxWidth: '480px', margin: '18px auto 0' }}>
          <input
            type="text"
            maxLength={10}
            value={pnrNumber}
            onChange={(e) => setPnrNumber(e.target.value)}
            placeholder={isHi ? '10-अंक PNR नंबर दर्ज करें' : 'Enter 10-Digit PNR Number'}
            style={{ flex: 1, padding: '10px 14px', borderRadius: '6px', border: 'none', fontSize: '15px', fontWeight: 700, letterSpacing: '1px', outline: 'none' }}
          />
          <button
            type="submit"
            style={{ background: '#fb792b', color: '#fff', border: 'none', padding: '10px 20px', borderRadius: '6px', fontSize: '14px', fontWeight: 800, cursor: 'pointer', display: 'flex', alignItems: 'center', gap: '6px' }}
          >
            <Search size={15} />
            <span>{isHi ? 'स्थिति देखें' : 'Check Status'}</span>
          </button>
        </form>
      </div>

      {isLoading && (
        <div style={{ textAlign: 'center', padding: '40px', color: '#213d77', fontWeight: 700, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '8px' }}>
          <Loader2 size={24} className="animate-spin text-blue-700" />
          <span>{isHi ? 'पीआरएस सर्वर से पीएनआर स्थिति प्राप्त हो रही है...' : 'Fetching PNR status from PRS server...'}</span>
        </div>
      )}

      {errorMsg && (
        <div className="irctc-card" style={{ color: '#dc2626', fontWeight: 700, textAlign: 'center', background: '#fef2f2', border: '1px solid #fecaca', borderRadius: '8px', padding: '16px', marginTop: '16px', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '8px' }}>
          <AlertTriangle size={18} />
          <span>{errorMsg}</span>
        </div>
      )}

      {pnrData && (
        <div className="irctc-card" style={{ background: '#ffffff', borderRadius: '10px', padding: '24px', border: '1px solid #cbd5e1', marginTop: '20px', boxShadow: '0 2px 8px rgba(0,0,0,0.04)' }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', borderBottom: '2px solid #e2e8f0', paddingBottom: '14px', marginBottom: '16px' }}>
            <div>
              <div style={{ fontSize: '11px', color: '#64748b', textTransform: 'uppercase', fontWeight: 700 }}>
                {isHi ? 'पीएनआर नंबर' : 'PNR Number'}
              </div>
              <div style={{ fontSize: '24px', fontWeight: 900, color: '#213d77', letterSpacing: '1px' }}>
                {pnrData.pnr_number}
              </div>
            </div>
            <div style={{ textAlign: 'right' }}>
              <span style={{ background: '#ecfdf5', color: '#047857', border: '1px solid #a7f3d0', padding: '4px 10px', borderRadius: '6px', fontSize: '12px', fontWeight: 800 }}>
                {pnrData.chart_status || 'CHART NOT PREPARED'}
              </span>
              <div style={{ fontSize: '12px', color: '#2563eb', fontWeight: 700, marginTop: '4px', display: 'flex', alignItems: 'center', justifyContent: 'flex-end', gap: '4px' }}>
                <CheckCircle2 size={13} />
                <span>{isHi ? 'पुष्टि संभावना:' : 'Confirmation:'} {pnrData.confirmation_probability || '98% (High Chance)'}</span>
              </div>
            </div>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))', gap: '12px', marginBottom: '20px', fontSize: '13px' }}>
            <div><strong>{isHi ? 'ट्रेन:' : 'Train:'}</strong> #{pnrData.train_number} - {pnrData.train_name}</div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
              <strong>{isHi ? 'मार्ग:' : 'Route:'}</strong>
              <span>{pnrData.source_station}</span>
              <ArrowRight size={12} />
              <span>{pnrData.destination_station}</span>
            </div>
            <div><strong>{isHi ? 'यात्रा तिथि:' : 'Journey Date:'}</strong> {pnrData.journey_date}</div>
            <div><strong>{isHi ? 'श्रेणी:' : 'Class:'}</strong> {pnrData.travel_class || '3A'}</div>
          </div>

          <div style={{ fontSize: '14px', fontWeight: 800, color: '#213d77', marginBottom: '10px' }}>
            {isHi ? 'यात्री स्थिति' : 'Passenger Details & Status'}
          </div>
          <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '13px' }}>
            <thead>
              <tr style={{ background: '#f8fafc', color: '#475569' }}>
                <th style={{ padding: '10px', border: '1px solid #cbd5e1', textAlign: 'left' }}>#</th>
                <th style={{ padding: '10px', border: '1px solid #cbd5e1', textAlign: 'left' }}>{isHi ? 'बुकिंग स्थिति' : 'Booking Status'}</th>
                <th style={{ padding: '10px', border: '1px solid #cbd5e1', textAlign: 'left' }}>{isHi ? 'वर्तमान स्थिति' : 'Current Status'}</th>
                <th style={{ padding: '10px', border: '1px solid #cbd5e1', textAlign: 'center' }}>{isHi ? 'कोच / बर्थ' : 'Coach / Berth'}</th>
              </tr>
            </thead>
            <tbody>
              {(pnrData.passengers || []).map((p: any, idx: number) => (
                <tr key={idx}>
                  <td style={{ padding: '10px', border: '1px solid #cbd5e1', fontWeight: 600 }}>{isHi ? `यात्री ${idx + 1}` : `Passenger ${idx + 1}`}</td>
                  <td style={{ padding: '10px', border: '1px solid #cbd5e1', color: '#16a34a', fontWeight: 700 }}>
                    {p.booking_status || 'CNF'}
                  </td>
                  <td style={{ padding: '10px', border: '1px solid #cbd5e1', color: '#213d77', fontWeight: 800 }}>
                    {p.current_status || 'CNF / B3 / 42'}
                  </td>
                  <td style={{ padding: '10px', border: '1px solid #cbd5e1', textAlign: 'center', fontWeight: 700 }}>
                    {p.coach || 'B3'} - {p.berth || '42'} ({p.berth_type || 'MB'})
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

export default function PNRPage() {
  return (
    <Suspense fallback={<div style={{ textAlign: 'center', padding: '60px' }}>Loading PNR...</div>}>
      <PNRTrackerContent />
    </Suspense>
  );
}
