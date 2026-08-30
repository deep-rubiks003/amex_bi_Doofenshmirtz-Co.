'use client';

import React, { useState, useEffect } from 'react';
import { checkLlmHealth, LlmHealthResult, queryCopilot, sendFeedback } from '../lib/api';
import { CopilotMessage, Persona } from '../types';
import { Sparkles, Terminal, Activity, FileText, CheckCircle2, AlertTriangle, AlertCircle, ThumbsUp, ThumbsDown, Database, Cpu, Play, XCircle } from 'lucide-react';
import { clsx } from 'clsx';
import { twMerge } from 'tailwind-merge';

function cn(...inputs: (string | undefined | null | false)[]) {
  return twMerge(clsx(inputs));
}

const PERSONA_COPY: Record<Persona, { title: string; focus: string; scope: string }> = {
  Executive: { title: 'Chief Revenue Officer', focus: 'Financial impact & strategic decisions', scope: 'All cities' },
  Analyst: { title: 'Data Analyst', focus: 'Method, lineage & reproducibility', scope: 'All cities' },
  'Ops Manager': { title: 'Regional Operations Manager', focus: 'City operations & partner levers', scope: '3 authorized cities' },
};

const renderInline = (text: string) => text.split(/(\*\*.*?\*\*|`.*?`)/g).map((part, index) => {
  if (part.startsWith('**') && part.endsWith('**')) return <strong key={index} className="font-bold text-gray-900">{part.slice(2, -2)}</strong>;
  if (part.startsWith('`') && part.endsWith('`')) return <code key={index} className="rounded bg-gray-100 px-1 py-0.5 font-mono text-[11px]">{part.slice(1, -1)}</code>;
  return <React.Fragment key={index}>{part}</React.Fragment>;
});

