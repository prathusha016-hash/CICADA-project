
import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Lock,
  Mail,
  ShieldCheck,
  ArrowRight
} from 'lucide-react';

import { supabase } from '../lib/supabase';

export const LoginPage: React.FC = () => {
  const navigate = useNavigate();

  const [email, setEmail] = useState('it.admin@education.state.gov.in');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    setLoading(true);
    setError(null);

    try {
      const { data, error } = await supabase.auth.signInWithPassword({
        email,
        password
      });

      if (error) {
        throw error;
      }

      if (!data.session) {
        throw new Error('Login successful, but no session was returned.');
      }

      localStorage.setItem(
        'cicada_auth_token',
        data.session.access_token
      );

      navigate('/');
    } catch (err) {
      setError(
        err instanceof Error ? err.message : 'Login failed. Please try again.'
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#F4F6F8] flex flex-col justify-center items-center p-6 antialiased font-sans">
      <div className="w-full max-w-md bg-white rounded-xl border border-slate-200 p-8 shadow-sm space-y-6">

        <div className="text-center space-y-2">
          <div className="w-12 h-12 rounded-xl bg-[#0F6E7C] text-white flex items-center justify-center font-bold text-2xl mx-auto shadow-2xs">
            C
          </div>

          <h1 className="text-2xl font-bold text-slate-900 tracking-tight">
            CICADA
          </h1>

          <p className="text-xs text-slate-500 font-medium">
            State Department of Higher Education · Sovereign AIOps
          </p>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">

          <div className="space-y-1">
            <label className="text-xs font-semibold text-slate-700 block">
              Departmental Email
            </label>

            <div className="relative">
              <Mail className="w-4 h-4 text-slate-400 absolute left-3 top-3" />

              <input
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
                className="w-full pl-9 pr-3 py-2 text-xs rounded-lg border border-slate-200 focus:outline-none focus:ring-2 focus:ring-[#0F6E7C]/20 focus:border-[#0F6E7C] transition-all text-slate-900 bg-white"
                placeholder="name@department.gov.in"
              />
            </div>
          </div>

          <div className="space-y-1">
            <div className="flex items-center justify-between">
              <label className="text-xs font-semibold text-slate-700 block">
                Password
              </label>

              <span className="text-[11px] text-slate-400">
                Supabase Authentication
              </span>
            </div>

            <div className="relative">
              <Lock className="w-4 h-4 text-slate-400 absolute left-3 top-3" />

              <input
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
                className="w-full pl-9 pr-3 py-2 text-xs rounded-lg border border-slate-200 focus:outline-none focus:ring-2 focus:ring-[#0F6E7C]/20 focus:border-[#0F6E7C] transition-all text-slate-900 bg-white"
                placeholder="Enter your password"
              />
            </div>
          </div>

          {error && (
            <div className="text-xs text-red-600 bg-red-50 border border-red-200 rounded-lg p-3">
              {error}
            </div>
          )}

          <div className="flex items-center justify-between text-xs text-slate-600">
            <span>Secure administrator session</span>

            <span className="text-[11px] font-mono text-[#0F6E7C] font-semibold">
              ap-south
            </span>
          </div>

          <button
            type="submit"
            disabled={loading}
            className="w-full py-2.5 rounded-lg bg-[#0F6E7C] hover:bg-[#0c5964] text-white text-xs font-bold shadow-2xs transition-colors flex items-center justify-center gap-2 cursor-pointer disabled:opacity-60"
          >
            {loading ? (
              <span>Authenticating Session...</span>
            ) : (
              <>
                <span>Sign In as IT Administrator</span>
                <ArrowRight className="w-4 h-4" />
              </>
            )}
          </button>

        </form>

        <div className="pt-4 border-t border-slate-100 flex items-start gap-2.5 text-[11px] text-slate-500 leading-snug">
          <ShieldCheck className="w-4 h-4 text-emerald-600 shrink-0 mt-0.5" />

          <span>
            Authentication powered by Supabase Auth.
            Dashboard access requires a valid authenticated session.
          </span>
        </div>

      </div>
    </div>
  );
};
