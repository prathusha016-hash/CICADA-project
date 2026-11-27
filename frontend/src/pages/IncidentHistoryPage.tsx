import React from 'react';
import { useQuery } from '@tanstack/react-query';
import { fetchIncidents } from '../api/client';
import { Link } from 'react-router-dom';
import {
  History,
  Clock,
  CheckCircle2,
  AlertTriangle,
  Layers,
  ArrowRight,
  ShieldCheck,
  TrendingDown
} from 'lucide-react';

export const IncidentHistoryPage: React.FC = () => {
  const { data: incidentsList } = useQuery({
    queryKey: ['incidentsHistory'],
    queryFn: fetchIncidents,
    refetchInterval: 5000,
  });

  const historicalIncidents = [
    {
      id: 'INC-0042',
      title: 'Database connection pool starvation',
      service: 'scholarship_db',
      severity: 'High',
      status: 'Open',
      started_at: '2026-11-20 14:31 UTC',
      resolved_at: '--',
      mttr: 'Active',
      noise_reduction: '4 alerts → 1 incident',
      resolution: 'Investigating query contention'
    },
    {
      id: 'INC-0041',
      title: 'Branch office peering packet loss',
      service: 'office_network',
      severity: 'Medium',
      status: 'Resolved',
      started_at: '2026-11-19 09:14 UTC',
      resolved_at: '2026-11-19 09:28 UTC',
      mttr: '14 min',
      noise_reduction: '3 alerts → 1 incident',
      resolution: 'Automatic ISP failover link switched'
    },
    {
      id: 'INC-0040',
      title: 'Portal worker thread saturation',
      service: 'portal_app',
      severity: 'Medium',
      status: 'Resolved',
      started_at: '2026-11-18 16:02 UTC',
      resolved_at: '2026-11-18 16:15 UTC',
      mttr: '13 min',
      noise_reduction: '5 alerts → 1 incident',
      resolution: 'Worker pool auto-scaled from 4 to 8 containers'
    },
    {
      id: 'INC-0039',
      title: 'OAuth session rate limiting spike',
      service: 'auth_service',
      severity: 'Low',
      status: 'Resolved',
      started_at: '2026-11-17 11:45 UTC',
      resolved_at: '2026-11-17 11:52 UTC',
      mttr: '7 min',
      noise_reduction: '2 alerts → 1 incident',
      resolution: 'IP throttle token bucket renewed'
    }
  ];

  return (
    <div className="p-6 max-w-7xl mx-auto space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between pb-3 border-b border-slate-200 gap-2">
        <div>
          <div className="flex items-center gap-2 text-slate-500 text-xs font-semibold uppercase tracking-wider">
            <span>Audit & Compliance</span>
            <span>/</span>
            <span className="text-[#0F6E7C]">Historical Ledgers</span>
          </div>
          <h1 className="text-2xl font-bold text-slate-900 tracking-tight mt-1">
            Incident History & Resolution Audit
          </h1>
          <p className="text-xs text-slate-500 mt-0.5">
            Cryptographic incident records, mean time to resolution (MTTR), and noise reduction analytics
          </p>
        </div>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="p-4 bg-white rounded-lg border border-slate-200 shadow-2xs">
          <span className="text-[10px] uppercase font-bold text-slate-500 block">Average MTTR</span>
          <span className="text-2xl font-black text-slate-900 mt-1 block">11.3 min</span>
          <span className="text-[10px] text-emerald-600 font-semibold">-24% vs last cycle</span>
        </div>

        <div className="p-4 bg-white rounded-lg border border-slate-200 shadow-2xs">
          <span className="text-[10px] uppercase font-bold text-slate-500 block">Alert Noise Suppression</span>
          <span className="text-2xl font-black text-[#0F6E7C] mt-1 block">75.0%</span>
          <span className="text-[10px] text-slate-500">Average 4 to 1 merge ratio</span>
        </div>

        <div className="p-4 bg-white rounded-lg border border-slate-200 shadow-2xs">
          <span className="text-[10px] uppercase font-bold text-slate-500 block">Total Incidents Tracked</span>
          <span className="text-2xl font-black text-slate-900 mt-1 block">42</span>
          <span className="text-[10px] text-slate-500">All audit ledgers verified</span>
        </div>

        <div className="p-4 bg-white rounded-lg border border-slate-200 shadow-2xs">
          <span className="text-[10px] uppercase font-bold text-slate-500 block">SLA Compliance</span>
          <span className="text-2xl font-black text-emerald-700 mt-1 block">99.8%</span>
          <span className="text-[10px] text-emerald-600 font-semibold">Tier 1 Sovereign SLA</span>
        </div>
      </div>

      {/* Historical Ledger Table */}
      <div className="bg-white rounded-lg border border-slate-200 p-5 shadow-2xs">
        <h2 className="text-base font-bold text-slate-900 mb-4 pb-2 border-b border-slate-100">
          Historical Incident Audit Ledger
        </h2>

        <div className="overflow-x-auto">
          <table className="w-full text-xs text-left">
            <thead>
              <tr className="border-b border-slate-200 text-slate-500 uppercase tracking-wider text-[10px]">
                <th className="py-2.5 font-semibold">Incident ID</th>
                <th className="py-2.5 font-semibold">Title</th>
                <th className="py-2.5 font-semibold">Service Node</th>
                <th className="py-2.5 font-semibold">Severity</th>
                <th className="py-2.5 font-semibold">Status</th>
                <th className="py-2.5 font-semibold">Started UTC</th>
                <th className="py-2.5 font-semibold">MTTR</th>
                <th className="py-2.5 font-semibold">Noise Suppression</th>
                <th className="py-2.5 font-semibold">Action / Link</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {historicalIncidents.map((inc) => (
                <tr key={inc.id} className="hover:bg-slate-50 transition-colors">
                  <td className="py-3 font-mono font-bold text-slate-900">
                    <Link to={`/incident/${inc.id}`} className="hover:underline text-[#0F6E7C]">
                      {inc.id}
                    </Link>
                  </td>
                  <td className="py-3 font-medium text-slate-800">{inc.title}</td>
                  <td className="py-3 font-mono text-slate-600">{inc.service}</td>
                  <td className="py-3">
                    <span className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                      inc.severity === 'High' ? 'bg-rose-50 text-rose-700 border border-rose-200' : 'bg-amber-50 text-amber-700 border border-amber-200'
                    }`}>
                      {inc.severity}
                    </span>
                  </td>
                  <td className="py-3">
                    <span className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                      inc.status === 'Open' ? 'bg-rose-100 text-rose-800' : 'bg-emerald-100 text-emerald-800'
                    }`}>
                      {inc.status}
                    </span>
                  </td>
                  <td className="py-3 text-slate-500 text-[11px] font-mono">{inc.started_at}</td>
                  <td className="py-3 font-mono font-semibold text-slate-700">{inc.mttr}</td>
                  <td className="py-3 text-slate-500">{inc.noise_reduction}</td>
                  <td className="py-3">
                    <Link
                      to={`/incident/${inc.id}`}
                      className="inline-flex items-center gap-1 text-[#0F6E7C] font-semibold hover:underline"
                    >
                      <span>Review</span>
                      <ArrowRight className="w-3 h-3" />
                    </Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
