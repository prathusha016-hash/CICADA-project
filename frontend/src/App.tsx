
import React, { useEffect, useState } from 'react';
import { Routes, Route, useLocation, Navigate } from 'react-router-dom';
import { Sidebar } from './components/Sidebar';
import { Header } from './components/Header';
import { OverviewPage } from './pages/OverviewPage';
import { IncidentDetailPage } from './pages/IncidentDetailPage';
import { EgressProofPage } from './pages/EgressProofPage';
import { SimulatorPage } from './pages/SimulatorPage';
import { PublicStatusPage } from './pages/PublicStatusPage';
import { IncidentHistoryPage } from './pages/IncidentHistoryPage';
import { LoginPage } from './pages/LoginPage';
import { supabase } from './lib/supabase';

export const App: React.FC = () => {
  const location = useLocation();

  const [session, setSession] = useState<any>(null);
  const [checkingAuth, setCheckingAuth] = useState(true);

  useEffect(() => {
    const {
      data: { subscription },
    } = supabase.auth.onAuthStateChange((_event, session) => {
      setSession(session);
      setCheckingAuth(false);
    });

    supabase.auth.getSession().then(({ data, error }) => {
      if (!error) {
        setSession(data.session);
      }
      setCheckingAuth(false);
    });

    return () => subscription.unsubscribe();
  }, []);

  const isStandalonePage =
    location.pathname === '/status' ||
    location.pathname === '/login';

  if (location.pathname === '/status') {
    return <PublicStatusPage />;
  }

  if (location.pathname === '/login') {
    return <LoginPage />;
  }

  if (checkingAuth) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        Checking authentication...
      </div>
    );
  }

  if (!session) {
    return <Navigate to="/login" replace />;
  }

  return (
    <div className="flex min-h-screen bg-[#F4F6F8] font-sans antialiased text-slate-900">
      <Sidebar />
      <div className="flex-1 flex flex-col min-w-0">
        <Header />
        <main className="flex-1 overflow-y-auto">
          <Routes>
            <Route path="/" element={<OverviewPage />} />
            <Route path="/incident/:id" element={<IncidentDetailPage />} />
            <Route path="/egress" element={<EgressProofPage />} />
            <Route path="/simulator" element={<SimulatorPage />} />
            <Route path="/history" element={<IncidentHistoryPage />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </main>
      </div>
    </div>
  );
};

export default App;
