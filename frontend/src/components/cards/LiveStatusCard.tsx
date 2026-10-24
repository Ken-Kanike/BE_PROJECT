import React from 'react';

interface LiveStatusCardProps {
  data: {
    train_number: string;
    train_name: string;
    current_station: string;
    next_station?: string;
    delay_minutes: number;
    delay_text: string;
    eta_next_station?: string;
    distance_covered_km?: number;
    last_updated: string;
    is_live_gps: boolean;
  };
}

export const LiveStatusCard: React.FC<LiveStatusCardProps> = ({ data }) => {
  const isDelayed = data.delay_minutes > 5;

  return (
    <div className="railway-card">
      <div className="card-header">
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <span className="card-tag">#{data.train_number}</span>
            <span style={{ fontSize: '10px', color: '#34d399', fontWeight: 600 }}>● Live GPS Tracking</span>
          </div>
          <div className="card-title">{data.train_name}</div>
        </div>

        <div className={`delay-badge ${isDelayed ? 'delayed' : 'on-time'}`}>
          {isDelayed ? `⚠️ ${data.delay_text}` : '✓ ON TIME'}
        </div>
      </div>

      <div className="card-grid-2">
        <div className="data-box">
          <div className="data-box-label">Current Station</div>
          <div className="data-box-value" style={{ color: '#38bdf8' }}>
            📍 {data.current_station}
          </div>
          {data.distance_covered_km && (
            <div style={{ fontSize: '10px', color: '#64748b', marginTop: '2px' }}>
              {data.distance_covered_km} km completed
            </div>
          )}
        </div>

        <div className="data-box">
          <div className="data-box-label">Next Station (ETA)</div>
          <div className="data-box-value">{data.next_station || 'Destination'}</div>
          <div style={{ fontSize: '10px', color: '#fbbf24', marginTop: '2px', fontWeight: 600 }}>
            {data.eta_next_station ? `ETA: ${data.eta_next_station}` : 'On track'}
          </div>
        </div>
      </div>

      <div className="card-footer">
        <span>Verified RailRadar 2026 Telemetry</span>
        <span>{data.last_updated}</span>
      </div>
    </div>
  );
};