const MarkdownText = ({ content }: { content: string }) => {
  const lines = content.split('\n');
  const rendered: React.ReactNode[] = [];
  let index = 0;
  while (index < lines.length) {
    const line = lines[index];
    const nextLine = lines[index + 1] || '';
    if (line.trim().startsWith('|') && /^\s*\|?\s*:?-{3,}/.test(nextLine)) {
      const tableLines: string[] = [line];
      index += 2;
      while (index < lines.length && lines[index].trim().startsWith('|')) {
        tableLines.push(lines[index]);
        index += 1;
      }
      const cells = (tableLine: string) => tableLine.replace(/^\s*\|/, '').replace(/\|\s*$/, '').split('|').map((cell) => cell.trim());
      const headers = cells(tableLines[0]);
      rendered.push(
        <div key={`table-${index}`} className="my-3 overflow-x-auto rounded-lg border border-gray-200 bg-white">
          <table className="min-w-full text-left text-[11px]">
            <thead className="bg-gray-50 text-[10px] uppercase tracking-wide text-gray-500">
              <tr>{headers.map((header, cellIndex) => <th key={cellIndex} className="whitespace-nowrap px-3 py-2 font-bold">{renderInline(header)}</th>)}</tr>
            </thead>
            <tbody>{tableLines.slice(1).map((tableLine, rowIndex) => <tr key={rowIndex} className="border-t border-gray-100 align-top">
              {cells(tableLine).map((cell, cellIndex) => <td key={cellIndex} className="max-w-[220px] px-3 py-2 leading-relaxed text-gray-700">{renderInline(cell)}</td>)}
            </tr>)}</tbody>
          </table>
        </div>
      );
      continue;
    }
    if (!line.trim()) rendered.push(<div key={index} className="h-1" />);
    else {
      const heading = line.match(/^#{1,3}\s+(.*)$/);
      if (heading) rendered.push(<h3 key={index} className="mt-3 text-[14px] font-bold text-gray-900 first:mt-0">{renderInline(heading[1])}</h3>);
      else {
        const bullet = line.match(/^[-*]\s+(.*)$/);
        if (bullet) rendered.push(<div key={index} className="flex gap-2 text-[13px] leading-relaxed"><span className="text-blue-500">•</span><span>{renderInline(bullet[1])}</span></div>);
        else rendered.push(<p key={index} className="text-[13px] leading-relaxed">{renderInline(line)}</p>);
      }
    }
    index += 1;
  }
  return <div className="space-y-2">{rendered}</div>;
};

// Subscribe to a custom event to change persona from NotebookCanvas
export const emitPersonaChange = (persona: Persona) => {
  if (typeof window !== 'undefined') {
    window.dispatchEvent(new CustomEvent('persona-change', { detail: persona }));
  }
};

const ReasoningLog = ({ msg }: { msg: CopilotMessage }) => {
  if (!msg.reasoningSteps || msg.reasoningSteps.length === 0) return null;
  
  return (
    <div className="mt-5 mb-4">
      <div className="text-[10px] uppercase font-bold tracking-widest text-gray-400 mb-2 flex items-center gap-1.5">
        <Activity className="w-3 h-3" /> Trace Logic
      </div>
      <div className="border-l-2 border-gray-100 pl-3 space-y-2">
        {msg.reasoningSteps.map((step, idx) => (
          <div key={idx} className="text-[12px] text-gray-500 font-medium">
            {step}
          </div>
        ))}
        {msg.telemetry && (
          <div className="text-[11px] text-gray-400 font-mono mt-3 pt-3 border-t border-gray-50 flex items-center gap-4">
            <span className="flex items-center gap-1.5" title="Engine Used">
              <Cpu className="w-3 h-3" /> {msg.telemetry.engineUsed}
            </span>
            <span className="w-1 h-1 rounded-full bg-gray-300" />
            <span title="Latency">{msg.telemetry.latencyMs}ms</span>
            <span className="w-1 h-1 rounded-full bg-gray-300" />
            <span title="Tokens">{msg.telemetry.tokens} tok</span>
            <span className="w-1 h-1 rounded-full bg-gray-300" />
            <span title="Cost">${msg.telemetry.costUsd}</span>
          </div>
        )}
      </div>
    </div>
  );
};

export default function RightCopilot() {
  const [input, setInput] = useState('');
  const [messages, setMessages] = useState<CopilotMessage[]>([]);
  const [isTyping, setIsTyping] = useState(false);
  const [activePersona, setActivePersona] = useState<Persona>('Executive');
  const [healthMessage, setHealthMessage] = useState('Reply with exactly: OK');
  const [healthResult, setHealthResult] = useState<LlmHealthResult | null>(null);
  const [healthLoading, setHealthLoading] = useState(false);

  const loadLiveAnalysis = async (selectedPersona: Persona, query = '') => {
    setIsTyping(true);
    try {
      const result = await queryCopilot(query || 'Summarize the most important marketplace movement.', selectedPersona);
      const insight = result.deterministic_insight;
      const drivers = Array.isArray(insight.top_drivers) ? insight.top_drivers as Array<Record<string, string>> : [];
      const liveMessage: CopilotMessage = {
        id: `live-${Date.now()}`,
        role: 'system',
        content: result.narrative,
        timestamp: new Date().toISOString(),
        confidence: insight.confidence === 'High' ? 'High' : insight.confidence === 'Medium' ? 'Medium' : 'Insufficient Evidence',
        reasoningSteps: [
          `Analyzed ${result.kpi} with deterministic SQL/statistics.`,
          'Applied persona access policy before analysis.',
          'Generated narrative from structured evidence using the LLM.',
          query ? `User request: ${query}` : 'Initial marketplace analysis',
        ],
        drivers: drivers.map((driver) => ({
          name: `${driver.driver || 'Driver'}: ${driver.value || ''}`,
          impactScore: 0.5,
          description: `${driver.sub_drivers || ''} ${driver.impact || ''}`.trim(),
        })),
        actions: drivers.length ? [{ title: `Validate ${drivers[0].value || 'the leading driver'}`, lever: 'Operational review', impact: 'Evidence-backed next step' }] : [],
        sources: ['SQLite source records', 'Semantic KPI contract'],
        telemetry: {
          latencyMs: Number(result.telemetry.latency_seconds ?? 0) * 1000,
          tokens: Number(result.telemetry.estimated_tokens ?? 0),
          engineUsed: result.telemetry.used_llm ? 'LLM Synthesis' : 'Deterministic: SQL',
          costUsd: result.telemetry.used_llm ? 0.001 : 0,
        },
      };
      setMessages((previous) => [...previous, liveMessage]);
    } catch (error) {
      setMessages((previous) => [...previous, {
        id: `error-${Date.now()}`,
        role: 'system',
        content: error instanceof Error ? error.message : 'Live analysis is unavailable. Start FastAPI and try again.',
        timestamp: new Date().toISOString(),
        confidence: 'Insufficient Evidence',
      }]);
    } finally {
      setIsTyping(false);
    }
  };

  const runHealthCheck = async () => {
    setHealthLoading(true);
    setHealthResult(null);
    try {
      setHealthResult(await checkLlmHealth(healthMessage));
    } catch (error) {
      setHealthResult({
        ok: false,
        status: 'connection_error',
        message: error instanceof Error ? error.message : 'Could not reach the backend.',
        model: 'gemini-3.6-flash',
        latency_ms: 0,
      });
    } finally {
      setHealthLoading(false);
    }
  };

  useEffect(() => {
    const initialLoad = window.setTimeout(() => void loadLiveAnalysis('Executive'), 0);
    const handlePersonaChange = (e: Event) => {
      const p = (e as CustomEvent<Persona>).detail;
      setActivePersona(p);
      setMessages([]);
      void loadLiveAnalysis(p);
    };
    window.addEventListener('persona-change', handlePersonaChange);
    return () => {
      window.clearTimeout(initialLoad);
      window.removeEventListener('persona-change', handlePersonaChange);
    };
  }, []);

  const handleSubmit = (cmd: string) => {
    if (!cmd.trim()) return;
    const userMsg: CopilotMessage = {
      id: Date.now().toString(),
      role: 'user',
      content: cmd,
      timestamp: new Date().toISOString(),
      confidence: 'High' // N/A
    };
    setMessages(prev => [...prev, userMsg]);
    setInput('');
    void loadLiveAnalysis(activePersona, cmd);
  };

  return (
    <div className="w-[380px] h-screen bg-white border-l border-gray-200 flex flex-col shadow-[-4px_0_24px_-8px_rgba(0,0,0,0.02)]">
      {/* Header */}
      <div className="p-5 border-b border-gray-100 flex items-center justify-between bg-white z-10 relative">
        <div className="flex items-center gap-2.5">
          <div className="w-7 h-7 rounded-md bg-gray-50 border border-gray-200 text-gray-700 flex items-center justify-center shadow-sm">
            <FileText className="w-4 h-4" strokeWidth={2} />
          </div>
          <h2 className="font-semibold text-[13px] text-gray-900 tracking-tight">Analysis Engine</h2>
        </div>
        <div className="px-2 py-0.5 rounded text-[10px] font-bold bg-gray-50 text-gray-500 border border-gray-200 flex items-center gap-1.5">
          <span className={cn("w-1.5 h-1.5 rounded-full", healthResult?.ok ? "bg-emerald-500" : healthResult ? "bg-red-500" : "bg-gray-300")}></span>
          {healthResult?.ok ? 'LLM healthy' : healthResult ? 'LLM issue' : 'LLM not checked'}
        </div>
      </div>

      <div className="border-b border-gray-100 bg-gray-50/80 px-5 py-3">
        <div className="flex items-center justify-between gap-3">
          <div><div className="text-[10px] font-bold uppercase tracking-widest text-gray-400">Answering as</div><div className="mt-0.5 text-[12px] font-bold text-gray-900">{PERSONA_COPY[activePersona].title}</div></div>
          <span className="rounded-md border border-gray-200 bg-white px-2 py-1 text-[10px] font-semibold text-gray-500">{PERSONA_COPY[activePersona].scope}</span>
        </div>
        <div className="mt-1 text-[10px] text-gray-500">{PERSONA_COPY[activePersona].focus}</div>
      </div>

      {/* Basic LLM health check */}
      <div className="px-4 py-3 border-b border-gray-100 bg-[#fbfcfe]">
        <div className="flex items-center justify-between mb-2">
          <div>
            <div className="text-[11px] font-bold text-gray-800">LLM Health Check</div>
            <div className="text-[10px] text-gray-400 mt-0.5">Tests the server-side Google Gemini connection</div>
          </div>
          <Activity className="w-3.5 h-3.5 text-gray-400" />
        </div>
        <div className="flex gap-2">
          <input
            value={healthMessage}
            onChange={(e) => setHealthMessage(e.target.value)}
            aria-label="LLM test message"
            className="min-w-0 flex-1 rounded-md border border-gray-200 bg-white px-2.5 py-1.5 text-[11px] text-gray-800 outline-none focus:border-blue-400 focus:ring-2 focus:ring-blue-100"
          />
          <button
            onClick={runHealthCheck}
            disabled={healthLoading || !healthMessage.trim()}
            className="inline-flex items-center gap-1 rounded-md bg-gray-900 px-2.5 py-1.5 text-[10px] font-bold text-white transition hover:bg-gray-700 disabled:cursor-not-allowed disabled:opacity-50"
          >
            <Play className="w-3 h-3" /> {healthLoading ? 'Testing…' : 'Test'}
          </button>
        </div>
        {healthResult && (
          <div className={cn("mt-2 rounded-md border px-2.5 py-2 text-[10px]", healthResult.ok ? "border-emerald-100 bg-emerald-50 text-emerald-800" : "border-red-100 bg-red-50 text-red-800")}>
            <div className="flex items-center gap-1.5 font-bold">
              {healthResult.ok ? <CheckCircle2 className="w-3 h-3" /> : <XCircle className="w-3 h-3" />}
              {healthResult.ok ? 'Request succeeded' : healthResult.status.replace('_', ' ')}
              <span className="ml-auto font-mono font-medium">{healthResult.latency_ms}ms</span>
            </div>
            <div className="mt-1 break-words opacity-80">{healthResult.message}</div>
            <div className="mt-1 font-mono opacity-60">{healthResult.model}</div>
          </div>
        )}
      </div>

      {/* Structured Log */}
      <div className="flex-1 overflow-y-auto p-5 custom-scrollbar space-y-8">
        {messages.map((msg) => (
          <div key={msg.id} className="border-b border-gray-100 pb-8 last:border-0">
            {msg.role === 'user' ? (
              <div className="text-[14px] font-semibold text-gray-900 flex items-start gap-2">
                <span className="text-gray-300 mt-0.5">/</span> {msg.content}
              </div>
            ) : (
              <div className="animate-in">
                
                {/* Confidence Badge */}
                <div className="flex items-center gap-2 mb-3">
                  {msg.confidence === 'High' && <span className="flex items-center gap-1 px-2 py-0.5 rounded-md text-[10px] font-bold bg-blue-50 text-blue-700 border border-blue-100"><CheckCircle2 className="w-3 h-3" /> High Confidence</span>}
                  {msg.confidence === 'Medium' && <span className="flex items-center gap-1 px-2 py-0.5 rounded-md text-[10px] font-bold bg-yellow-50 text-yellow-700 border border-yellow-100"><AlertTriangle className="w-3 h-3" /> Medium Confidence</span>}
                  {msg.confidence === 'Insufficient Evidence' && <span className="flex items-center gap-1 px-2 py-0.5 rounded-md text-[10px] font-bold bg-red-50 text-red-700 border border-red-100"><AlertCircle className="w-3 h-3" /> Abstaining</span>}
                </div>

                {/* Narrative */}
                <div className={cn("text-[13.5px] leading-relaxed font-medium mb-5", msg.confidence === 'Insufficient Evidence' ? "text-gray-500 italic" : "text-gray-800")}>
                  <MarkdownText content={msg.content} />
                </div>

                {/* Drivers */}
                {msg.drivers && msg.drivers.length > 0 && (
                  <div className="mb-5">
                    <div className="text-[10px] uppercase font-bold tracking-widest text-gray-400 mb-2">Primary Drivers</div>
                    <div className="space-y-2">
                      {msg.drivers.map((d, i) => (
                        <div key={i} className="bg-[#fafafa] border border-gray-100 rounded-lg p-3 shadow-sm">
                          <div className="flex justify-between items-center mb-1">
                            <span className="text-[12px] font-bold text-gray-900">{d.name}</span>
                            <span className="text-[11px] font-mono text-gray-500 bg-white px-1.5 py-0.5 rounded border border-gray-100">Impact: {d.impactScore}</span>
                          </div>
                          <div className="text-[11px] text-gray-500">{d.description}</div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* Actions */}
                {msg.actions && msg.actions.length > 0 && (
                  <div className="mb-5">
                    <div className="text-[10px] uppercase font-bold tracking-widest text-gray-400 mb-2">Recommended Actions</div>
                    <div className="space-y-2">
                      {msg.actions.map((a, i) => (
                        <div key={i} className="flex items-start gap-3 bg-white border border-gray-200 rounded-lg p-3 shadow-sm hover:shadow-apple transition-shadow cursor-pointer">
                          <div className="mt-0.5"><Sparkles className="w-3.5 h-3.5 text-blue-500" /></div>
                          <div>
                            <div className="text-[12px] font-bold text-gray-900">{a.title}</div>
                            <div className="text-[11px] text-gray-500 mt-0.5">Lever: {a.lever} &middot; <span className="text-emerald-600 font-medium">{a.impact}</span></div>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                <ReasoningLog msg={msg} />

                {/* Heterogeneous Sources */}
                {msg.sources && msg.sources.length > 0 && (
                  <div className="flex flex-wrap gap-2 mt-4">
                    {msg.sources.map(s => (
                      <span key={s} className="flex items-center gap-1 px-2 py-1 bg-gray-50 border border-gray-200 rounded text-[10px] text-gray-500 font-medium">
                        <Database className="w-3 h-3" /> {s}
                      </span>
                    ))}
                  </div>
                )}

                {/* Feedback Mechanism */}
                <div className="flex items-center gap-2 mt-5 border-t border-gray-100 pt-4">
                  <span className="text-[10px] text-gray-400 font-medium uppercase tracking-widest mr-2">Feedback</span>
                  <button onClick={() => void sendFeedback(msg.id, 'correct')} className="p-1.5 text-gray-400 hover:text-emerald-600 hover:bg-gray-50 rounded-md transition-colors" title="Mark insight correct"><ThumbsUp className="w-3.5 h-3.5" /></button>
                  <button onClick={() => void sendFeedback(msg.id, 'incorrect')} className="p-1.5 text-gray-400 hover:text-red-600 hover:bg-gray-50 rounded-md transition-colors" title="Mark insight incorrect"><ThumbsDown className="w-3.5 h-3.5" /></button>
                  <button className="ml-auto text-[11px] font-medium text-gray-500 hover:text-gray-900">Adjust Rule</button>
                </div>
              </div>
            )}
          </div>
        ))}
        {isTyping && <div className="text-[12px] text-gray-400 animate-pulse font-medium">Engine is synthesizing...</div>}
      </div>

      {/* Command Input Area */}
      <div className="p-4 bg-white border-t border-gray-100">
        <div className="relative group rounded-xl bg-[#fafafa] border border-gray-200 focus-within:border-gray-300 focus-within:bg-white focus-within:shadow-apple transition-all duration-300">
          <div className="absolute left-3 top-3 text-gray-400">
            <Terminal className="w-4 h-4" />
          </div>
          <textarea 
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                handleSubmit(input);
              }
            }}
            placeholder="Type a command or query..."
            className="w-full bg-transparent border-none rounded-xl pl-9 pr-3 py-2.5 text-[13px] focus:outline-none focus:ring-0 resize-none h-[80px] text-gray-900 placeholder:text-gray-400 font-medium custom-scrollbar"
          />
        </div>
        <div className="mt-3 flex flex-wrap gap-1.5">
          {['Analyze APAC', 'Show Drivers'].map((chip) => (
            <button 
              key={chip} 
              onClick={() => handleSubmit(chip)}
              className="px-3 py-1 rounded-md border border-gray-200 bg-white text-[11px] font-bold text-gray-500 hover:bg-gray-50 hover:text-gray-700 transition-colors shadow-sm"
            >
              {chip}
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}
