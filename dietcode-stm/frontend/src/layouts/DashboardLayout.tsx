import { Outlet, NavLink } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { Activity, LayoutDashboard, Crosshair, BarChart2, ShieldAlert, Settings, Database } from 'lucide-react';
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
      {/* Persistent Top Bar */}
      <header className="top-bar">
        <div className="top-bar-section">
          <div className="flex-row">
            <ShieldAlert size={20} className="text-safe" />
            <span className="font-bold text-lg">DIETCODE STM</span>
          </div>
          <div className="badge badge-outline">SYSTEM: OPERATIONAL</div>
        </div>
        
        <div className="top-bar-section text-sm text-secondary">
          {statusData && (
            <span style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <Database size={14}/> 
              DATA SOURCE: 
              <span className={statusData.mode === 'LIVE' ? "text-safe font-bold" : "text-warning font-bold"}>
                {statusData.mode === 'LIVE' ? 'LIVE / EXTERNAL' : 'DEMO / SYNTHETIC'}
              </span>
            </span>
          )}
          <span>LAST UPDATE: <span className="text-primary font-mono">{timestamp}</span></span>
          <span>DOMAIN: SPACE TRAFFIC MANAGEMENT</span>
        </div>
      </header>

      <div className="main-layout">
        {/* Persistent Sidebar */}
        <nav className="sidebar">
          <div className="flex-col" style={{ padding: '1rem 0' }}>
            <NavLink to="/" className={({ isActive }) => (isActive ? 'nav-link active' : 'nav-link')} end>
              <div className="flex-row"><LayoutDashboard size={18} /> OVERVIEW</div>
            </NavLink>
            <NavLink to="/conjunctions" className={({ isActive }) => (isActive ? 'nav-link active' : 'nav-link')}>
              <div className="flex-row"><Crosshair size={18} /> CONJUNCTIONS</div>
            </NavLink>
            <NavLink to="/analytics" className={({ isActive }) => (isActive ? 'nav-link active' : 'nav-link')}>
              <div className="flex-row"><BarChart2 size={18} /> ANALYTICS</div>
            </NavLink>
            <div style={{ flex: 1 }}></div>
            <NavLink to="/system" className={({ isActive }) => (isActive ? 'nav-link active' : 'nav-link')}>
              <div className="flex-row"><Activity size={18} /> SYSTEM STATUS</div>
            </NavLink>
            <NavLink to="/settings" className={({ isActive }) => (isActive ? 'nav-link active' : 'nav-link')}>
              <div className="flex-row"><Settings size={18} /> SETTINGS</div>
            </NavLink>
          </div>
        </nav>

        {/* Dynamic Content Area */}
        <main className="content-area">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
