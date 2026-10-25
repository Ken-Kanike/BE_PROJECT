import React from 'react';
import { CheckCircle2, AlertCircle, ArrowRight } from 'lucide-react';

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
          <div style={{ fontSize: '11px', color: '#94a3b8', marginTop: '2px', display: 'flex', alignItems: 'center', gap: '4px' }}>
            <span>{data.train_number} - {data.train_name}</span>
            <span>({data.source_station}</span>
            <ArrowRight size={11} />
            <span>{data.destination_station})</span>
          </div>
        </div>

        <div style={{ textAlign: 'right' }}>
          <div style={{ fontSize: '11px', fontWeight: 800, color: '#e2e8f0', background: 'rgba(255,255,255,0.06)', padding: '3px 8px', borderRadius: '6px' }}>
            {data.chart_status}
          </div>
          {data.confirmation_probability && (
            <div style={{ fontSize: '11px', color: '#34d399', fontWeight: 700, marginTop: '3px', display: 'flex', alignItems: 'center', justifyContent: 'flex-end', gap: '4px' }}>
              <CheckCircle2 size={11} />
              <span>Confirm: {data.confirmation_probability}</span>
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
              border: '1px solid rgba(255,255,255,0.06)',
              fontSize: '12px'
            }}
          >
            <div>
              <span style={{ color: '#94a3b8', marginRight: '6px', fontWeight: 600 }}>Passenger {p.passenger_number}</span>
              <span style={{ color: '#38bdf8', fontWeight: 700 }}>{p.current_status}</span>
            </div>

            <div style={{ textAlign: 'right' }}>
              {p.coach ? (
                <span style={{ background: 'rgba(56, 189, 248, 0.15)', color: '#38bdf8', padding: '2px 8px', borderRadius: '4px', fontWeight: 800 }}>
                  Coach {p.coach} / Berth {p.berth} ({p.berth_type || 'LB'})
                </span>
              ) : (
                <span style={{ color: '#fbbf24', fontSize: '11px' }}>WL - Seat Allotted on Chart</span>
              )}
            </div>
          </div>
        ))}
      </div>

      <div className="card-footer">
        <span>Class: {data.travel_class}</span>
        <span>Date: {data.journey_date}</span>
      </div>
    </div>
  );
};
