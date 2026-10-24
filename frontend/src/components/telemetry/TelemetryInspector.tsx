import React from 'react';
import { PipelineTelemetry } from '../../hooks/useChatStream';

interface TelemetryInspectorProps {
  telemetry: PipelineTelemetry;
  isStreaming: boolean;
}

const AGENTS = [
  { name: 'RailwayOrchestratorSupervisor', role: 'State Graph & Memory Manager' },
  { name: 'SafetyGuardrailAgent', role: 'Prompt Safety & Scope Defense' },
  { name: 'SLMDispatcherAgent', role: 'TinyLlama-1.1B LoRA (Indic NLU)' },
  { name: 'RailRadarLiveAgent', role: 'Live GPS Running & Delays' },
  { name: 'PNRPredictiveAgent', role: 'PNR & RAC Confirmation %' },
  { name: 'PolicyRAGAgent', role: 'Semantic Vector Policy Search' },
  { name: 'IRCTCBookingAgent', role: 'Official Booking Deep-Link' },
  { name: 'MultilingualSynthesizerAgent', role: '7-Language NLG Formatter' },
];

export const TelemetryInspector: React.FC<TelemetryInspectorProps> = ({ telemetry, isStreaming }) => {
  return (
    <div className="telemetry-pane">
      {/* Top Banner Card */}
      <div className="telemetry-header-card">
        <div className="telemetry-header-title">
          <h2>
            <span className="pulse-dot" />
            <span>Agent Swarm Telemetry</span>
          </h2>
          <span className="model-tag">TinyLlama-1.1B QLoRA</span>
        </div>
        <p style={{ fontSize: '11px', color: '#94a3b8', marginTop: '4px' }}>
          Real-time state graph telemetry streamed over Server-Sent Events (SSE).
        </p>
      </div>

      {/* 5-Step Pipeline Stepper */}
      <div className="stepper-card">
        <div className="stepper-heading">Pipeline Execution Stepper</div>

        <div>
          {[
            { step: 1, label: 'Memory & State Recall', agent: 'Supervisor' },
            { step: 2, label: 'Safety & Guardrail Evaluation', agent: 'Guardrail' },
            { step: 3, label: 'Neural SLM Action Planning', agent: 'SLM Dispatcher' },
            { step: 4, label: 'Specialist Worker Execution', agent: 'Worker Agent' },
            { step: 5, label: 'Multilingual Synthesis & Cards', agent: 'Synthesizer' },
          ].map((s) => {
            const isActive = telemetry.step === s.step && isStreaming;
            const isCompleted = telemetry.step > s.step || (telemetry.step === 5 && !isStreaming);

            return (
              <div key={s.step} className="step-node">
                <div
                  className={`step-circle ${
                    isActive ? 'active' : isCompleted ? 'done' : 'idle'
                  }`}
                >
                  {isCompleted && !isActive ? '✓' : s.step}
                </div>
                <div className="step-meta">
                  <div className="step-title">
                    <span>{s.label}</span>
                    <span className="step-agent-name">[{s.agent}]</span>
                  </div>
                  {isActive && telemetry.message && (
                    <div className="step-msg">{telemetry.message}</div>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Code Inspector Box */}
      <div className="inspector-card">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px' }}>
          <div className="stepper-heading" style={{ margin: 0 }}>SLM Action Schema</div>
          {telemetry.elapsedMs && (
            <span style={{ fontSize: '10px', color: '#34d399', fontWeight: 700, fontFamily: 'monospace' }}>
              ⚡ {telemetry.elapsedMs} ms
            </span>
          )}
        </div>

        <div className="code-box">
          {telemetry.parsedTool ? (
            <pre style={{ margin: 0, whiteSpace: 'pre-wrap' }}>
              {JSON.stringify(telemetry.parsedTool, null, 2)}
            </pre>
          ) : (
            <div style={{ color: '#475569', textAlign: 'center', padding: '24px 0' }}>
              <div>Awaiting user query...</div>
              <div style={{ fontSize: '10px', marginTop: '4px' }}>JSON action tokens will render here in real time.</div>
            </div>
          )}
        </div>
      </div>

      {/* 8-Agent Swarm Grid */}
      <div className="stepper-card">
        <div className="stepper-heading">8-Agent Swarm Matrix</div>
        <div className="swarm-grid">
          {AGENTS.map((a, idx) => {
            const isAgentActive = telemetry.agent === a.name && isStreaming;

            return (
              <div key={idx} className={`agent-card ${isAgentActive ? 'active' : ''}`}>
                <div className="agent-name">
                  <span className="agent-dot" />
                  <span style={{ overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                    {a.name.replace('Agent', '')}
                  </span>
                </div>
                <div className="agent-role">{a.role}</div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};
