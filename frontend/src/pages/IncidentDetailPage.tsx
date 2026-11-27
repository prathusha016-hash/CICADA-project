import React, { useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { fetchIncidentDetail, fetchIncidentExplanation, postRemediation } from '../api/client';
import {
  AlertTriangle,
  Database,
  Server,
  Network,
  Lock,
  ArrowRight,
  CheckCircle2,
  XCircle,
  RotateCcw,
  ShieldAlert,
  ShieldCheck,
  FileText,
  Clock,
  Layers,
  Activity,
  UserCheck
} from 'lucide-react';

export const IncidentDetailPage: React.FC = () => {
  const { id = 'INC-0042' } = useParams<{ id: string }>();
  const queryClient = useQueryClient();
  const [remediationFeedback, setRemediationFeedback] = useState<string | null>(null);

  const { data: incident, isLoading } = useQuery({
    queryKey: ['incidentDetail', id],
    queryFn: () => fetchIncidentDetail(id),
    refetchInterval: 2000,
  });

  const { data: explanation } = useQuery({
    queryKey: ['incidentExplanation', id],
    queryFn: () => fetchIncidentExplanation(id),
    refetchInterval: 2000,
  });

  const remediationMutation = useMutation({
    mutationFn: ({ action }: { action: string }) => postRemediation(id, action),
    onSuccess: (data, variables) => {
      queryClient.invalidateQueries({ queryKey: ['incidentDetail', id] });
      queryClient.invalidateQueries({ queryKey: ['overview'] });
      setRemediationFeedback(`Simulated action "${variables.action.toUpperCase()}" executed successfully. State updated to ${data.remediation_status}.`);
      setTimeout(() => setRemediationFeedback(null), 5000);
    },
    onError: (err: any) => {
      setRemediationFeedback(`Failed to execute simulated remediation: ${err.message}`);
    }
  });

  const probableCause = incident?.probable_cause || {
    node: 'Scholarship database [PostgreSQL Cloud Instance]',
    confidence_pct: 86,
    label: 'Probable Cause (Not Confirmed)',
    detail: 'Earliest upstream signal; subsequent cluster anomalies follow within 90 seconds. Abnormal write queue buildup, lock escalations, and connection pool starvation on port 5432.'
  };

  const leaveOneSignalOut = explanation?.leave_one_signal_out || [
    { signal_removed: 'None removed (Baseline)', confidence_after: 86, change_pct: '--', is_critical: false },
    { signal_removed: 'Database response removed', confidence_after: 41, change_pct: '-45%', is_critical: true },
    { signal_removed: 'Portal response removed', confidence_after: 82, change_pct: '-4%', is_critical: false },
    { signal_removed: 'CPU and memory removed', confidence_after: 85, change_pct: '-1%', is_critical: false },
    { signal_removed: 'Login timeouts removed', confidence_after: 84, change_pct: '-2%', is_critical: false },
  ];

  const remediationStatus = incident?.remediation_stepper?.step_2?.status || 'PENDING';

  return (
    <div className="p-6 max-w-7xl mx-auto space-y-6">
      {/* Top Banner & Sovereign Policy Notice */}
      <div className="flex items-center justify-between bg-emerald-50 border border-emerald-200 px-4 py-2.5 rounded-lg text-xs">
        <div className="flex items-center gap-2 text-emerald-900 font-medium">
          <ShieldCheck className="w-4 h-4 text-emerald-700" />
          <span className="font-bold tracking-wider uppercase text-[11px]">Sovereign Boundary Enforced</span>
          <span className="text-emerald-700">· Telemetry scrubbing: Active [SOC2-PII-SCRUBBED] [STATE-LOCAL-SECURE]</span>
        </div>
        <div className="flex items-center gap-2 text-emerald-800 font-mono text-[11px]">
          <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse"></span>
          <span>AIOps Causality Engine: ONLINE</span>
        </div>
      </div>

      {/* Incident Header Strip */}
      <div className="flex flex-col lg:flex-row lg:items-start lg:justify-between gap-4">
        <div>
          <div className="flex flex-wrap items-center gap-2 mb-2">
            <span className="px-2.5 py-0.5 rounded bg-slate-200 text-slate-800 font-mono font-bold text-xs">
              {incident?.id || id}
            </span>
            <span className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded bg-rose-100 text-rose-800 font-bold text-xs tracking-wide border border-rose-200">
              <span className="w-1.5 h-1.5 rounded-full bg-rose-600 animate-ping"></span>
              HIGH SEVERITY
            </span>
            <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded bg-blue-50 text-blue-700 font-medium text-xs border border-blue-200">
              STATUS: {incident?.status?.toUpperCase() || 'OPEN / INVESTIGATING'}
            </span>
            <span className="text-xs text-slate-500 bg-white border border-slate-200 px-2 py-0.5 rounded">
              Started: 14:31:40 UTC (Duration: Active)
            </span>
          </div>

          <h1 className="text-2xl font-bold text-slate-900 tracking-tight">
            {incident?.id || id}: {incident?.title || 'Scholarship database slowdown'}
          </h1>
          <p className="text-xs text-slate-500 mt-1 max-w-3xl leading-relaxed">
            Root cause isolation, causal topological propagation, leave-one-signal-out verification, and simulated remediation workflow.
            <span className="font-semibold text-slate-800"> 4 correlated alerts</span> merged into 1 incident by CICADA AIOps causality engine.
          </p>
        </div>

        <div className="flex items-center gap-2 shrink-0">
          <Link
            to="/egress"
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-white border border-slate-200 text-slate-700 hover:bg-slate-50 text-xs font-medium shadow-2xs transition-colors"
          >
            <ShieldCheck className="w-3.5 h-3.5 text-[#0F6E7C]" />
            <span>View Egress Proof</span>
          </Link>
          <Link
            to="/simulator"
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-[#0F6E7C] text-white hover:bg-[#0c5964] text-xs font-semibold shadow-2xs transition-colors"
          >
            <Activity className="w-3.5 h-3.5" />
            <span>Open Simulator</span>
          </Link>
        </div>
      </div>

      {remediationFeedback && (
        <div className="p-3 bg-blue-50 border border-blue-200 text-blue-800 rounded-lg text-xs font-medium flex items-center gap-2">
          <CheckCircle2 className="w-4 h-4 text-blue-600 shrink-0" />
          <span>{remediationFeedback}</span>
        </div>
      )}

      {/* Grid: Probable Cause (8 cols) + Severity Context (4 cols) */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Section A: Probable Cause */}
        <div className="lg:col-span-8 bg-white rounded-lg border border-slate-200 p-5 shadow-2xs flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between pb-3 mb-4 border-b border-slate-100">
              <div className="flex items-center gap-2">
                <Database className="w-5 h-5 text-[#0F6E7C]" />
                <h2 className="text-base font-bold text-slate-900">Probable Cause (Not Confirmed)</h2>
              </div>
              <span className="px-2.5 py-0.5 rounded-full text-xs font-semibold bg-emerald-50 text-emerald-700 border border-emerald-200">
                AIOps Weighted Heuristic Model
              </span>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-12 gap-5 items-center">
              {/* Circular Gauge */}
              <div className="md:col-span-4 flex flex-col items-center justify-center p-4 bg-slate-50 rounded-lg border border-slate-100">
                <div className="relative w-28 h-28 flex items-center justify-center">
                  <svg className="w-full h-full -rotate-90" viewBox="0 0 100 100">
                    <circle className="text-slate-200" cx="50" cy="50" fill="transparent" r="40" stroke="currentColor" strokeWidth="8" />
                    <circle
                      className="text-[#0F6E7C] transition-all duration-1000"
                      cx="50"
                      cy="50"
                      fill="transparent"
                      r="40"
                      stroke="currentColor"
                      strokeDasharray="251.2"
                      strokeDashoffset={251.2 * (1 - (probableCause.confidence_pct || 86) / 100)}
                      strokeLinecap="round"
                      strokeWidth="8"
                    />
                  </svg>
                  <div className="absolute inset-0 flex flex-col items-center justify-center">
                    <span className="text-2xl font-black text-slate-900">{probableCause.confidence_pct || 86}%</span>
                    <span className="text-[10px] uppercase font-semibold text-slate-500">Confidence</span>
                  </div>
                </div>
                <span className="text-xs text-[#0F6E7C] font-semibold mt-2 text-center">
                  Statistical Likelihood (Heuristic)
                </span>
              </div>

              {/* Description */}
              <div className="md:col-span-8 space-y-2">
                <div>
                  <span className="text-[10px] uppercase tracking-wider font-bold text-slate-500">Identified Primary Node</span>
                  <div className="text-base font-bold text-rose-700 flex items-center gap-1.5 mt-0.5">
                    <Database className="w-4 h-4 text-rose-600" />
                    <span>{probableCause.node}</span>
                  </div>
                </div>
                <p className="text-xs text-slate-600 leading-relaxed">
                  {probableCause.detail}
                </p>
                <div className="p-2.5 bg-slate-50 rounded border border-slate-200 text-[11px] text-slate-600 flex items-start gap-2">
                  <ShieldCheck className="w-4 h-4 text-[#0F6E7C] shrink-0 mt-0.5" />
                  <span>
                    Deterministic attribution formula: <code className="font-mono bg-white px-1 py-0.5 rounded border border-slate-200">0.40*Upstream + 0.35*Earliest + 0.25*Magnitude</code>. Human approval required prior to state change.
                  </span>
                </div>
              </div>
            </div>
          </div>

          <div className="mt-4 pt-3 border-t border-slate-100 flex items-center justify-between text-[11px] text-slate-500 font-mono">
            <span>Inference Vector: Temporal DAG Traversal</span>
            <span>Formula: Weighted Graph Heuristic</span>
          </div>
        </div>

        {/* Section B: Severity Context */}
        <div className="lg:col-span-4 bg-white rounded-lg border border-slate-200 p-5 shadow-2xs flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between pb-3 mb-4 border-b border-slate-100">
              <div className="flex items-center gap-2">
                <AlertTriangle className="w-5 h-5 text-rose-600" />
                <h2 className="text-base font-bold text-slate-900">Severity Context</h2>
              </div>
              <span className="text-[10px] uppercase font-bold px-2 py-0.5 rounded bg-rose-50 text-rose-700 border border-rose-200">
                Policy Rule
              </span>
            </div>

            <div className="space-y-3">
              <div className="p-3 rounded-lg bg-rose-50 border border-rose-200 text-rose-900">
                <div className="font-bold text-xs">Elevated Severity Escalation</div>
                <p className="text-xs mt-1 leading-snug">
                  Raised from <strong>Medium</strong> to <strong>HIGH</strong> because the Scholarship Application deadline is in <strong>2 days</strong> (simulated policy rule: <code className="font-mono bg-white/70 px-1 py-0.5 rounded">deadline_proximity_escalation_v1</code>).
                </p>
              </div>

              <div className="grid grid-cols-2 gap-3 pt-1">
                <div className="p-3 rounded-lg bg-slate-50 border border-slate-200">
                  <span className="text-[10px] uppercase tracking-wider font-semibold text-slate-500 block">Affected Users</span>
                  <span className="text-xl font-black text-slate-900 mt-1 block">~1,420</span>
                  <span className="text-[11px] text-rose-600 font-medium">Active Students</span>
                </div>
                <div className="p-3 rounded-lg bg-slate-50 border border-slate-200">
                  <span className="text-[10px] uppercase tracking-wider font-semibold text-slate-500 block">Portal SLA Risk</span>
                  <span className="text-xl font-black text-rose-600 mt-1 block">92.4%</span>
                  <span className="text-[11px] text-slate-500">Degraded P99</span>
                </div>
              </div>
            </div>
          </div>

          <div className="pt-4 border-t border-slate-100 flex items-center justify-between text-xs text-slate-500">
            <span>Scope: State Scholarship Portal</span>
            <span className="font-mono text-[#0F6E7C] font-semibold">Tier 1 Sovereign</span>
          </div>
        </div>
      </div>

      {/* Section C: Causal Dependency Propagation Chain */}
      <div className="bg-white rounded-lg border border-slate-200 p-5 shadow-2xs">
        <div className="flex items-center justify-between pb-3 mb-4 border-b border-slate-100">
          <div className="flex items-center gap-2">
            <Layers className="w-5 h-5 text-[#0F6E7C]" />
            <h2 className="text-base font-bold text-slate-900">Causal Dependency Propagation Chain</h2>
          </div>
          <span className="text-xs text-slate-500 font-mono">Time-Series Propagation Topology (T=0 to T+110s)</span>
        </div>

        <div className="overflow-x-auto py-2">
          <div className="min-w-[800px] flex items-center justify-between relative px-2">
            {/* Office Network */}
            <div className="flex-1 max-w-[210px] flex flex-col items-center text-center p-3 rounded-lg bg-slate-50 border border-slate-200">
              <div className="w-9 h-9 rounded-full bg-blue-100 text-blue-700 flex items-center justify-center mb-2 shadow-2xs">
                <Network className="w-4 h-4" />
              </div>
              <span className="font-bold text-xs text-slate-900">Office Network</span>
              <span className="font-mono text-[11px] text-blue-600 font-semibold mt-0.5">T+110s</span>
              <p className="text-[11px] text-slate-500 mt-1">Retry storm latency & packet queues</p>
              <span className="mt-2 px-2 py-0.5 rounded bg-slate-200 text-slate-700 text-[10px] font-bold">Edge Node</span>
            </div>

            {/* Arrow 1 */}
            <div className="flex flex-col items-center px-2">
              <span className="text-[10px] font-mono text-slate-400">Backlog</span>
              <div className="flex items-center">
                <span className="w-10 h-0.5 bg-slate-300"></span>
                <ArrowRight className="w-4 h-4 text-slate-400 -ml-1.5" />
              </div>
            </div>

            {/* Portal App Server */}
            <div className="flex-1 max-w-[210px] flex flex-col items-center text-center p-3 rounded-lg bg-amber-50/70 border border-amber-200">
              <div className="w-9 h-9 rounded-full bg-amber-500 text-white flex items-center justify-center mb-2 shadow-2xs">
                <Server className="w-4 h-4" />
              </div>
              <span className="font-bold text-xs text-slate-900">Portal App Server</span>
              <span className="font-mono text-[11px] text-amber-700 font-semibold mt-0.5">T+42s</span>
              <p className="text-[11px] text-slate-500 mt-1">HTTP 504 / Slow responses (8.5s)</p>
              <span className="mt-2 px-2 py-0.5 rounded bg-amber-100 text-amber-800 text-[10px] font-bold">FAIR (Warning)</span>
            </div>

            {/* Arrow 2 */}
            <div className="flex flex-col items-center px-2">
              <span className="text-[10px] font-mono text-rose-600 font-bold">Cascades</span>
              <div className="flex items-center">
                <span className="w-10 h-0.5 bg-rose-400"></span>
                <ArrowRight className="w-4 h-4 text-rose-500 -ml-1.5" />
              </div>
            </div>

            {/* Scholarship Database (Root Cause) */}
            <div className="flex-1 max-w-[230px] flex flex-col items-center text-center p-3.5 rounded-lg bg-rose-50 border-2 border-rose-400 shadow-xs relative">
              <span className="absolute -top-2.5 px-2 py-0.5 rounded-full bg-rose-600 text-white text-[9px] font-bold uppercase tracking-wider">
                ROOT CAUSE NODE
              </span>
              <div className="w-10 h-10 rounded-full bg-rose-600 text-white flex items-center justify-center mb-2 shadow-2xs">
                <Database className="w-5 h-5" />
              </div>
              <span className="font-bold text-xs text-rose-900">Scholarship Database</span>
              <span className="font-mono text-[11px] text-rose-700 font-bold mt-0.5">T=0s (Earliest Signal)</span>
              <p className="text-[11px] text-rose-800 font-medium mt-1">Response: 6,500 ms (Baseline: 50 ms)</p>
              <span className="mt-2 px-2 py-0.5 rounded bg-rose-200 text-rose-900 text-[10px] font-bold">POOR (Critical)</span>
            </div>

            {/* Arrow 3 */}
            <div className="flex flex-col items-center px-2">
              <span className="text-[10px] font-mono text-slate-400">Timeouts</span>
              <div className="flex items-center">
                <span className="w-10 h-0.5 bg-slate-300"></span>
                <ArrowRight className="w-4 h-4 text-slate-400 -ml-1.5" />
              </div>
            </div>

            {/* Auth Service */}
            <div className="flex-1 max-w-[210px] flex flex-col items-center text-center p-3 rounded-lg bg-amber-50/70 border border-amber-200">
              <div className="w-9 h-9 rounded-full bg-amber-500 text-white flex items-center justify-center mb-2 shadow-2xs">
                <Lock className="w-4 h-4" />
              </div>
              <span className="font-bold text-xs text-slate-900">Auth Service</span>
              <span className="font-mono text-[11px] text-amber-700 font-semibold mt-0.5">T+65s</span>
              <p className="text-[11px] text-slate-500 mt-1">Session verification timeouts</p>
              <span className="mt-2 px-2 py-0.5 rounded bg-amber-100 text-amber-800 text-[10px] font-bold">FAIR (Warning)</span>
            </div>
          </div>
        </div>
      </div>

      {/* Grid: Merged Alerts Timeline (6 cols) + Leave-One-Signal-Out (6 cols) */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Merged Alerts Timeline */}
        <div className="lg:col-span-6 bg-white rounded-lg border border-slate-200 p-5 shadow-2xs">
          <div className="flex items-center justify-between pb-3 mb-4 border-b border-slate-100">
            <div className="flex items-center gap-2">
              <Activity className="w-5 h-5 text-[#0F6E7C]" />
              <h2 className="text-base font-bold text-slate-900">Merged Alerts Timeline (4 into 1)</h2>
            </div>
            <span className="text-xs text-slate-500">120-second correlation window</span>
          </div>

          <div className="space-y-3">
            {[
              {
                service: 'Scholarship database',
                metric: 'Query response latency',
                value: '6,500 ms (Threshold: 100 ms)',
                state: 'Poor',
                stateClass: 'bg-rose-50 text-rose-700 border-rose-200',
                time: '14:31:40 UTC',
                tag: 'EARLIEST SIGNAL · T=0s'
              },
              {
                service: 'Portal application server',
                metric: 'HTTP Response latency',
                value: '8,500 ms (Threshold: 500 ms)',
                state: 'Fair',
                stateClass: 'bg-amber-50 text-amber-700 border-amber-200',
                time: '14:32:22 UTC',
                tag: 'FOLLOWED BY +42s'
              },
              {
                service: 'Local department server',
                metric: 'Node resource pressure',
                value: 'CPU 55%, Mem 65%',
                state: 'Fair',
                stateClass: 'bg-amber-50 text-amber-700 border-amber-200',
                time: '14:32:45 UTC',
                tag: 'FOLLOWED BY +65s'
              },
              {
                service: 'Authentication service',
                metric: 'Auth handshake timeout',
                value: '42 failures / 5m',
                state: 'Fair',
                stateClass: 'bg-amber-50 text-amber-700 border-amber-200',
                time: '14:33:05 UTC',
                tag: 'FOLLOWED BY +85s'
              }
            ].map((alert, idx) => (
              <div key={idx} className="p-3 bg-slate-50 rounded-lg border border-slate-200 flex items-start justify-between">
                <div>
                  <div className="flex items-center gap-2">
                    <span className="text-xs font-bold text-slate-900">{alert.service}</span>
                    <span className={`px-2 py-0.5 rounded text-[10px] font-bold border ${alert.stateClass}`}>
                      {alert.state}
                    </span>
                  </div>
                  <div className="text-[11px] text-slate-600 mt-1">
                    {alert.metric}: <strong className="font-mono text-slate-900">{alert.value}</strong>
                  </div>
                </div>
                <div className="text-right">
                  <span className="font-mono text-[10px] font-bold text-[#0F6E7C] bg-white px-2 py-0.5 rounded border border-slate-200 block">
                    {alert.tag}
                  </span>
                  <span className="text-[10px] text-slate-400 mt-1 block">{alert.time}</span>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Leave-One-Signal-Out Explanation */}
        <div className="lg:col-span-6 bg-white rounded-lg border border-slate-200 p-5 shadow-2xs">
          <div className="flex items-center justify-between pb-3 mb-4 border-b border-slate-100">
            <div className="flex items-center gap-2">
              <FileText className="w-5 h-5 text-[#0F6E7C]" />
              <h2 className="text-base font-bold text-slate-900">Leave-One-Signal-Out Verification</h2>
            </div>
            <span className="text-xs text-slate-500">Permutational Feature Importance</span>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-xs text-left">
              <thead>
                <tr className="border-b border-slate-200 text-slate-500 uppercase tracking-wider text-[10px]">
                  <th className="py-2 font-semibold">Signal Removed</th>
                  <th className="py-2 font-semibold">Confidence After</th>
                  <th className="py-2 font-semibold">Impact on Attribution</th>
                  <th className="py-2 font-semibold">Result</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {leaveOneSignalOut.map((row: any, i: number) => (
                  <tr key={i} className={row.is_critical ? 'bg-rose-50/70 font-semibold' : ''}>
                    <td className="py-2.5 font-medium text-slate-800">
                      {row.signal_removed}
                    </td>
                    <td className="py-2.5 font-mono text-slate-900">
                      {row.confidence_after}%
                    </td>
                    <td className="py-2.5 font-mono">
                      <span className={row.is_critical ? 'text-rose-600 font-bold' : 'text-slate-500'}>
                        {row.change_pct}
                      </span>
                    </td>
                    <td className="py-2.5">
                      {row.is_critical ? (
                        <span className="px-2 py-0.5 rounded-full bg-rose-100 text-rose-800 font-bold text-[10px] border border-rose-200">
                          CRITICAL CAUSAL DRIVER
                        </span>
                      ) : (
                        <span className="text-slate-400 text-[11px]">Secondary consequence</span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p className="text-[11px] text-slate-500 mt-3 pt-2 border-t border-slate-100 leading-relaxed">
            Removing the database response-time signal causes heuristic confidence to collapse from 86% to 41% (-45%), mathematically confirming that the database slowdown is the root causal driver.
          </p>
        </div>
      </div>

      {/* Section G: Simulated Remediation Stepper with Human Approval */}
      <div className="bg-white rounded-lg border border-slate-200 p-5 shadow-2xs">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between pb-3 mb-4 border-b border-slate-100 gap-2">
          <div>
            <div className="flex items-center gap-2">
              <UserCheck className="w-5 h-5 text-[#0F6E7C]" />
              <h2 className="text-base font-bold text-slate-900">Simulated Remediation & Human Approval Workflow</h2>
            </div>
            <p className="text-xs text-slate-500 mt-0.5">
              Strict governance: No automated destructive action on production. Human operator sign-off and rollback verification required.
            </p>
          </div>
          <div className="flex items-center gap-2">
            <span className={`px-2.5 py-1 rounded text-xs font-bold ${
              remediationStatus === 'APPROVED' ? 'bg-emerald-100 text-emerald-800 border border-emerald-300' : 'bg-amber-100 text-amber-800 border border-amber-300'
            }`}>
              Workflow Status: {remediationStatus}
            </span>
          </div>
        </div>

        {/* 4 Step Visual Workflow */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
          <div className="p-3 bg-emerald-50 rounded-lg border border-emerald-200">
            <div className="flex items-center gap-2 text-emerald-800 font-bold text-xs mb-1">
              <CheckCircle2 className="w-4 h-4 text-emerald-600" />
              <span>Step 1: Policy Validation</span>
            </div>
            <p className="text-[11px] text-emerald-700">Action `scale_connection_pool` verified against safe operational catalog.</p>
          </div>

          <div className={`p-3 rounded-lg border ${remediationStatus === 'APPROVED' ? 'bg-emerald-50 border-emerald-200' : 'bg-amber-50 border-amber-200'}`}>
            <div className="flex items-center gap-2 font-bold text-xs mb-1 text-slate-900">
              {remediationStatus === 'APPROVED' ? (
                <CheckCircle2 className="w-4 h-4 text-emerald-600" />
              ) : (
                <Clock className="w-4 h-4 text-amber-600" />
              )}
              <span>Step 2: Human Approval</span>
            </div>
            <p className="text-[11px] text-slate-600">
              {remediationStatus === 'APPROVED' ? 'Approved by IT Administrator.' : 'Awaiting human authorization to proceed.'}
            </p>
          </div>

          <div className="p-3 bg-slate-50 rounded-lg border border-slate-200">
            <div className="flex items-center gap-2 text-slate-700 font-bold text-xs mb-1">
              <FileText className="w-4 h-4 text-slate-500" />
              <span>Step 3: Audit Record</span>
            </div>
            <p className="text-[11px] text-slate-600">
              {remediationStatus === 'APPROVED' ? 'Cryptographic audit ledger entry committed to database.' : 'Pending execution.'}
            </p>
          </div>

          <div className="p-3 bg-slate-50 rounded-lg border border-slate-200">
            <div className="flex items-center gap-2 text-slate-700 font-bold text-xs mb-1">
              <RotateCcw className="w-4 h-4 text-[#0F6E7C]" />
              <span>Step 4: Rollback Plan</span>
            </div>
            <p className="text-[11px] text-slate-600">Restore pool size (max_connections=150) in 60s if metrics fail to recover.</p>
          </div>
        </div>

        {/* Action Controls */}
        <div className="p-4 bg-slate-50 rounded-lg border border-slate-200 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <span className="text-xs font-bold text-slate-900 block">Proposed Action: Expand PostgreSQL Connection Pool</span>
            <span className="text-[11px] text-slate-500 block mt-0.5">
              Simulates scaling writer connection pool from 750 to 1,200 connections, relieving lock contention.
            </span>
          </div>

          <div className="flex items-center gap-2 shrink-0">
            <button
              onClick={() => remediationMutation.mutate({ action: 'approve' })}
              disabled={remediationMutation.isPending || remediationStatus === 'APPROVED'}
              className={`px-4 py-2 rounded-lg text-xs font-bold shadow-2xs transition-colors flex items-center gap-1.5 cursor-pointer ${
                remediationStatus === 'APPROVED'
                  ? 'bg-slate-200 text-slate-500 cursor-not-allowed'
                  : 'bg-emerald-600 hover:bg-emerald-700 text-white'
              }`}
            >
              <CheckCircle2 className="w-4 h-4" />
              <span>{remediationStatus === 'APPROVED' ? 'Simulated Fix Applied' : 'Approve Simulated Action'}</span>
            </button>

            <button
              onClick={() => remediationMutation.mutate({ action: 'rollback' })}
              disabled={remediationMutation.isPending}
              className="px-3 py-2 rounded-lg bg-white border border-slate-200 text-slate-700 hover:bg-slate-100 text-xs font-semibold shadow-2xs transition-colors flex items-center gap-1.5 cursor-pointer"
            >
              <RotateCcw className="w-3.5 h-3.5 text-slate-500" />
              <span>Rollback</span>
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};
