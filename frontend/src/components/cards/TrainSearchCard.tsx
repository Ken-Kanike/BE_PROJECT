import React from 'react';

interface TrainItem {
  train_number: string;
  train_name: string;
  departure_time: string;
  arrival_time: string;
  duration: string;
  from_station: string;
  to_station: string;
  classes?: string[];
}

interface TrainSearchCardProps {
  data: {
    source_station: string;
    destination_station: string;
    journey_date: string;
    trains: TrainItem[];
  };
}

export const TrainSearchCard: React.FC<TrainSearchCardProps> = ({ data }) => {
  return (
    <div className="railway-card">
      <div className="card-header">
        <div>
          <span className="card-tag">Route Search</span>
          <div className="card-title">
            {data.source_station} ➔ {data.destination_station}
          </div>
        </div>
        <div style={{ fontSize: '11px', color: '#94a3b8', background: 'rgba(0,0,0,0.4)', padding: '4px 10px', borderRadius: '8px' }}>
          📅 {data.journey_date}
        </div>
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
        {data.trains.map((t, idx) => (
          <div key={idx} className="train-item-row">
            <div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                <span style={{ fontSize: '12px', fontWeight: 800, color: '#38bdf8' }}>#{t.train_number}</span>
                <span style={{ fontSize: '12px', fontWeight: 700, color: '#f1f5f9' }}>{t.train_name}</span>
              </div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '10px', fontSize: '11px', color: '#94a3b8', marginTop: '4px' }}>
                <span style={{ color: '#ffffff', fontWeight: 600 }}>{t.departure_time}</span>
                <span>➔</span>
                <span style={{ color: '#ffffff', fontWeight: 600 }}>{t.arrival_time}</span>
                <span style={{ background: 'rgba(255,255,255,0.06)', padding: '2px 6px', borderRadius: '4px' }}>
                  ⏱️ {t.duration}
                </span>
              </div>
            </div>

            <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
              {(t.classes || ['3A', '2A', 'SL']).map((cls, cIdx) => (
                <span key={cIdx} className="class-pill">{cls}</span>
              ))}
              <a
                href={`https://www.irctc.co.in/nget/booking?trainNo=${t.train_number}&source=${data.source_station}&destination=${data.destination_station}&journeyDate=${data.journey_date}`}
                target="_blank"
                rel="noreferrer"
                className="book-btn-sm"
              >
                Book
              </a>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
