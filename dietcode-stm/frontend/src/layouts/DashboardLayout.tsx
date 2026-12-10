import { Outlet, NavLink } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { ShieldAlert, Database, Clock, Activity, Settings, LayoutDashboard } from 'lucide-react';
import { fetchDataSourceStatus } from '../api/client';

export default function DashboardLayout() {
  const timestamp = new Date().toISOString().replace('T', ' ').substring(0, 19) + ' UTC';
  
  const { data: statusData } = useQuery({
    queryKey: ['data-source-status'],
    queryFn: fetchDataSourceStatus,
    refetchInterval: 30000
  });

  return (
    <div className="app-container">
      {/* TOP STATUS / COMMAND BAR */}
      <header className="top-bar">
        <div className="top-bar-section">
          <div className="flex-row-small">
            <ShieldAlert size={16} className="text-safe" />
            <span className="font-bold text-base text-primary">DIETCODE STM</span>
          </div>
          <div className="flex-row-small" style={{ gap: '0.25rem' }}>
            <NavLink to="/" className={({ isActive }) => `btn ${isActive ? 'btn-primary' : ''}`} style={{ padding: '0.1rem 0.4rem', border: 'none', background: 'transparent' }}>
              <LayoutDashboard size={12} /> OP CENTER
            </NavLink>
            <NavLink to="/system" className={({ isActive }) => `btn ${isActive ? 'btn-primary' : ''}`} style={{ padding: '0.1rem 0.4rem', border: 'none', background: 'transparent' }}>
              <Activity size={12} /> SYS
            </NavLink>
            <NavLink to="/settings" className={({ isActive }) => `btn ${isActive ? 'btn-primary' : ''}`} style={{ padding: '0.1rem 0.4rem', border: 'none', background: 'transparent' }}>
              <Settings size={12} /> SET
            </NavLink>
          </div>
        </div>
        
        <div className="top-bar-section">
          {statusData ? (
            <div className="flex-row-small text-secondary">
              <Database size={12}/> DATA SRC: 
              <span className={statusData.mode === 'LIVE' ? "text-safe font-bold" : "text-warning font-bold"}>
                {statusData.mode}
              </span>
            </div>
          ) : (
            <div className="flex-row-small text-secondary">DATA SRC: <span className="text-secondary">LOADING</span></div>
          )}
          
          <div className="flex-row-small text-secondary font-mono">
            <Clock size={12}/> LAST UPDATE: <span className="text-primary">{timestamp}</span>
          </div>
          
          <div className="badge badge-outline" style={{ borderColor: 'var(--color-safe)', color: 'var(--color-safe)' }}>
            SYS: NOMINAL
          </div>
        </div>
      </header>

      {/* Dynamic Content Area */}
      <main className="content-area">
        <Outlet />
      </main>
    </div>
  );
}
