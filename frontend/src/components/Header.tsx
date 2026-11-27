import React from 'react';
import { useQuery } from '@tanstack/react-query';
import { fetchLocalStatus } from '../api/client';
import { RefreshCw, Shield, User } from 'lucide-react';

export const Header: React.FC = () => {
  const { data: status, refetch, isFetching } = useQuery({
    queryKey: ['localStatus'],
    queryFn: fetchLocalStatus,
    refetchInterval: 2000,
  });

  const activeScenario = status?.active_scenario || 'normal';
  const scenarioLabels: Record<string, string> = {
    normal: 'Normal Operations',
    db_slowdown: 'Scenario: DB Slowdown (Active)',
    server_overload: 'Scenario: Server Overload (Active)',
    network_failure: 'Scenario: Network Failure (Active)',
    suspicious_logins: 'Scenario: Suspicious Logins (Active)',
    saas_outage: 'Scenario: SaaS Outage (Active)',
    secret_in_log: 'Scenario: Secret in Log (Active)',
    duplicate_out_of_order: 'Scenario: Dups & Out-of-Order (Active)',
  };

  const isScenarioActive = activeScenario !== 'normal';

  return (
    <header className="h-14 bg-white border-b border-slate-200 px-6 flex items-center justify-between sticky top-0 z-10 shrink-0">
      <div className="flex items-center gap-3">
        {/* Environment Badge */}
        <div className="flex items-center gap-2 px-3 py-1 bg-slate-100 rounded-md border border-slate-200 text-xs font-medium text-slate-700">
          <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse"></span>
          <span>Scholarship Portal (Production)</span>
        </div>

        {/* Active Scenario Indicator */}
        {isScenarioActive ? (
          <div className="px-3 py-1 rounded-md text-xs font-semibold bg-rose-50 text-rose-700 border border-rose-200 flex items-center gap-1.5 animate-pulse">
            <span className="w-1.5 h-1.5 rounded-full bg-rose-600"></span>
            <span>{scenarioLabels[activeScenario] || activeScenario}</span>
          </div>
        ) : (
          <div className="px-3 py-1 rounded-md text-xs font-medium bg-emerald-50 text-emerald-700 border border-emerald-200 flex items-center gap-1.5">
            <span className="w-1.5 h-1.5 rounded-full bg-emerald-600"></span>
            <span>Baseline Operational</span>
          </div>
        )}
      </div>

      <div className="flex items-center gap-4 text-xs text-slate-600">
        <div className="hidden sm:flex items-center gap-1.5 px-2.5 py-1 bg-slate-50 border border-slate-200 rounded-md text-slate-600">
          <Shield className="w-3.5 h-3.5 text-[#0F6E7C]" />
          <span>Sovereignty: In-Region Retained (ap-south)</span>
        </div>

        <button
          onClick={() => refetch()}
          className="flex items-center gap-1 px-2.5 py-1 rounded-md border border-slate-200 hover:bg-slate-50 text-slate-700 font-medium transition-colors cursor-pointer"
        >
          <RefreshCw className={`w-3 h-3 text-slate-500 ${isFetching ? 'animate-spin' : ''}`} />
          <span>Poll Now</span>
        </button>

        <div className="flex items-center gap-2 pl-3 border-l border-slate-200">
          <div className="w-7 h-7 rounded-full bg-slate-200 flex items-center justify-center text-slate-700 font-semibold text-xs border border-slate-300">
            <User className="w-4 h-4" />
          </div>
        </div>
      </div>
    </header>
  );
};
