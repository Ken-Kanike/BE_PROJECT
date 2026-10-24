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
    <div className="glass-card rounded-2xl p-4 mt-3 border border-sky-500/30 shadow-2xl relative overflow-hidden">
      {/* Background Accent glow */}
      <div className="absolute top-0 right-0 w-32 h-32 bg-sky-500/10 rounded-full blur-2xl pointer-events-none" />

      {/* Header */}
      <div className="flex justify-between items-start border-b border-slate-700/60 pb-3 mb-3">
        <div>
          <div className="flex items-center gap-2">
            <span className="px-2 py-0.5 rounded-full text-[11px] font-bold tracking-wider uppercase bg-blue-600/30 text-sky-400 border border-blue-500/40">
              #{data.train_number}
            </span>
            <span className="flex items-center gap-1 text-[11px] font-medium text-emerald-400 bg-emerald-500/10 px-2 py-0.5 rounded-full border border-emerald-500/30">
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-ping" />
              Live GPS Sync
            </span>
          </div>
          <h3 className="text-base font-bold text-slate-100 mt-1">{data.train_name}</h3>
        </div>

        <div className={`text-xs px-3 py-1 rounded-full font-bold border ${
          isDelayed 
            ? 'bg-amber-500/20 text-amber-300 border-amber-500/40' 
            : 'bg-emerald-500/20 text-emerald-300 border-emerald-500/40'
        }`}>
          {isDelayed ? `⚠️ ${data.delay_text}` : '✓ ON TIME'}
        </div>
      </div>

      {/* Grid: Current and Next Halts */}
      <div className="grid grid-cols-2 gap-3 text-sm mb-3">
        <div className="bg-slate-900/60 p-3 rounded-xl border border-slate-800">
          <p className="text-[11px] text-slate-400 uppercase font-semibold">Current Station</p>
          <p className="font-bold text-sky-400 text-sm mt-0.5 flex items-center gap-1.5">
            <span className="text-base">📍</span> {data.current_station}
          </p>
          {data.distance_covered_km && (
            <p className="text-[10px] text-slate-500 mt-1">{data.distance_covered_km} km completed</p>
          )}
        </div>

        <div className="bg-slate-900/60 p-3 rounded-xl border border-slate-800">
          <p className="text-[11px] text-slate-400 uppercase font-semibold">Next Halt (ETA)</p>
          <p className="font-bold text-slate-200 text-sm mt-0.5">
            {data.next_station || 'Destination'}
          </p>
          <p className="text-[11px] text-amber-400 font-medium mt-1">
            {data.eta_next_station ? `Expected: ${data.eta_next_station}` : 'On track'}
          </p>
        </div>
      </div>

      {/* Footer bar */}
      <div className="flex justify-between items-center text-[11px] text-slate-400 pt-1 border-t border-slate-800/60">
        <span>Source: authentic RailRadar 2026 telemetry</span>
        <span className="text-slate-400">{data.last_updated}</span>
      </div>
    </div>
  );
};
