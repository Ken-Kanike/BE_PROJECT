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
    <div className="glass-card rounded-2xl p-4 mt-3 border border-emerald-500/30 shadow-2xl">
      <div className="flex justify-between items-start border-b border-slate-700/60 pb-3 mb-3">
        <div>
          <span className="text-[11px] font-bold px-2 py-0.5 rounded-full bg-emerald-500/20 text-emerald-300 border border-emerald-500/30">
            PNR #{data.pnr_number}
          </span>
          <h3 className="text-sm font-bold text-slate-100 mt-1">
            {data.train_number} - {data.train_name}
          </h3>
          <p className="text-xs text-slate-400 mt-0.5">
            {data.source_station} ➔ {data.destination_station} | Class: {data.travel_class}
          </p>
        </div>

        <div className="text-right">
          <div className="text-xs font-bold px-2.5 py-1 rounded-full bg-slate-800 text-slate-200 border border-slate-700">
            {data.chart_status}
          </div>
          {data.confirmation_probability && (
            <p className="text-[11px] text-emerald-400 font-semibold mt-1">
              Confirm Chance: {data.confirmation_probability}
            </p>
          )}
        </div>
      </div>

      <div className="space-y-2">
        <p className="text-[11px] text-slate-400 font-semibold uppercase">Passenger Status</p>
        {data.passengers.map((p, idx) => (
          <div
            key={idx}
            className="flex justify-between items-center bg-slate-900/60 p-2.5 rounded-xl border border-slate-800 text-xs"
          >
            <span className="font-medium text-slate-300">Passenger {p.passenger_number}</span>
            <div className="flex items-center gap-2">
              <span className="text-slate-400 text-[11px]">Booking: {p.booking_status}</span>
              <span className="font-bold text-emerald-400 bg-emerald-500/10 px-2 py-0.5 rounded border border-emerald-500/30">
                {p.current_status}
              </span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
