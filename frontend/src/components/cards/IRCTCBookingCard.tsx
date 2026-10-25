import React from 'react';
import { Lock, ArrowRight, ExternalLink } from 'lucide-react';

interface IRCTCBookingCardProps {
  data: {
    train_number: string;
    train_name: string;
    source_code: string;
    destination_code: string;
    journey_date: string;
    travel_class: string;
    quota: string;
    booking_url: string;
  };
}

export const IRCTCBookingCard: React.FC<IRCTCBookingCardProps> = ({ data }) => {
  return (
    <div className="railway-card" style={{ borderColor: 'rgba(234, 88, 12, 0.4)' }}>
      <div className="card-header">
        <div>
          <span className="card-tag" style={{ background: 'rgba(234, 88, 12, 0.15)', color: '#fb923c', borderColor: 'rgba(234, 88, 12, 0.3)' }}>
            Official IRCTC Checkout
          </span>
          <div className="card-title">#{data.train_number} - {data.train_name}</div>
          <div style={{ fontSize: '11px', color: '#94a3b8', marginTop: '2px' }}>
            {data.source_code} to {data.destination_code} | Date: {data.journey_date}
          </div>
        </div>
        <div>
          <span style={{ fontSize: '11px', fontWeight: 700, padding: '3px 8px', borderRadius: '6px', background: 'rgba(255,255,255,0.06)', color: '#38bdf8' }}>
            Class: {data.travel_class} ({data.quota})
          </span>
        </div>
      </div>

      <div style={{ display: 'flex', alignItems: 'center', gap: '8px', background: 'rgba(7, 12, 22, 0.6)', padding: '10px 12px', borderRadius: '10px', fontSize: '11px', color: '#cbd5e1', marginBottom: '8px' }}>
        <Lock size={14} style={{ color: '#34d399', flexShrink: 0 }} />
        <span>Verified Deep-Link: Opens official IRCTC portal with pre-selected train, date, and stations.</span>
      </div>

      <a
        href={data.booking_url}
        target="_blank"
        rel="noreferrer"
        className="booking-cta-btn"
      >
        <span>Proceed to Official IRCTC Checkout</span>
        <ExternalLink size={14} />
      </a>
    </div>
  );
};
