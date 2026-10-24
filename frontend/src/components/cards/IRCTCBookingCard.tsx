import React from 'react';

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
    <div className="glass-card rounded-2xl p-4 mt-3 border border-orange-500/30 shadow-2xl">
      <div className="flex justify-between items-start border-b border-slate-700/60 pb-3 mb-3">
        <div>
          <span className="text-[11px] font-bold px-2 py-0.5 rounded-full bg-orange-500/20 text-orange-300 border border-orange-500/30">
            OFFICIAL IRCTC BOOKING
          </span>
          <h3 className="text-base font-bold text-slate-100 mt-1">
            #{data.train_number} - {data.train_name}
          </h3>
          <p className="text-xs text-slate-400 mt-0.5">
            {data.source_code} ➔ {data.destination_code} | Date: {data.journey_date}
          </p>
        </div>
        <div className="text-right">
          <span className="text-xs font-bold px-2 py-1 rounded bg-slate-800 text-sky-400 border border-slate-700">
            Class: {data.travel_class} ({data.quota})
          </span>
        </div>
      </div>

      <div className="bg-slate-900/60 p-3 rounded-xl border border-slate-800 mb-3 text-xs text-slate-300">
        <p className="flex items-center gap-2">
          <span>🔒</span> Verified Deep-Link: Opens official IRCTC e-ticketing checkout with pre-selected journey details.
        </p>
      </div>

      <a
        href={data.booking_url}
        target="_blank"
        rel="noreferrer"
        className="w-full py-2.5 px-4 rounded-xl font-bold text-sm bg-gradient-to-r from-orange-600 to-amber-600 hover:from-orange-500 hover:to-amber-500 text-white flex items-center justify-center gap-2 shadow-lg shadow-orange-950/40 transition-all active:scale-[0.99]"
      >
        <span>Proceed to Official IRCTC Checkout</span>
        <span>➔</span>
      </a>
    </div>
  );
};
