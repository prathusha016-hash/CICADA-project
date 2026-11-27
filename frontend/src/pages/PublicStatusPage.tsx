import React from 'react';
import { useQuery } from '@tanstack/react-query';
import { fetchPublicStatus } from '../api/client';
import {
  CheckCircle2,
  AlertTriangle,
  XCircle,
  Clock,
  Shield,
  HelpCircle,
  FileText,
  UserCheck,
  Upload
} from 'lucide-react';

export const PublicStatusPage: React.FC = () => {
  const { data: status } = useQuery({
    queryKey: ['publicStatus'],
    queryFn: fetchPublicStatus,
    refetchInterval: 3000,
  });

  const mode = status?.current_system_mode || 'Operational';
  const notice = status?.citizen_notice || 'All systems are operational. Scholarship submissions and document uploads are working smoothly.';
  const lastUpdated = status?.last_updated || '14:35 UTC';

  const getStatusColor = (currentMode: string) => {
    switch (currentMode) {
      case 'Operational':
        return {
          banner: 'bg-emerald-600 text-white',
          badge: 'bg-emerald-100 text-emerald-800 border-emerald-300',
          icon: CheckCircle2,
          headline: 'All Systems Operational',
        };
      case 'Degraded':
        return {
          banner: 'bg-amber-500 text-white',
          badge: 'bg-amber-100 text-amber-800 border-amber-300',
          icon: AlertTriangle,
          headline: 'Some Features Are Running Slowly',
        };
      case 'Unavailable':
      default:
        return {
          banner: 'bg-rose-600 text-white',
          badge: 'bg-rose-100 text-rose-800 border-rose-300',
          icon: XCircle,
          headline: 'System Unavailable for Scheduled Maintenance',
        };
    }
  };

  const statusStyle = getStatusColor(mode);
  const StatusIcon = statusStyle.icon;

  const services = status?.services || [
    {
      name: 'Portal Login',
      description: 'Student and parent login is working as expected.',
      status: 'Operational'
    },
    {
      name: 'Application Submission',
      description: mode === 'Operational'
        ? 'Final application submission is operating normally.'
        : 'Submitting final application forms may take a few moments longer than usual. Please do not refresh the page while saving.',
      status: mode === 'Operational' ? 'Operational' : 'Running Slow'
    },
    {
      name: 'Document Upload',
      description: 'Uploading certificates, identity proofs, and mark sheets is working normally.',
      status: 'Operational'
    }
  ];

  const guidance = status?.guidance || [
    'If you are submitting an application today, please allow up to 60 seconds for confirmation.',
    'The application deadline has been extended to accommodate maintenance.',
    'Your saved drafts are completely safe and secure.'
  ];

  return (
    <div className="min-h-screen bg-[#F4F6F8] font-sans text-slate-800 antialiased flex flex-col justify-between">
      {/* Citizen Header */}
      <header className="bg-white border-b border-slate-200 py-4 px-6 shadow-2xs">
        <div className="max-w-4xl mx-auto flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-lg bg-[#0F6E7C] text-white flex items-center justify-center font-bold text-lg shadow-2xs">
              C
            </div>
            <div>
              <div className="text-base font-bold text-slate-900 leading-tight">
                State Department of Higher Education
              </div>
              <div className="text-xs text-slate-500 font-medium">
                National & State Scholarship Application Portal · Public Service Status
              </div>
            </div>
          </div>

          <div className="flex items-center gap-2 text-xs text-slate-500 font-mono">
            <Clock className="w-3.5 h-3.5" />
            <span>Updated {lastUpdated}</span>
          </div>
        </div>
      </header>

      {/* Main Container */}
      <main className="max-w-4xl w-full mx-auto px-6 py-8 flex-1 space-y-6">
        {/* Status Hero Card */}
        <div className={`p-6 rounded-xl shadow-sm ${statusStyle.banner} flex flex-col sm:flex-row sm:items-center justify-between gap-4`}>
          <div className="flex items-start sm:items-center gap-4">
            <div className="w-12 h-12 rounded-full bg-white/20 flex items-center justify-center shrink-0">
              <StatusIcon className="w-7 h-7 text-white" />
            </div>
            <div>
              <span className="text-xs font-semibold uppercase tracking-wider text-white/80 block">Current Status</span>
              <h1 className="text-2xl font-black text-white tracking-tight">{statusStyle.headline}</h1>
              <p className="text-sm text-white/90 mt-1 max-w-xl leading-relaxed">
                {notice}
              </p>
            </div>
          </div>

          <div className="shrink-0 self-start sm:self-center">
            <span className="px-3.5 py-1.5 rounded-full text-xs font-bold bg-white text-slate-900 shadow-2xs uppercase tracking-wider">
              {mode}
            </span>
          </div>
        </div>

        {/* Services Status Table */}
        <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-2xs">
          <h2 className="text-base font-bold text-slate-900 mb-4 pb-2 border-b border-slate-100">
            Citizen Services Health
          </h2>

          <div className="divide-y divide-slate-100">
            {services.map((svc: any, idx: number) => {
              const isSlow = svc.status === 'Running Slow';
              return (
                <div key={idx} className="py-4 flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                  <div>
                    <h3 className="text-sm font-bold text-slate-900">{svc.name}</h3>
                    <p className="text-xs text-slate-500 mt-0.5">{svc.description}</p>
                  </div>
                  <span className={`px-3 py-1 rounded-full text-xs font-bold shrink-0 self-start sm:self-center border ${
                    isSlow
                      ? 'bg-amber-50 text-amber-800 border-amber-300'
                      : 'bg-emerald-50 text-emerald-800 border-emerald-300'
                  }`}>
                    • {svc.status}
                  </span>
                </div>
              );
            })}
          </div>
        </div>

        {/* Important Student Information & Help */}
        <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-2xs space-y-3">
          <div className="flex items-center gap-2 text-slate-900 font-bold text-sm">
            <HelpCircle className="w-4 h-4 text-[#0F6E7C]" />
            <h3>Important Information for Applicants</h3>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-3 pt-1">
            {guidance.map((tip: string, idx: number) => (
              <div key={idx} className="p-3.5 rounded-lg bg-slate-50 border border-slate-200 text-xs text-slate-700 leading-relaxed">
                <span className="font-bold text-[#0F6E7C] block mb-1">Notice #{idx + 1}</span>
                {tip}
              </div>
            ))}
          </div>
        </div>
      </main>

      {/* Citizen Footer */}
      <footer className="bg-white border-t border-slate-200 py-6 px-6 text-center text-xs text-slate-500">
        <div className="max-w-4xl mx-auto space-y-1">
          <p className="font-medium text-slate-700">
            Official Public Portal · State Department of Higher Education
          </p>
          <p className="text-[11px] text-slate-400">
            This public page displays real-time operational status for students and parents. Technical internal telemetry is not shown.
          </p>
        </div>
      </footer>
    </div>
  );
};
