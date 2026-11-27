import React from 'react';
import { NavLink, Link } from 'react-router-dom';
import {
  LayoutDashboard,
  AlertTriangle,
  ShieldCheck,
  Cpu,
  History,
  ExternalLink,
  ShieldAlert,
  Server
} from 'lucide-react';

export const Sidebar: React.FC = () => {
  const navItems = [
    { name: 'Overview', to: '/', icon: LayoutDashboard },
    { name: 'Incident Detail', to: '/incident/INC-0042', icon: AlertTriangle },
    { name: 'Egress Proof & Privacy', to: '/egress', icon: ShieldCheck },
    { name: 'Simulator & Reliability', to: '/simulator', icon: Cpu },
    { name: 'Incident History', to: '/history', icon: History },
  ];

  return (
    <aside className="w-64 bg-white border-r border-slate-200 flex flex-col justify-between h-screen sticky top-0 shrink-0 select-none">
      <div>
        {/* Brand Header */}
        <div className="p-5 border-b border-slate-100">
          <Link to="/" className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-lg bg-[#0F6E7C] flex items-center justify-center text-white shadow-sm font-bold text-lg">
              C
            </div>
            <div>
              <div className="font-bold text-lg text-[#0F6E7C] tracking-tight leading-none">CICADA</div>
              <div className="text-[11px] text-slate-500 font-medium mt-1">Privacy-aware AIOps observability</div>
            </div>
          </Link>
        </div>

        {/* Navigation */}
        <nav className="p-3 space-y-1">
          {navItems.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              className={({ isActive }) =>
                `flex items-center gap-3 px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
                  isActive
                    ? 'bg-[#0F6E7C] text-white shadow-sm'
                    : 'text-slate-600 hover:text-slate-900 hover:bg-slate-50'
                }`
              }
            >
              <item.icon className="w-4 h-4 shrink-0" />
              <span>{item.name}</span>
            </NavLink>
          ))}

          <div className="pt-3 mt-3 border-t border-slate-100">
            <Link
              to="/status"
              target="_blank"
              className="flex items-center justify-between px-3 py-2 rounded-lg text-sm font-medium text-slate-600 hover:text-slate-900 hover:bg-slate-50"
            >
              <div className="flex items-center gap-3">
                <ExternalLink className="w-4 h-4 text-slate-400" />
                <span>Public Status Page</span>
              </div>
              <span className="text-[10px] uppercase font-bold tracking-wider px-1.5 py-0.5 rounded bg-emerald-50 text-emerald-700 border border-emerald-200">Live</span>
            </Link>
          </div>
        </nav>
      </div>

      {/* Sidebar Footer Metadata */}
      <div className="p-4 bg-slate-50/80 border-t border-slate-200 text-[11px] text-slate-500 space-y-2">
        <div>
          <span className="font-semibold text-slate-700 block text-[10px] uppercase tracking-wider">Tenant</span>
          <span className="text-slate-900 font-medium">Education Department</span>
        </div>
        <div>
          <span className="font-semibold text-slate-700 block text-[10px] uppercase tracking-wider">Region</span>
          <div className="flex items-center gap-1.5 text-slate-900 font-medium">
            <span className="w-1.5 h-1.5 rounded-full bg-emerald-500"></span>
            <span>ap-south (sovereign boundary)</span>
          </div>
        </div>
        <div className="pt-2 border-t border-slate-200 flex items-center justify-between">
          <div>
            <span className="font-semibold text-slate-700 block text-[10px] uppercase tracking-wider">Signed In As</span>
            <span className="text-slate-900 font-medium">IT Administrator</span>
          </div>
          <Link
            to="/login"
            className="px-2 py-1 rounded text-[11px] font-medium text-[#0F6E7C] bg-white border border-slate-200 hover:bg-slate-50 transition-colors shadow-2xs"
          >
            Session
          </Link>
        </div>
      </div>
    </aside>
  );
};
