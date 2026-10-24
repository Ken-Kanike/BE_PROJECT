import React, { useState } from 'react';

interface PolicyCardProps {
  data: {
    query: string;
    similarity: number;
    policy_category: string;
    title: string;
    section: string;
    document_source: string;
    official_rule_summary: string;
    full_clause: string;
  };
}

export const PolicyCard: React.FC<PolicyCardProps> = ({ data }) => {
  const [expanded, setExpanded] = useState(false);

  return (
    <div className="glass-card rounded-2xl p-4 mt-3 border border-purple-500/30 shadow-2xl">
      <div className="flex justify-between items-start border-b border-slate-700/60 pb-2.5 mb-3">
        <div>
          <span className="text-[11px] font-bold px-2 py-0.5 rounded-full bg-purple-500/20 text-purple-300 border border-purple-500/30">
            OFFICIAL IRCTC POLICY
          </span>
          <h3 className="text-sm font-bold text-slate-100 mt-1">{data.title}</h3>
          <p className="text-xs text-slate-400">{data.section}</p>
        </div>
        <div className="text-[11px] font-medium text-purple-300 bg-purple-900/30 px-2 py-1 rounded-lg border border-purple-700/40">
          Match: {(data.similarity * 100).toFixed(0)}%
        </div>
      </div>

      <div className="bg-slate-900/70 p-3 rounded-xl border border-slate-800 text-xs text-slate-200 leading-relaxed">
        <p>{data.official_rule_summary}</p>

        {expanded && (
          <div className="mt-3 pt-3 border-t border-slate-800 text-slate-300 text-[11px] whitespace-pre-line font-mono bg-black/40 p-2.5 rounded-lg">
            {data.full_clause}
          </div>
        )}
      </div>

      <div className="flex justify-between items-center text-[10px] text-slate-400 mt-2.5 pt-1">
        <span>Doc: {data.document_source}</span>
        <button
          onClick={() => setExpanded(!expanded)}
          className="text-sky-400 hover:text-sky-300 underline font-semibold transition-colors"
        >
          {expanded ? 'Hide full clause ▲' : 'View full official clause ▼'}
        </button>
      </div>
    </div>
  );
};
