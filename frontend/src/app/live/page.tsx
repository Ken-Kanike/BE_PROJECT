'use client';

import React, { useState, useEffect } from 'react';

export default function LiveTrackingPage() {
  const [trainNumber, setTrainNumber] = useState('12951');
  const [liveData, setLiveData] = useState<any>(null);
  const [scheduleData, setScheduleData] = useState<any>(null);
  const [isLoading, setIsLoading] = useState(false);

  const fetchLiveStatus = async (trainNo: string) => {
    setIsLoading(true);
    try {
      const [liveRes, schedRes] = await Promise.all([
        fetch(`http://127.0.0.1:8000/api/train/${trainNo}/live`),
        fetch(`http://127.0.0.1:8000/api/train/${trainNo}/schedule`)
      ]);
      if (liveRes.ok) setLiveData(await liveRes.json());
      if (schedRes.ok) setScheduleData(await schedRes.json());
    } catch (err) {
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchLiveStatus('12951');
  }, []);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (trainNumber.trim()) fetchLiveStatus(trainNumber.trim());
  };

  return (
    <div style={{ maxWidth: '900px', margin: '28px auto', padding: '0 20px' }}>
      <div className="irctc-card" style={{ background: '#213d77', color: '#fff', textAlign: 'center', padding: '24px' }}>
        <h1 style={{ fontSize: '22px', fontWeight: 800, margin: 0 }}>
          🛰️ लाइव GPS ट्रेन रनिंग स्थिति (Live GPS Train Status)
        </h1>
        <p style={{ fontSize: '13px', color: '#93c5fd', marginTop: '6px' }}>
          RailRadar 2026 उपग्रह टेलीमेट्री से लाइव ट्रेन स्थान व आगामी स्टेशन ETA
        </p>

        <form onSubmit={handleSubmit} style={{ display: 'flex', gap: '8px', maxWidth: '440px', margin: '18px auto 0' }}>
          <input
            type="text"
            value={trainNumber}
            onChange={(e) => setTrainNumber(e.target.value)}
            placeholder="ट्रेन नंबर दर्ज करें (उदा. 12951)"
            style={{ flex: 1, padding: '10px 14px', borderRadius: '6px', border: 'none', fontSize: '15px', fontWeight: 700, outline: 'none' }}
          />
          <button
            type="submit"
            style={{ background: '#fb792b', color: '#fff', border: 'none', padding: '10px 20px', borderRadius: '6px', fontSize: '14px', fontWeight: 800, cursor: 'pointer' }}
          >
            खोजें ➔
          </button>
        </form>
      </div>

      {isLoading && (
        <div style={{ textAlign: 'center', padding: '40px', color: '#213d77', fontWeight: 700 }}>
          ⏳ उपग्रह से ट्रेन की लाइव स्थिति प्राप्त हो रही है...
        </div>
      )}

      {liveData && (
        <div className="irctc-card">
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', borderBottom: '2px solid #e2e8f0', paddingBottom: '14px', marginBottom: '16px' }}>
            <div>
              <span className="train-number-badge">#{liveData.train_number}</span>
              <span className="train-name-title">{liveData.train_name}</span>
            </div>
            <div>
              <span style={{
                background: liveData.delay_minutes === 0 ? '#ecfdf5' : '#fff7ed',
                color: liveData.delay_minutes === 0 ? '#16a34a' : '#d97706',
                border: `1px solid ${liveData.delay_minutes === 0 ? '#a7f3d0' : '#fed7aa'}`,
                padding: '4px 12px',
                borderRadius: '6px',
                fontSize: '12px',
                fontWeight: 800
              }}>
                {liveData.delay_text}
              </span>
            </div>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '14px', background: '#f8fafc', padding: '16px', borderRadius: '8px', marginBottom: '20px' }}>
            <div>
              <div style={{ fontSize: '11px', color: '#64748b', fontWeight: 700 }}>वर्तमान स्टेशन (Current Location):</div>
              <div style={{ fontSize: '16px', fontWeight: 800, color: '#213d77', marginTop: '4px' }}>
                📍 {liveData.current_station}
              </div>
              <div style={{ fontSize: '11px', color: '#16a34a', marginTop: '2px' }}>
                {liveData.distance_covered_km} किमी पूर्ण
              </div>
            </div>

            <div>
              <div style={{ fontSize: '11px', color: '#64748b', fontWeight: 700 }}>आगामी स्टॉप (Next Expected Station):</div>
              <div style={{ fontSize: '16px', fontWeight: 800, color: '#213d77', marginTop: '4px' }}>
                🏁 {liveData.next_station}
              </div>
              <div style={{ fontSize: '11px', color: '#64748b', marginTop: '2px' }}>
                अनुमानित समय: {liveData.eta_next_station}
              </div>
            </div>
          </div>

          {/* Station Timeline */}
          {scheduleData && scheduleData.halts && (
            <div>
              <div style={{ fontSize: '14px', fontWeight: 800, color: '#213d77', marginBottom: '12px' }}>
                स्टेशन ठहराव समय सारणी (Station Halt Schedule)
              </div>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
                {scheduleData.halts.map((h: any, idx: number) => (
                  <div key={idx} style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '10px 14px', background: '#ffffff', border: '1px solid #e2e8f0', borderRadius: '6px', fontSize: '13px' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                      <span style={{ width: '22px', height: '22px', borderRadius: '50%', background: '#213d77', color: '#fff', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '10px', fontWeight: 800 }}>
                        {idx + 1}
                      </span>
                      <strong>{h.station}</strong>
                    </div>
                    <div style={{ display: 'flex', gap: '16px', color: '#475569', fontSize: '12px' }}>
                      <span>आगमन: <strong>{h.arrival}</strong></span>
                      <span>प्रस्थान: <strong>{h.departure}</strong></span>
                      <span>ठहराव: {h.halt_min}m</span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
