'use client';

import React, { useState, useEffect } from 'react';

export default function StationBoardPage() {
  const [stationCode, setStationCode] = useState('NDLS');
  const [boardData, setBoardData] = useState<any>(null);
  const [isLoading, setIsLoading] = useState(false);

  const fetchBoard = async (stn: string) => {
    setIsLoading(true);
    try {
      const res = await fetch(`http://127.0.0.1:8000/api/train/stations/${stn}/live?hours=4`);
      if (res.ok) {
        setBoardData(await res.json());
      }
    } catch (err) {
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchBoard('NDLS');
  }, []);

  return (
    <div style={{ maxWidth: '950px', margin: '28px auto', padding: '0 20px' }}>
      <div className="irctc-card" style={{ background: '#213d77', color: '#fff', textAlign: 'center', padding: '24px' }}>
        <h1 style={{ fontSize: '22px', fontWeight: 800, margin: 0 }}>
          🚉 स्टेशन लाइव आगमन व प्रस्थान बोर्ड (Station Live Board)
        </h1>
        <p style={{ fontSize: '13px', color: '#93c5fd', marginTop: '6px' }}>
          प्रमुख रेलवे स्टेशनों पर अगले 2 से 4 घंटे में आने-जाने वाली गाड़ियों का लाइव प्लेटफार्म बोर्ड
        </p>

        {/* Station Selector Buttons */}
        <div style={{ display: 'flex', justifyContent: 'center', gap: '8px', flexWrap: 'wrap', marginTop: '16px' }}>
          {['NDLS', 'MMCT', 'MAS', 'HWH', 'SBC', 'PUNE', 'ADI'].map((stn) => (
            <button
              key={stn}
              onClick={() => {
                setStationCode(stn);
                fetchBoard(stn);
              }}
              style={{
                background: stationCode === stn ? '#fb792b' : 'rgba(255,255,255,0.15)',
                color: '#fff',
                border: 'none',
                padding: '6px 14px',
                borderRadius: '6px',
                fontSize: '12px',
                fontWeight: 800,
                cursor: 'pointer'
              }}
            >
              {stn}
            </button>
          ))}
        </div>
      </div>

      {isLoading ? (
        <div style={{ textAlign: 'center', padding: '40px', color: '#213d77', fontWeight: 700 }}>
          ⏳ स्टेशन का डिजिटल बोर्ड लोड हो रहा है...
        </div>
      ) : boardData && (
        <div className="irctc-card">
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', borderBottom: '2px solid #e2e8f0', paddingBottom: '12px', marginBottom: '14px' }}>
            <div style={{ fontSize: '16px', fontWeight: 800, color: '#213d77' }}>
              स्टेशन: {boardData.station_code} (अगले {boardData.window_hours} घंटे का लाइव बोर्ड)
            </div>
            <div style={{ fontSize: '12px', color: '#16a34a', fontWeight: 700 }}>
              अपडेट: {boardData.updated_at}
            </div>
          </div>

          <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '13px' }}>
            <thead>
              <tr style={{ background: '#f8fafc', color: '#475569' }}>
                <th style={{ padding: '10px', border: '1px solid #cbd5e1', textAlign: 'left' }}>ट्रेन नं. व नाम</th>
                <th style={{ padding: '10px', border: '1px solid #cbd5e1', textAlign: 'center' }}>समय (Sch.)</th>
                <th style={{ padding: '10px', border: '1px solid #cbd5e1', textAlign: 'center' }}>अपेक्षित (Exp.)</th>
                <th style={{ padding: '10px', border: '1px solid #cbd5e1', textAlign: 'center' }}>प्लेटफार्म</th>
                <th style={{ padding: '10px', border: '1px solid #cbd5e1', textAlign: 'center' }}>स्थिति</th>
              </tr>
            </thead>
            <tbody>
              {(boardData.trains || []).map((t: any, idx: number) => (
                <tr key={idx}>
                  <td style={{ padding: '10px', border: '1px solid #cbd5e1' }}>
                    <span style={{ fontWeight: 800, color: '#213d77' }}>#{t.train_number}</span> - {t.train_name}
                  </td>
                  <td style={{ padding: '10px', border: '1px solid #cbd5e1', textAlign: 'center', fontWeight: 600 }}>
                    {t.scheduled_dep}
                  </td>
                  <td style={{ padding: '10px', border: '1px solid #cbd5e1', textAlign: 'center', fontWeight: 700, color: '#213d77' }}>
                    {t.expected_dep}
                  </td>
                  <td style={{ padding: '10px', border: '1px solid #cbd5e1', textAlign: 'center' }}>
                    <span style={{ background: '#213d77', color: '#fff', padding: '2px 8px', borderRadius: '4px', fontWeight: 800, fontSize: '11px' }}>
                      PF {t.platform}
                    </span>
                  </td>
                  <td style={{ padding: '10px', border: '1px solid #cbd5e1', textAlign: 'center', fontWeight: 700, color: t.status === 'Right Time' ? '#16a34a' : '#d97706' }}>
                    {t.status}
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
