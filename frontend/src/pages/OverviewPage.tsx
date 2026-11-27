import React from 'react';
import { useQuery } from '@tanstack/react-query';
import { Link } from 'react-router-dom';
import { fetchOverview, fetchServices, fetchMetrics, fetchCollectors } from '../api/client';
import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  Legend
} from 'recharts';
import {
  AlertCircle,
  Shield,
  Activity,
  Layers,
  CheckCircle2,
  Clock,
  ArrowRight,
  Server,
  Zap
} from 'lucide-react';

export const OverviewPage: React.FC = () => {
  const { data: overview, isLoading: loadingOverview } = useQuery({
    queryKey: ['overview'],
    queryFn: fetchOverview,
    refetchInterval: 2000,
  });

  const { data: services } = useQuery({
    queryKey: ['services'],
    queryFn: fetchServices,
    refetchInterval: 2000,
  });

  const { data: metricsData } = useQuery({
    queryKey: ['metrics'],
    queryFn: () => fetchMetrics(15),
    refetchInterval: 2000,
  });

  const { data: collectors } = useQuery({
    queryKey: ['collectors'],
    queryFn: fetchCollectors,
    refetchInterval: 2000,
  });

  const portalState = overview?.portal_health?.state || 'Fair';

  const getStatePill = (state: string) => {
    switch (state) {
      case 'Excellent':
        return 'bg-emerald-50 text-emerald-700 border-emerald-200';
      case 'Good':
        return 'bg-blue-50 text-blue-700 border-blue-200';
      case 'Fair':
        return 'bg-amber-50 text-amber-700 border-amber-200';
      case 'Poor':
        return 'bg-rose-50 text-rose-700 border-rose-200';
      default:
        return 'bg-slate-100 text-slate-700 border-slate-200';
    }
  };

  return (
    <div className="p-6 max-w-7xl mx-auto space-y-6">
      {/* Title & Subtitle */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
        <div>
          <div className="flex items-center gap-2">
            <h1 className="text-xl font-bold text-slate-900 tracking-tight">Overview Dashboard</h1>
            <span className="text-[11px] px-2 py-0.5 rounded-full bg-slate-200/80 text-slate-600 font-medium">
              Sample data · Synthetic environment
            </span>
          </div>
          <p className="text-xs text-slate-500 mt-1">
            Real-time telemetry, aggregated health status, and active incident correlation for Scholarship Portal
          </p>
        </div>
      </div>

      {/* Top Row: 3 Stat Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {/* Card 1: Portal Health */}
        <div className="bg-white rounded-lg border border-slate-200 p-5 shadow-2xs flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between mb-3">
              <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">Portal Health</span>
              <span className={`px-2.5 py-0.5 rounded-full text-xs font-semibold border ${getStatePill(portalState)}`}>
                • {portalState}
              </span>
            </div>
            <div className="flex items-baseline gap-2">
              <span className="text-3xl font-extrabold text-slate-900">
                {overview?.portal_health?.response_ms ? `${overview.portal_health.response_ms.toLocaleString()} ms` : '8,500 ms'}
              </span>
              <span className="text-xs font-semibold text-rose-600 flex items-center">
                ↑ {overview?.portal_health?.percentage_increase || '+3,440%'}
              </span>
            </div>
            <p className="text-xs text-slate-600 mt-2 font-medium">
              {overview?.portal_health?.reason || 'Database response far above baseline'}
            </p>
          </div>
          <div className="mt-4 pt-3 border-t border-slate-100 text-[11px] text-slate-500 flex justify-between">
            <span>Baseline target: 240 ms</span>
            <span className="text-rose-600 font-medium">Degraded state</span>
          </div>
        </div>

        {/* Card 2: Open Incidents */}
        <div className="bg-white rounded-lg border border-slate-200 p-5 shadow-2xs flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between mb-3">
              <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">Open Incidents</span>
              <span className="px-2.5 py-0.5 rounded-full text-xs font-semibold bg-rose-50 text-rose-700 border border-rose-200">
                • HIGH SEVERITY
              </span>
            </div>
            <div className="flex items-baseline gap-2">
              <span className="text-3xl font-extrabold text-slate-900">1</span>
              <span className="text-xs font-semibold text-slate-600">Active (INC-0042)</span>
            </div>
            <p className="text-xs text-slate-600 mt-2 font-medium">
              Scholarship submission flows degraded
            </p>
          </div>
          <div className="mt-4 pt-3 border-t border-slate-100 text-[11px] text-slate-500 flex justify-between">
            <span>Scope: Cloud Database cluster</span>
            <span className="text-rose-600 font-semibold">P1 SLA Breach Risk</span>
          </div>
        </div>

        {/* Card 3: Alert Noise Reduction */}
        <div className="bg-white rounded-lg border border-slate-200 p-5 shadow-2xs flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between mb-3">
              <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">Alert Noise Reduction</span>
              <span className="px-2.5 py-0.5 rounded-full text-xs font-semibold bg-blue-50 text-blue-700 border border-blue-200">
                75% Suppressed
              </span>
            </div>
            <div className="flex items-baseline gap-2">
              <span className="text-3xl font-extrabold text-[#0F6E7C]">4 to 1</span>
              <span className="text-xs font-semibold text-slate-600">Deduplication</span>
            </div>
            <p className="text-xs text-slate-600 mt-2 font-medium">
              Related alerts merged into one incident
            </p>
          </div>
          <div className="mt-4 pt-3 border-t border-slate-100 text-[11px] text-slate-500 flex justify-between">
            <span>Causal Graph: Topology mapped</span>
            <span className="text-slate-600 font-medium">Temporal Engine</span>
          </div>
        </div>
      </div>

      {/* Collector Telemetry Banner */}
      <div className="bg-white rounded-lg border border-slate-200 p-3.5 px-4 flex flex-col sm:flex-row items-center justify-between gap-3 shadow-2xs">
        <div className="flex items-center gap-4 text-xs">
          <div className="flex items-center gap-1.5 font-semibold text-slate-800">
            <Server className="w-4 h-4 text-[#0F6E7C]" />
            <span>Distributed Collectors: 3 Total</span>
          </div>
          <div className="flex items-center gap-2">
            <span className="px-2 py-0.5 rounded bg-emerald-50 text-emerald-700 border border-emerald-200 font-semibold text-[11px]">
              • 2 Online
            </span>
            <span className="px-2 py-0.5 rounded bg-amber-50 text-amber-700 border border-amber-200 font-semibold text-[11px]">
              • 1 Buffering
            </span>
          </div>
        </div>
        <div className="flex items-center gap-3 text-xs">
          <div className="flex items-center gap-1.5 text-emerald-700 font-medium">
            <span className="w-2 h-2 rounded-full bg-emerald-500"></span>
            <span>Local Privacy Filter: ACTIVE</span>
          </div>
          <span className="text-slate-300">|</span>
          <span className="text-slate-500 text-[11px]">100% Telemetry Scanned at Source</span>
        </div>
      </div>

      {/* Middle Row: Service Health Table (2/3) + Active Incident Card (1/3) */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left 2/3: Service Health & Telemetry Signals */}
        <div className="lg:col-span-2 bg-white rounded-lg border border-slate-200 p-5 shadow-2xs">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h2 className="text-sm font-bold text-slate-900">Service Health & Telemetry Signals</h2>
              <p className="text-xs text-slate-500">Live status feed across on-premise departmental and sovereign cloud units</p>
            </div>
            <span className="text-xs text-slate-500 font-medium">5 monitored units</span>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-50 text-slate-500 uppercase tracking-wider text-[10px] font-semibold border-y border-slate-200">
                <tr>
                  <th className="py-2.5 px-3">Service</th>
                  <th className="py-2.5 px-3">Environment</th>
                  <th className="py-2.5 px-3">State</th>
                  <th className="py-2.5 px-3">Key Signal</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 font-medium">
                {(services || [
                  { service: "Department office network", environment: "Enterprise", state: "Good", key_signal: "Latency 38 ms, loss 0.2%" },
                  { service: "Local department server", environment: "Enterprise", state: "Excellent", key_signal: "CPU 41%, memory 52%" },
                  { service: "Portal application server", environment: "Cloud", state: "Fair", key_signal: "Response 8,500 ms" },
                  { service: "Scholarship database", environment: "Cloud", state: "Poor", key_signal: "Response 6,500 ms (baseline 50 ms)" },
                  { service: "Authentication service", environment: "Cloud", state: "Fair", key_signal: "Login timeouts rising (session degradation)" },
                ]).map((s: any, idx: number) => (
                  <tr key={idx} className="hover:bg-slate-50/60 transition-colors">
                    <td className="py-3 px-3 font-semibold text-slate-800">{s.service}</td>
                    <td className="py-3 px-3">
                      <span className="px-2 py-0.5 rounded text-[11px] bg-slate-100 text-slate-600 border border-slate-200">
                        {s.environment}
                      </span>
                    </td>
                    <td className="py-3 px-3">
                      <span className={`px-2.5 py-0.5 rounded-full text-[11px] font-semibold border ${getStatePill(s.state)}`}>
                        • {s.state}
                      </span>
                    </td>
                    <td className="py-3 px-3 text-slate-600">
                      {s.key_signal}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <div className="mt-4 pt-3 border-t border-slate-100 flex items-center justify-between text-[11px] text-slate-400">
            <span>Evaluated by Local In-VPC Collector Policy v1</span>
            <span>Audit Checksum: 0x9f28a...c4</span>
          </div>
        </div>

        {/* Right 1/3: INC-0042 Correlation Engine Card */}
        <div className="bg-white rounded-lg border border-slate-200 p-5 shadow-2xs flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between mb-2">
              <span className="text-[11px] font-bold text-[#0F6E7C] tracking-wider uppercase">
                INC-0042 CORRELATION ENGINE
              </span>
              <span className="px-2 py-0.5 rounded-full text-[11px] font-bold bg-rose-50 text-rose-700 border border-rose-200">
                • HIGH
              </span>
            </div>
            <h3 className="text-base font-bold text-slate-900">Database slowdown</h3>
            <p className="text-xs text-slate-500 mt-0.5">
              4 alert signals automatically correlated into 1 active root hypothesis
            </p>

            <div className="grid grid-cols-2 gap-2 my-3 p-2.5 rounded-md bg-slate-50 border border-slate-200 text-xs">
              <div>
                <span className="text-[10px] text-slate-500 uppercase block font-semibold">Triggered</span>
                <span className="font-semibold text-slate-800">14:31:40 UTC</span>
                <span className="text-[10px] text-slate-400 block">4 minutes ago</span>
              </div>
              <div>
                <span className="text-[10px] text-slate-500 uppercase block font-semibold">Aggregated</span>
                <span className="font-semibold text-slate-800">4 Alerts → 1 Incident</span>
                <span className="text-[10px] text-emerald-600 block">Zero de-dupe leakage</span>
              </div>
            </div>

            <div className="space-y-2 text-xs">
              <div className="p-2.5 rounded-md bg-amber-50/70 border border-amber-200 text-amber-900">
                <span className="font-bold flex items-center gap-1 text-[11px]">
                  ⚠️ Probable Cause (Unconfirmed):
                </span>
                <p className="text-xs mt-0.5 font-medium">
                  Scholarship database connection pool starvation / lock contention
                </p>
              </div>

              <div className="p-2.5 rounded-md bg-slate-50 border border-slate-200 text-slate-700">
                <span className="font-bold text-[11px] text-slate-800">Earliest Incident Signal:</span>
                <p className="text-xs mt-0.5">
                  Database query latency spike (6,500 ms @ 14:31:40 UTC)
                </p>
              </div>

              <div className="p-2.5 rounded-md bg-rose-50/60 border border-rose-200 text-rose-900">
                <span className="font-bold flex items-center gap-1 text-[11px]">
                  🚨 Context Alert:
                </span>
                <p className="text-xs mt-0.5">
                  Incident priority automatically elevated to High by policy rule: public scholarship filing submission deadline expires in 2 days.
                </p>
              </div>
            </div>
          </div>

          <div className="mt-5 pt-3 border-t border-slate-100 flex items-center justify-between">
            <span className="text-[11px] text-slate-500">Telemetry Scope: [FEDRAMP-HIGH]</span>
            <Link
              to="/incident/INC-0042"
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-md bg-[#0F6E7C] hover:bg-[#0B4F59] text-white text-xs font-semibold transition-colors shadow-2xs"
            >
              <span>Open explanation</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </div>
        </div>
      </div>

      {/* Response-Time Chart */}
      <div className="bg-white rounded-lg border border-slate-200 p-5 shadow-2xs">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 mb-4">
          <div>
            <h2 className="text-sm font-bold text-slate-900">Portal and Database Response Time</h2>
            <p className="text-xs text-slate-500">Last 15 minutes, sample data · Metric correlation and lead-time analysis</p>
          </div>
          <div className="flex items-center gap-4 text-xs font-medium">
            <div className="flex items-center gap-2">
              <span className="w-3 h-0.5 bg-[#0F6E7C]"></span>
              <span>Portal response (ms)</span>
            </div>
            <div className="flex items-center gap-2">
              <span className="w-3 h-0.5 border-t border-dashed border-rose-500"></span>
              <span>Database response (ms)</span>
            </div>
            <span className="px-2 py-0.5 rounded bg-blue-50 text-blue-700 font-semibold text-[11px]">
              Earliest Signal: T-10m
            </span>
          </div>
        </div>

        <div className="h-64 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={metricsData?.points || []} margin={{ top: 10, right: 20, left: 0, bottom: 0 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
              <XAxis dataKey="time" tick={{ fontSize: 11, fill: '#64748B' }} />
              <YAxis tick={{ fontSize: 11, fill: '#64748B' }} />
              <Tooltip
                contentStyle={{ backgroundColor: '#FFFFFF', borderColor: '#CBD5E1', borderRadius: '8px', fontSize: '12px' }}
              />
              <Line
                type="monotone"
                dataKey="portal"
                name="Portal response (ms)"
                stroke="#0F6E7C"
                strokeWidth={2.5}
                dot={{ r: 2 }}
                activeDot={{ r: 5 }}
              />
              <Line
                type="monotone"
                dataKey="database"
                name="Database response (ms)"
                stroke="#EF4444"
                strokeWidth={2}
                strokeDasharray="4 4"
                dot={{ r: 2 }}
              />
            </LineChart>
          </ResponsiveContainer>
        </div>

        <div className="mt-3 pt-3 border-t border-slate-100 flex items-center justify-between text-xs text-slate-500">
          <div className="flex items-center gap-1.5 text-emerald-700 font-medium">
            <CheckCircle2 className="w-3.5 h-3.5" />
            <span>Lead-lag correlation: Database latency spike preceded Portal degradation by 84 seconds.</span>
          </div>
          <span>Sample interval: 5 sec</span>
        </div>
      </div>

      {/* Collector Fleet */}
      <div className="bg-white rounded-lg border border-slate-200 p-5 shadow-2xs">
        <div className="flex items-center justify-between mb-4">
          <div>
            <h2 className="text-sm font-bold text-slate-900">Distributed Local Collectors (In-VPC / On-Premise)</h2>
            <p className="text-xs text-slate-500">Sovereign nodes operating privacy sanitization and local spillover telemetry buffers</p>
          </div>
          <span className="text-xs text-slate-500 font-medium">All collectors execute local privacy filter prior to egress</span>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {(collectors || [
            { collector_id: "collector-edu-office-01", state_pill: "Good", location: "State Data Center rack A4", last_seen_sec: 4, version: "0.3.1", policy: "v1", mode: "Direct Egress" },
            { collector_id: "collector-edu-cloud-01", state_pill: "Excellent", location: "Sovereign Cloud VPC ap-south", last_seen_sec: 2, version: "0.3.1", policy: "v1", mode: "Direct Egress" },
            { collector_id: "collector-edu-office-02", state_pill: "Fair", location: "Branch Office Gateway Subnet B", buffer_depth: 12, mode: "Local Spillover Buffer", version: "0.3.1", policy: "v1" }
          ]).map((c: any, idx: number) => (
            <div key={idx} className="p-4 rounded-lg border border-slate-200 bg-slate-50/50 space-y-2 text-xs">
              <div className="flex items-center justify-between">
                <span className="font-mono font-bold text-slate-800">{c.collector_id}</span>
                <span className={`px-2 py-0.5 rounded-full text-[10px] font-bold border ${getStatePill(c.state_pill)}`}>
                  • {c.state_pill}
                </span>
              </div>
              <p className="text-slate-500 text-[11px]">Location: {c.location}</p>

              <div className="pt-2 border-t border-slate-200/60 text-[11px] text-slate-600 space-y-1">
                {c.buffer_depth ? (
                  <>
                    <div className="text-amber-700 font-semibold">Buffering Status: {c.buffer_depth} payloads queued</div>
                    <div className="text-slate-500">Link to SaaS: Lost 38s ago</div>
                  </>
                ) : (
                  <div>Last Heartbeat: {c.last_seen_sec || 3}s ago</div>
                )}
                <div>Agent Version: v{c.version || '0.3.1'} / Policy: {c.policy || 'v1 (Default FedRAMP)'}</div>
                <div className="font-semibold text-slate-700">Mode: {c.mode}</div>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* How Health States Work */}
      <div className="bg-white rounded-lg border border-slate-200 p-5 shadow-2xs">
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center gap-2">
            <h2 className="text-sm font-bold text-slate-900">HOW HEALTH STATES WORK</h2>
          </div>
          <span className="text-xs text-slate-500">State Logic Matrix v2.4</span>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 text-xs">
          <div className="p-3.5 rounded-lg border border-emerald-200 bg-emerald-50/40">
            <div className="flex items-center gap-1.5 font-bold text-emerald-800 mb-1">
              <span className="w-2 h-2 rounded-full bg-emerald-500"></span>
              <span>EXCELLENT</span>
            </div>
            <p className="text-slate-600 text-[11px] leading-relaxed">
              Reporting within baseline. All telemetry signals fall strictly within 1 standard deviation of historical norms.
            </p>
          </div>

          <div className="p-3.5 rounded-lg border border-blue-200 bg-blue-50/40">
            <div className="flex items-center gap-1.5 font-bold text-blue-800 mb-1">
              <span className="w-2 h-2 rounded-full bg-blue-500"></span>
              <span>GOOD</span>
            </div>
            <p className="text-slate-600 text-[11px] leading-relaxed">
              Minor telemetry deviation, but zero service impact. Transient latency or non-critical resource anomalies.
            </p>
          </div>

          <div className="p-3.5 rounded-lg border border-amber-200 bg-amber-50/40">
            <div className="flex items-center gap-1.5 font-bold text-amber-800 mb-1">
              <span className="w-2 h-2 rounded-full bg-amber-500"></span>
              <span>FAIR</span>
            </div>
            <p className="text-slate-600 text-[11px] leading-relaxed">
              Elevated latency, heavy resource utilization, or intermittent packet loss. Degraded public user experience.
            </p>
          </div>

          <div className="p-3.5 rounded-lg border border-rose-200 bg-rose-50/40">
            <div className="flex items-center gap-1.5 font-bold text-rose-800 mb-1">
              <span className="w-2 h-2 rounded-full bg-rose-500"></span>
              <span>POOR</span>
            </div>
            <p className="text-slate-600 text-[11px] leading-relaxed">
              Collector offline, severe degradation, or critical availability event. Immediate SRE remediation required.
            </p>
          </div>
        </div>

        <p className="text-[11px] text-slate-500 mt-4 pt-3 border-t border-slate-100">
          Thresholds are configurable. No data for 60 seconds downgrades the state instead of showing the last good value.
        </p>
      </div>
    </div>
  );
};
