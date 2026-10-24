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
    <div className="railway-card" style={{ borderColor: 'rgba(168, 85, 247, 0.35)' }}>
      <div className="card-header">
        <div>
          <span className="card-tag" style={{ background: 'rgba(168, 85, 247, 0.15)', color: '#c084fc', borderColor: 'rgba(168, 85, 247, 0.3)' }}>
            Official IRCTC Policy (RAG)
          </span>
          <div className="card-title">{data.title}</div>
          <div style={{ fontSize: '11px', color: '#94a3b8', marginTop: '2px' }}>{data.section}</div>
        </div>
        <div style={{ fontSize: '11px', color: '#c084fc', background: 'rgba(168, 85, 247, 0.1)', padding: '3px 8px', borderRadius: '6px', border: '1px solid rgba(168, 85, 247, 0.25)' }}>
          Score: {(data.similarity * 100).toFixed(0)}%
        </div>
      </div>

      <div style={{ background: 'rgba(7, 12, 22, 0.6)', padding: '12px', borderRadius: '10px', border: '1px solid rgba(255,255,255,0.06)', fontSize: '12px', lineHeight: 1.6, color: '#e2e8f0' }}>
        <p>{data.official_rule_summary}</p>

        {expanded && (
          <div style={{ marginTop: '10px', paddingTop: '10px', borderTop: '1px solid rgba(255,255,255,0.08)', fontFamily: 'monospace', fontSize: '11px', color: '#cbd5e1', whiteSpace: 'pre-wrap' }}>
            {data.full_clause}
          </div>
        )}
      </div>

      <div className="card-footer">
        <span>Doc: {data.document_source}</span>
        <button
          onClick={() => setExpanded(!expanded)}
          style={{ background: 'transparent', border: 'none', color: '#38bdf8', fontSize: '11px', fontWeight: 700, cursor: 'pointer' }}
        >
          {expanded ? '▲ Hide clause' : '▼ View full official clause'}
        </button>
      </div>
    </div>
  );
};
