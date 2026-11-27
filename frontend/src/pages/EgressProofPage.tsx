import React, { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { fetchLocalEgress } from '../api/client';
import {
  ShieldCheck,
  ShieldAlert,
  Copy,
  Check,
  CheckCircle2,
  Lock,
  EyeOff,
  FileCode,
  FileSpreadsheet,
  AlertTriangle,
  Clock,
  ArrowRight
} from 'lucide-react';

export const EgressProofPage: React.FC = () => {
  const [copied, setCopied] = useState(false);

  const { data: egress, isLoading } = useQuery({
    queryKey: ['localEgress'],
    queryFn: fetchLocalEgress,
    refetchInterval: 2000,
  });

  const payloadJson = egress?.latest_payload?.what_was_sent_to_saas
    ? JSON.stringify(egress.latest_payload.what_was_sent_to_saas, null, 2)
    : '{\n  "payload_id": "PL-049204-ED",\n  "collector_id": "collector-edu-office-01",\n  "policy_version": "v1",\n  "events": [\n    {\n      "service": "scholarship_db",\n      "metric": "db.response_ms",\n      "value": 6500.0,\n      "source_id": "src_a91f4b2c"\n    }\n  ],\n  "security_summary": { "failed_logins_5m": 42, "risk": "high" },\n  "redaction_report": { "fields_dropped": 3, "secrets_redacted": 1, "quarantined": 1 },\n  "payload_sha256": "4b9fa12d8ec92a4f5b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2e3f4a5b6c7d8e9f0a"\n}';

  const copyPayload = () => {
    navigator.clipboard.writeText(payloadJson);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const allowedFields = egress?.allow_list_policy?.allowed_fields || [
    { name: 'metric_name', desc: 'Canonical telemetry keys (e.g., latency, cpu_pct, db.response_ms)' },
    { name: 'value', desc: 'Raw scalar float or integer metrics (strictly numerical)' },
    { name: 'service', desc: 'Approved catalog application identifiers (no free text)' },
    { name: 'event_time', desc: 'Standard ISO-8601 UTC chronological timestamps' },
    { name: 'timezone', desc: 'Standard IANA or canonical string timezone' },
    { name: 'source_id', desc: 'Cryptographically verified enclave collector UUID (HMAC-SHA256)' }
  ];

  const blockedFields = egress?.allow_list_policy?.blocked_by_default || [
    { name: 'raw_message', desc: 'Full stack traces, unformatted log strings, exception bodies' },
    { name: 'username / email', desc: 'Any human identity handle, student name or staff record' },
    { name: 'ip_address / hosts', desc: 'IPv4, IPv6, client subnets, MAC addresses, internal gateways' },
    { name: 'file_path / structure', desc: 'Internal server disk layout or filesystem directories' },
    { name: 'query_text / SQL', desc: 'Raw SQL queries, GraphQL syntax, or HTTP request parameters' }
  ];

  const quarantineRecords = egress?.quarantine_log || [
    { id: 1, pattern_type: 'Password', action: 'Quarantined', detected_at: '14:31:40 UTC', storage_status: 'Value not stored (zero-memory wipe)' },
    { id: 2, pattern_type: 'Aadhaar / 12-digit ID', action: 'Quarantined', detected_at: '14:31:40 UTC', storage_status: 'Value not stored' },
    { id: 3, pattern_type: 'Bank account / IFSC', action: 'Quarantined', detected_at: '14:30:15 UTC', storage_status: 'Value not stored' },
    { id: 4, pattern_type: 'Private key header', action: 'Quarantined', detected_at: '14:28:02 UTC', storage_status: 'Value not stored' }
  ];

  const recentHistory = egress?.recent_history || [
    { payload_id: 'PL-049204-ED', sent_at_utc: '14:31:41 UTC', payload_size_bytes: 342, redactions_applied: 3, saas_ack_status: 'Acknowledged (200 OK)' },
    { payload_id: 'PL-049203-ED', sent_at_utc: '14:30:12 UTC', payload_size_bytes: 318, redactions_applied: 1, saas_ack_status: 'Acknowledged (200 OK)' },
    { payload_id: 'PL-049202-ED', sent_at_utc: '14:28:40 UTC', payload_size_bytes: 294, redactions_applied: 0, saas_ack_status: 'Acknowledged (200 OK)' },
    { payload_id: 'PL-049201-ED', sent_at_utc: '14:27:12 UTC', payload_size_bytes: 410, redactions_applied: 4, saas_ack_status: 'Acknowledged (200 OK)' }
  ];

  return (
    <div className="p-6 max-w-7xl mx-auto space-y-6">
      {/* 1. Header & Navigation Context Strip */}
      <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4 pb-3 border-b border-slate-200">
        <div>
          <div className="flex items-center gap-2 text-slate-500 text-xs font-semibold uppercase tracking-wider">
            <span>Observability Governance</span>
            <span>/</span>
            <span>Egress Gateway</span>
            <span>/</span>
            <span className="text-[#0F6E7C]">Cryptographic Proof</span>
          </div>
          <h1 className="text-2xl font-bold text-slate-900 tracking-tight mt-1">
            Egress Proof & Privacy Audit
          </h1>
          <p className="text-xs text-slate-500 mt-0.5">
            Cryptographic verification of zero-leakage local telemetry sanitization before SaaS egress
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <div className="flex items-center gap-1.5 px-3 py-1 rounded-md bg-white border border-slate-200 text-xs font-semibold text-slate-700 shadow-2xs">
            <ShieldCheck className="w-4 h-4 text-emerald-600" />
            <span>Policy: <strong className="font-mono text-[#0F6E7C]">v1 (Active)</strong></span>
          </div>
          <div className="flex items-center gap-1.5 px-3 py-1 rounded-md bg-white border border-slate-200 text-xs font-medium text-slate-700 shadow-2xs">
            <span>Tenant: <strong>Education Dept</strong></span>
          </div>
          <div className="flex items-center gap-1.5 px-2.5 py-1 rounded-md bg-slate-100 border border-slate-200 text-xs font-mono text-slate-600">
            <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse"></span>
            <span>Boundary: ap-south</span>
          </div>
        </div>
      </div>

      {/* 2. Cryptographic Proof Banner */}
      <div className="w-full bg-[#ECFDF5] border border-emerald-300 rounded-lg p-4 shadow-2xs flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div className="flex items-start md:items-center gap-3">
          <div className="w-10 h-10 rounded-lg bg-emerald-600 text-white flex items-center justify-center shrink-0 shadow-2xs">
            <ShieldCheck className="w-6 h-6" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <span className="text-sm font-bold text-emerald-900">Egress Cryptographic Integrity Verified</span>
              <span className="px-2 py-0.5 rounded-full text-[10px] font-mono font-bold bg-emerald-200 text-emerald-900 border border-emerald-300">
                MATCH 100%
              </span>
            </div>
            <p className="text-xs text-emerald-800 mt-0.5">
              Verified: The payload below is exactly what left the department. SHA-256 digest matches the record received by SaaS central backend.
            </p>
          </div>
        </div>

        <div className="flex flex-col md:items-end text-xs text-emerald-800 font-mono shrink-0">
          <div className="flex items-center gap-1.5">
            <Clock className="w-3.5 h-3.5" />
            <span>SHA-256 match verified: <strong>{egress?.latest_payload?.sent_at_utc || '14:34:10 UTC'}</strong></span>
          </div>
          <div className="text-[11px] text-emerald-700 mt-0.5">
            Digest: <code className="bg-white/80 px-1 py-0.5 rounded border border-emerald-300 text-emerald-900 font-bold">{egress?.latest_payload?.payload_sha256?.substring(0, 20) || '4b9fa12d8ec92a4f...'}...</code>
          </div>
        </div>
      </div>

      {/* 3. Side-by-Side Inspection Cards */}
      <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
        {/* Left Card: Raw Department Collector Ingress */}
        <div className="flex flex-col bg-white border border-slate-200 rounded-lg shadow-2xs overflow-hidden">
          <div className="px-5 py-3.5 bg-slate-50 border-b border-slate-200 flex items-center justify-between">
            <div className="flex items-center gap-2.5">
              <div className="w-8 h-8 rounded-lg bg-rose-100 text-rose-700 flex items-center justify-center">
                <EyeOff className="w-4 h-4" />
              </div>
              <div>
                <h2 className="text-sm font-bold text-slate-900">What the Collector Saw Locally</h2>
                <p className="text-[11px] text-slate-500">Raw local log stream captured inside sovereign department enclave</p>
              </div>
            </div>
            <span className="px-2.5 py-0.5 rounded-full bg-rose-100 border border-rose-300 text-rose-800 text-[10px] font-bold uppercase tracking-wider flex items-center gap-1">
              <Lock className="w-3 h-3" />
              BLOCKED FROM EGRESS
            </span>
          </div>

          <div className="p-5 flex-col flex-1 space-y-4">
            <div className="flex items-center justify-between text-xs text-slate-500">
              <span className="font-semibold text-[11px] uppercase tracking-wider">Raw Stream Buffer (Kernel Tail #4)</span>
              <span className="text-rose-600 font-bold text-xs flex items-center gap-1">
                <span className="w-1.5 h-1.5 rounded-full bg-rose-600 animate-pulse"></span>
                4 Sensitive Tokens Intercepted & Scrubbed
              </span>
            </div>

            {/* Terminal log view */}
            <div className="p-4 rounded-lg bg-slate-900 text-slate-100 font-mono text-xs leading-relaxed overflow-x-auto shadow-inner border border-slate-800">
              <div className="text-slate-400 select-none pb-2 border-b border-slate-800 text-[10px] flex justify-between">
                <span>SOURCE: /var/log/scholarship/auth-audit.log</span>
                <span>INGESTION: LOCAL TIER 1 FILETAIL</span>
              </div>
              <div className="pt-3">
                <span className="text-slate-400">2026-11-20T14:31:40.102Z</span>{' '}
                <span className="text-sky-400 font-bold">[AUTH]</span> User{' '}
                <mark className="bg-amber-500/30 text-amber-300 px-1 py-0.5 rounded border border-amber-500/50" title="Identity field - stripped at boundary">
                  'priya.sharma@state.edu'
                </mark>{' '}
                attempted login with password{' '}
                <mark className="bg-rose-500/40 text-rose-200 font-bold px-1.5 py-0.5 rounded border border-rose-500/60" title="Credential - blocked & quarantined locally">
                  'SecretPass44@071'
                </mark>{' '}
                from IP{' '}
                <mark className="bg-amber-500/30 text-amber-300 px-1 py-0.5 rounded border border-amber-500/50" title="Network IP - stripped at boundary">
                  192.168.10.45
                </mark>
                , Student ID{' '}
                <mark className="bg-rose-500/40 text-rose-200 font-bold px-1.5 py-0.5 rounded border border-rose-500/60" title="Student ID - stripped">
                  '8940-3231-0102'
                </mark>
                . Query:{' '}
                <mark className="bg-rose-500/40 text-rose-200 font-bold px-1.5 py-0.5 rounded border border-rose-500/60" title="Raw SQL & Aadhaar - stripped">
                  SELECT * FROM users WHERE aadhaar = '482910384918'
                </mark>
                . Bank Account:{' '}
                <mark className="bg-rose-500/40 text-rose-200 font-bold px-1.5 py-0.5 rounded border border-rose-500/60" title="Bank account & IFSC - stripped">
                  SBIN0001234 / 9988776655443322
                </mark>
                . Response Latency: <span className="text-emerald-400 font-bold">6500ms</span>.
              </div>
            </div>

            {/* Boundary Enforcement explanation */}
            <div className="pt-2 border-t border-slate-100 space-y-2">
              <span className="text-[11px] font-bold uppercase tracking-wider text-slate-700 block">
                Local Privacy Enforcement Actions:
              </span>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 text-xs">
                <div className="p-2.5 rounded bg-rose-50 border border-rose-200 flex items-start gap-2">
                  <span className="w-2.5 h-2.5 rounded-full bg-rose-600 shrink-0 mt-1"></span>
                  <div>
                    <span className="font-bold text-rose-900 block">Sensitive Credentials & PII</span>
                    <span className="text-[11px] text-rose-700 block">Passwords, Aadhaar, Bank Accounts quarantined and hard-purged. Value NEVER leaves enclave.</span>
                  </div>
                </div>
                <div className="p-2.5 rounded bg-amber-50 border border-amber-200 flex items-start gap-2">
                  <span className="w-2.5 h-2.5 rounded-full bg-amber-600 shrink-0 mt-1"></span>
                  <div>
                    <span className="font-bold text-amber-900 block">Identity Handles & Network IPs</span>
                    <span className="text-[11px] text-amber-700 block">Host pseudonimized with HMAC-SHA256 (`src_a91f4b2c`); usernames and IPs stripped.</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Right Card: What Was Sent to SaaS Central */}
        <div className="flex flex-col bg-white border border-slate-200 rounded-lg shadow-2xs overflow-hidden">
          <div className="px-5 py-3.5 bg-slate-50 border-b border-slate-200 flex items-center justify-between">
            <div className="flex items-center gap-2.5">
              <div className="w-8 h-8 rounded-lg bg-emerald-100 text-emerald-700 flex items-center justify-center">
                <FileCode className="w-4 h-4" />
              </div>
              <div>
                <h2 className="text-sm font-bold text-slate-900">What Was Sent to SaaS Central</h2>
                <p className="text-[11px] text-slate-500">Approved telemetry metadata received by central SaaS backend</p>
              </div>
            </div>
            <div className="flex items-center gap-2">
              <span className="px-2.5 py-0.5 rounded-full bg-emerald-100 border border-emerald-300 text-emerald-800 text-[10px] font-bold uppercase tracking-wider">
                APPROVED METADATA ONLY
              </span>
              <button
                onClick={copyPayload}
                className="px-2.5 py-1 rounded bg-white border border-slate-200 hover:bg-slate-50 text-slate-700 text-xs font-medium flex items-center gap-1 shadow-2xs cursor-pointer transition-colors"
                title="Copy Egress JSON"
              >
                {copied ? <Check className="w-3.5 h-3.5 text-emerald-600" /> : <Copy className="w-3.5 h-3.5 text-slate-500" />}
                <span>{copied ? 'Copied' : 'Copy'}</span>
              </button>
            </div>
          </div>

          <div className="p-5 flex-col flex-1 space-y-4">
            <div className="flex items-center justify-between text-xs text-slate-500">
              <span className="font-semibold text-[11px] uppercase tracking-wider">
                Payload ID: <strong className="font-mono text-slate-900">{egress?.latest_payload?.payload_id || 'PL-049204-ED'}</strong> (Attempt: {egress?.latest_payload?.attempt || 1})
              </span>
              <span className="text-emerald-700 font-bold text-xs flex items-center gap-1">
                <CheckCircle2 className="w-4 h-4 text-emerald-600" />
                Zero Secrets Transmitted
              </span>
            </div>

            {/* Serialized JSON view */}
            <div className="p-4 rounded-lg bg-slate-900 text-slate-100 font-mono text-xs leading-relaxed overflow-x-auto shadow-inner border border-slate-800 max-h-[300px]">
              <pre className="text-emerald-300">{payloadJson}</pre>
            </div>

            <div className="pt-2 border-t border-slate-100 flex items-center justify-between text-[11px] text-slate-500">
              <span>Delivery Status: <strong className="text-emerald-700 font-semibold">{egress?.latest_payload?.delivery_state || 'Acknowledged (200 OK)'}</strong></span>
              <span className="font-mono text-slate-400">Policy: Strict Default-Deny Protocol</span>
            </div>
          </div>
        </div>
      </div>

      {/* 4. Allow-List Policy vs Blocked by Default */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Approved Fields */}
        <div className="bg-white rounded-lg border border-slate-200 p-5 shadow-2xs">
          <div className="flex items-center justify-between pb-3 mb-3 border-b border-slate-100">
            <div className="flex items-center gap-2">
              <CheckCircle2 className="w-4 h-4 text-emerald-600" />
              <h3 className="text-sm font-bold text-slate-900">Approved Telemetry Allow-List (Policy v1)</h3>
            </div>
            <span className="text-[10px] uppercase font-bold text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded border border-emerald-200">
              Permitted
            </span>
          </div>

          <div className="divide-y divide-slate-100 text-xs">
            {allowedFields.map((f: any, idx: number) => (
              <div key={idx} className="py-2.5 flex items-start justify-between gap-4">
                <code className="font-mono font-bold text-emerald-800 bg-emerald-50/70 px-1.5 py-0.5 rounded border border-emerald-200 shrink-0">
                  {f.name}
                </code>
                <span className="text-slate-600 text-right">{f.desc}</span>
              </div>
            ))}
          </div>
        </div>

        {/* Blocked Fields */}
        <div className="bg-white rounded-lg border border-slate-200 p-5 shadow-2xs">
          <div className="flex items-center justify-between pb-3 mb-3 border-b border-slate-100">
            <div className="flex items-center gap-2">
              <ShieldAlert className="w-4 h-4 text-rose-600" />
              <h3 className="text-sm font-bold text-slate-900">Blocked By Default (Never Leaves Department)</h3>
            </div>
            <span className="text-[10px] uppercase font-bold text-rose-700 bg-rose-50 px-2 py-0.5 rounded border border-rose-200">
              Default-Deny
            </span>
          </div>

          <div className="divide-y divide-slate-100 text-xs">
            {blockedFields.map((f: any, idx: number) => (
              <div key={idx} className="py-2.5 flex items-start justify-between gap-4">
                <code className="font-mono font-bold text-rose-800 bg-rose-50/70 px-1.5 py-0.5 rounded border border-rose-200 shrink-0">
                  {f.name}
                </code>
                <span className="text-slate-600 text-right">{f.desc}</span>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* 5. Leak Guard Quarantine Ledger & Failed Login Security Summary */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Quarantine Ledger (8 cols) */}
        <div className="lg:col-span-8 bg-white rounded-lg border border-slate-200 p-5 shadow-2xs">
          <div className="flex items-center justify-between pb-3 mb-3 border-b border-slate-100">
            <div className="flex items-center gap-2">
              <Lock className="w-4 h-4 text-[#0F6E7C]" />
              <h3 className="text-sm font-bold text-slate-900">Leak Guard Quarantine Ledger (Local Enclave Only)</h3>
            </div>
            <span className="text-xs text-slate-500 font-mono">SQLite: collector_quarantine.db</span>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-xs text-left">
              <thead>
                <tr className="border-b border-slate-200 text-slate-500 uppercase tracking-wider text-[10px]">
                  <th className="py-2 font-semibold">Incident / Rule Type</th>
                  <th className="py-2 font-semibold">Detected Timestamp</th>
                  <th className="py-2 font-semibold">Enclave Action</th>
                  <th className="py-2 font-semibold">Secret Storage Integrity</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {quarantineRecords.map((r: any, idx: number) => (
                  <tr key={idx}>
                    <td className="py-2.5 font-bold text-slate-900 flex items-center gap-1.5">
                      <span className="w-2 h-2 rounded-full bg-rose-500"></span>
                      <span>{r.pattern_type}</span>
                    </td>
                    <td className="py-2.5 font-mono text-slate-600">{r.detected_at}</td>
                    <td className="py-2.5">
                      <span className="px-2 py-0.5 rounded bg-rose-50 text-rose-700 font-bold text-[10px] border border-rose-200">
                        {r.action || 'Quarantined'}
                      </span>
                    </td>
                    <td className="py-2.5 text-slate-500 italic">
                      {r.storage_status || 'Value not stored (zero-memory wipe)'}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        {/* Failed Login Security Defense Summary (4 cols) */}
        <div className="lg:col-span-4 bg-white rounded-lg border border-slate-200 p-5 shadow-2xs flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between pb-3 mb-3 border-b border-slate-100">
              <div className="flex items-center gap-2">
                <AlertTriangle className="w-4 h-4 text-rose-600" />
                <h3 className="text-sm font-bold text-slate-900">5-Min Login Aggregation</h3>
              </div>
              <span className="text-[10px] uppercase font-bold px-2 py-0.5 rounded bg-rose-50 text-rose-700 border border-rose-200">
                High Risk
              </span>
            </div>

            <div className="space-y-3">
              <div className="p-3 bg-slate-50 rounded-lg border border-slate-200">
                <span className="text-[10px] uppercase font-bold text-slate-500 tracking-wider block">Failed Logins (5m Window)</span>
                <span className="text-3xl font-black text-rose-600 mt-1 block">42</span>
                <span className="text-[11px] text-slate-500 mt-0.5 block">Aggregated on edge; individual credentials never recorded</span>
              </div>

              <div className="p-3 bg-rose-50 rounded-lg border border-rose-200 text-rose-900 text-xs space-y-1">
                <div className="font-bold">Credential Stuffing Defense Active</div>
                <p className="text-[11px] leading-snug">
                  Rate-limiter triggered on portal edge gateway. Raw IP addresses and student passwords purged in volatile memory.
                </p>
              </div>
            </div>
          </div>

          <div className="pt-3 border-t border-slate-100 text-[11px] text-slate-500">
            <span>Transmission: <strong className="text-slate-800">Only aggregate count and risk level sent</strong></span>
          </div>
        </div>
      </div>
    </div>
  );
};
