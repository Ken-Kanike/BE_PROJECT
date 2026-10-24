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
    <div className="glass-card rounded-2xl p-4 mt-3 border border-indigo-500/30 shadow-2xl">
      <div className="flex justify-between items-center border-b border-slate-700/60 pb-2.5 mb-3">
        <div>
          <span className="text-[11px] font-bold px-2 py-0.5 rounded-full bg-indigo-500/20 text-indigo-300 border border-indigo-500/30">
            TRAIN SEARCH
          </span>
          <h3 className="text-sm font-bold text-slate-100 mt-1">
            {data.source_station} ➔ {data.destination_station}
          </h3>
        </div>
        <div className="text-xs text-slate-400 bg-slate-900/60 px-2.5 py-1 rounded-lg border border-slate-800">
          📅 {data.journey_date}
        </div>
      </div>

      <div className="space-y-2.5">
        {data.trains.map((t, idx) => (
          <div
            key={idx}
            className="p-3 rounded-xl bg-slate-900/70 border border-slate-800 hover:border-slate-700 transition-all flex flex-col sm:flex-row justify-between sm:items-center gap-2"
          >
            <div>
              <div className="flex items-center gap-2">
                <span className="text-xs font-bold text-sky-400">#{t.train_number}</span>
                <span className="text-xs font-semibold text-slate-200">{t.train_name}</span>
              </div>
              <div className="flex items-center gap-3 text-xs text-slate-400 mt-1.5">
                <span className="text-slate-200 font-medium">{t.departure_time}</span>
                <span>➔</span>
                <span className="text-slate-200 font-medium">{t.arrival_time}</span>
                <span className="text-[11px] bg-slate-800 px-1.5 py-0.5 rounded text-slate-400">
                  ⏱️ {t.duration}
                </span>
              </div>
            </div>

            <div className="flex items-center gap-1.5 flex-wrap">
              {(t.classes || ['3A', '2A', 'SL']).map((cls, cIdx) => (
                <span
                  key={cIdx}
                  className="px-2 py-0.5 text-[10px] font-bold rounded bg-blue-500/10 text-sky-300 border border-blue-500/20"
                >
                  {cls}
                </span>
              ))}
              <a
                href={`https://www.irctc.co.in/nget/booking?trainNo=${t.train_number}&source=${data.source_station}&destination=${data.destination_station}&journeyDate=${data.journey_date}`}
                target="_blank"
                rel="noreferrer"
                className="ml-1 px-2.5 py-1 text-[11px] font-bold bg-blue-600 hover:bg-blue-500 text-white rounded-lg transition-colors"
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
