import React from 'react';

interface Passenger {
  passenger_number: number;
  booking_status: string;
  current_status: string;
  coach?: string;
  berth?: string;
  berth_type?: string;
}

interface PNRStatusCardProps {
  data: {
    pnr_number: string;
    train_number: string;
    train_name: string;
    journey_date: string;
    source_station: string;
    destination_station: string;
    travel_class: string;
    chart_status: string;
    confirmation_probability?: string;
    passengers: Passenger[];
  };
}

export const PNRStatusCard: React.FC<PNRStatusCardProps> = ({ data }) => {
  return (
    <div className="railway-card">
      <div className="card-header">
        <div>
          <span className="card-tag">PNR Enquiry</span>
          <div className="card-title">#{data.pnr_number}</div>
          <div style={{ fontSize: '11px', color: '#94a3b8', marginTop: '2px' }}>
            {data.train_number} - {data.train_name} ({data.source_station} ➔ {data.destination_station})
          </div>
        </div>

        <div style={{ textAlign: 'right' }}>
          <div style={{ fontSize: '11px', fontWeight: 800, color: '#e2e8f0', background: 'rgba(255,255,255,0.06)', padding: '3px 8px', borderRadius: '6px' }}>
            {data.chart_status}
          </div>
          {data.confirmation_probability && (
            <div style={{ fontSize: '11px', color: '#34d399', fontWeight: 700, marginTop: '3px' }}>
              Confirm: {data.confirmation_probability}
            </div>
          )}
        </div>
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
        {data.passengers.map((p, idx) => (
          <div
            key={idx}
            style={{
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              background: 'rgba(7, 12, 22, 0.6)',
              padding: '8px 12px',
              borderRadius: '8px',
              border: '1px solid rgba(255,255,255,0.05)',
              fontSize: '12px'
            }}
          >
            <span style={{ color: '#cbd5e1' }}>Passenger {p.passenger_number}</span>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <span style={{ fontSize: '11px', color: '#64748b' }}>Booked: {p.booking_status}</span>
              <span style={{ fontWeight: 800, color: '#34d399', background: 'rgba(16,185,129,0.1)', padding: '2px 8px', borderRadius: '4px', border: '1px solid rgba(16,185,129,0.3)' }}>
                {p.current_status}
              </span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
