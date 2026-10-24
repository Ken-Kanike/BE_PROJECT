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
    <div className="h-full flex flex-col p-4 space-y-4 overflow-y-auto">
      {/* Top Banner */}
      <div className="glass-panel rounded-2xl p-4 border border-sky-500/20">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <span className="w-2.5 h-2.5 rounded-full bg-emerald-400 animate-pulse" />
            <h2 className="text-sm font-bold tracking-wide uppercase text-slate-100">
              Multi-Agent Swarm Telemetry
            </h2>
          </div>
          <span className="text-[11px] font-mono px-2 py-0.5 rounded bg-sky-950/60 text-sky-400 border border-sky-500/30">
            TinyLlama-1.1B QLoRA
          </span>
        </div>
        <p className="text-xs text-slate-400 mt-1">
          Real-time state graph telemetry streamed over Server-Sent Events (SSE).
        </p>
      </div>

      {/* 5-Step Pipeline Stepper */}
      <div className="glass-panel rounded-2xl p-4 border border-slate-800">
        <h3 className="text-xs font-bold uppercase tracking-wider text-slate-400 mb-3">
          Pipeline Execution Stepper
        </h3>

        <div className="space-y-3">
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
              <div key={s.step} className="flex items-start gap-3 text-xs">
                <div
                  className={`w-6 h-6 rounded-full flex items-center justify-center font-bold text-[11px] transition-all ${
                    isActive
                      ? 'bg-sky-500 text-white animate-pulse shadow-lg shadow-sky-500/50'
                      : isCompleted
                      ? 'bg-emerald-500/20 text-emerald-400 border border-emerald-500/40'
                      : 'bg-slate-800 text-slate-500 border border-slate-700'
                  }`}
                >
                  {isCompleted && !isActive ? '✓' : s.step}
                </div>
                <div className="flex-1">
                  <div className="flex justify-between items-center">
                    <span className={`font-semibold ${isActive ? 'text-sky-300' : isCompleted ? 'text-slate-200' : 'text-slate-500'}`}>
                      {s.label}
                    </span>
                    <span className="text-[10px] text-slate-400 font-mono">[{s.agent}]</span>
                  </div>
                  {isActive && telemetry.message && (
                    <p className="text-[11px] text-sky-400/90 mt-0.5 animate-fadeIn">
                      {telemetry.message}
                    </p>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Real-time Extracted Tool JSON */}
      <div className="glass-panel rounded-2xl p-4 border border-slate-800 flex-1 flex flex-col min-h-[160px]">
        <div className="flex justify-between items-center mb-2">
          <h3 className="text-xs font-bold uppercase tracking-wider text-slate-400">
            SLM Emitted Action Schema
          </h3>
          {telemetry.elapsedMs && (
            <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-emerald-950/60 text-emerald-400 border border-emerald-500/30">
              ⚡ {telemetry.elapsedMs} ms
            </span>
          )}
        </div>

        <div className="bg-slate-950/80 rounded-xl p-3 border border-slate-800/80 font-mono text-[11px] flex-1 overflow-x-auto text-sky-300 leading-relaxed">
          {telemetry.parsedTool ? (
            <pre className="whitespace-pre-wrap">
              {JSON.stringify(telemetry.parsedTool, null, 2)}
            </pre>
          ) : (
            <div className="text-slate-600 flex flex-col items-center justify-center h-full gap-1">
              <span>Waiting for next query...</span>
              <span className="text-[10px]">Strict JSON actions will appear here in real time.</span>
            </div>
          )}
        </div>
      </div>

      {/* 8-Agent Swarm Matrix */}
      <div className="glass-panel rounded-2xl p-3 border border-slate-800">
        <h3 className="text-[11px] font-bold uppercase tracking-wider text-slate-400 mb-2">
          Agent Swarm Architecture (8 Micro-Agents)
        </h3>

        <div className="grid grid-cols-2 gap-2 text-[10px]">
          {AGENTS.map((a, idx) => {
            const isAgentActive = telemetry.agent === a.name && isStreaming;

            return (
              <div
                key={idx}
                className={`p-2 rounded-xl border transition-all ${
                  isAgentActive
                    ? 'bg-sky-500/20 border-sky-500/60 shadow-md shadow-sky-500/20 text-sky-200'
                    : 'bg-slate-900/50 border-slate-800/60 text-slate-400'
                }`}
              >
                <div className="flex items-center gap-1.5 font-bold truncate">
                  <span className={`w-1.5 h-1.5 rounded-full ${isAgentActive ? 'bg-sky-400 animate-ping' : 'bg-slate-600'}`} />
                  <span className="truncate">{a.name}</span>
                </div>
                <div className="text-[9px] text-slate-500 truncate mt-0.5">{a.role}</div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};
