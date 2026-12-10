import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { useNavigate } from 'react-router-dom';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from 'recharts';
import { fetchOverview, fetchDataSourceStatus, refreshDataSource, fetchAssessments, createAssessment, fetchSystemValidation, fetchSystemHealth, resetAssessments } from '../api/client';
import { RefreshCw, Database, Play, AlertOctagon, RotateCcw, Crosshair, Activity, Cpu } from 'lucide-react';
import OrbitalVisualization from '../components/OrbitalVisualization';

export default function Overview() {
  const navigate = useNavigate();
  const queryClient = useQueryClient();

  const { data: health, isError: isHealthError } = useQuery({
    queryKey: ['system-health'],
    queryFn: fetchSystemHealth,
    refetchInterval: 5000
  });

  const { data, isLoading, isError: isOverviewError } = useQuery({
    queryKey: ['dashboard-overview'],
    queryFn: fetchOverview,
    refetchInterval: 5000,
    enabled: !isHealthError
  });
  
  const { data: statusData } = useQuery({
    queryKey: ['data-source-status'],
    queryFn: fetchDataSourceStatus,
    refetchInterval: 10000,
    enabled: !isHealthError
  });

  const { data: assessments } = useQuery({
    queryKey: ['assessments-list'],
    queryFn: fetchAssessments,
    refetchInterval: 5000,
    enabled: !isHealthError
  });

  const { data: validationData } = useQuery({
    queryKey: ['system-validation'],
    queryFn: fetchSystemValidation,
    refetchInterval: 10000,
    enabled: !isHealthError
  });

  const refreshMutation = useMutation({
    mutationFn: refreshDataSource,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['data-source-status'] });
    }
  });

  const createAssessmentMutation = useMutation({
    mutationFn: createAssessment,
    onSuccess: (data) => {
      queryClient.invalidateQueries({ queryKey: ['assessments-list'] });
      queryClient.invalidateQueries({ queryKey: ['dashboard-overview'] });
      navigate(`/conjunctions/${data.assessment_id}`);
    }
  });

  const resetMutation = useMutation({
    mutationFn: resetAssessments,
    onSuccess: () => {
      queryClient.invalidateQueries();
    }
  });

  if (isHealthError || isOverviewError) {
    return (
      <div className="flex-col w-full" style={{ height: '100%', alignItems: 'center', justifyContent: 'center', gap: '1rem', backgroundColor: 'var(--bg-main)' }}>
        <AlertOctagon size={64} className="text-danger" />
        <h1 className="text-xl font-bold text-danger">SYSTEM OFFLINE</h1>
        <div className="text-secondary font-mono">NO CONNECTION TO BACKEND TELEMETRY</div>
      </div>
    );
  }

  if (health?.components?.orbital_data === 'UNAVAILABLE' || statusData?.status?.includes('ERROR')) {
    return (
      <div className="flex-col w-full" style={{ height: '100%', alignItems: 'center', justifyContent: 'center', gap: '1rem', backgroundColor: 'var(--bg-main)' }}>
        <AlertOctagon size={64} className="text-warning" />
        <h1 className="text-xl font-bold text-warning">DATA SOURCE UNAVAILABLE</h1>
        <div className="text-secondary font-mono">VERIFY CREDENTIALS OR SWITCH TO DEMO MODE</div>
      </div>
    );
  }

  if (isLoading) {
    return <div className="p-4 font-mono text-secondary">INITIALIZING SUBSYSTEMS...</div>;
  }

  // Format chart data
  const chartData = data?.risk_distribution ? Object.entries(data.risk_distribution).map(([key, val]) => ({
    name: key,
    count: val as number,
  })) : [];

  const COLORS = {
    'LOW': 'var(--color-safe)',
    'MEDIUM': 'var(--color-info)',
    'HIGH': 'var(--color-warning)',
    'CRITICAL': 'var(--color-danger)',
    'UNKNOWN': 'var(--text-secondary)'
  };

  const highRiskCount = assessments?.filter((a: any) => a.risk_class === 'CRITICAL' || a.risk_class === 'HIGH').length || 0;

  return (
    <div className="control-room-grid">
      {/* LEFT OPERATIONS PANEL */}
      <div className="panel-region region-left">
        <div className="panel">
          <div className="panel-header"><Activity size={14}/> SYSTEM METRICS</div>
          <div className="flex-col">
            <div className="flex-row justify-between">
              <span className="data-label">TRACKED OBJECTS</span>
              <span className="data-value">{data?.kpis.tracked_objects.toLocaleString()}</span>
            </div>
            <div className="flex-row justify-between mt-2">
              <span className="data-label">TOTAL ASSESSMENTS</span>
              <span className="data-value">{data?.system_metrics?.total_assessments || 0}</span>
            </div>
            <div className="flex-row justify-between mt-2">
              <span className="data-label">HIGH RISK EVENTS</span>
              <span className="data-value text-danger">{data?.kpis.high_risk_events}</span>
            </div>
            <div className="flex-row justify-between mt-2">
              <span className="data-label">AVG PROCESS TIME</span>
              <span className="data-value">{data?.kpis.data_processing_time_ms} ms</span>
            </div>
          </div>
        </div>

        <div className="panel" style={{ flex: 1, borderBottom: 'none' }}>
          <div className="panel-header"><Crosshair size={14}/> ACTIVE ASSESSMENTS</div>
          <table className="data-table">
            <thead>
              <tr>
                <th>ID</th>
                <th>RISK</th>
                <th>STATUS</th>
              </tr>
            </thead>
            <tbody>
              {assessments?.slice(0, 15).map((a: any) => (
                <tr key={a.assessment_id} className="clickable" onClick={() => navigate(`/conjunctions/${a.assessment_id}`)}>
                  <td className="font-mono">{a.assessment_id.substring(0, 5)}</td>
                  <td className={`font-mono ${a.risk_class === 'CRITICAL' || a.risk_class === 'HIGH' ? 'text-danger font-bold' : ''}`}>
                    {a.risk_class || 'UNK'}
                  </td>
                  <td>
                    <div className={`status-dot ${a.status === 'APPROVED' ? 'safe' : a.status === 'REJECTED' ? 'danger' : a.status === 'AWAITING_OPERATOR' ? 'warning' : 'info'}`} title={a.status}></div>
                  </td>
                </tr>
              ))}
              {!assessments?.length && (
                <tr><td colSpan={3} className="text-secondary text-center">NO DATA</td></tr>
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* MAIN OPERATIONS AREA - VISUALIZATION */}
      <div className="panel-region region-main flex-col" style={{ padding: 0 }}>
        <div className="panel-header" style={{ position: 'absolute', top: '1rem', left: '1rem', zIndex: 10 }}>ORBITAL ENVIRONMENT OVERVIEW</div>
        <OrbitalVisualization />
      </div>

      {/* RIGHT ANALYSIS PANEL */}
      <div className="panel-region region-right">
        <div className="panel" style={{ borderTop: statusData?.mode === 'LIVE' ? '2px solid var(--color-info)' : '2px solid var(--border-color)' }}>
          <div className="panel-header"><Database size={14}/> DATA SOURCE</div>
          {statusData ? (
            <div className="flex-col">
              <div className="flex-row justify-between">
                <span className="data-label">MODE</span>
                <span className={statusData.mode === 'LIVE' ? "text-safe font-bold font-mono" : "text-warning font-bold font-mono"}>
                  {statusData.mode}
                </span>
              </div>
              <div className="flex-row justify-between mt-2">
                <span className="data-label">PROVIDER</span>
                <span className="data-value text-sm">{statusData.provider}</span>
              </div>
              <div className="flex-row justify-between mt-2">
                <span className="data-label">UPDATED</span>
                <span className="data-value text-sm">{statusData.retrieved_at.substring(11, 19)}</span>
              </div>
              <div className="flex-row justify-between mt-2">
                <span className="data-label">OBJECTS</span>
                <span className="data-value">{statusData.object_count.toLocaleString()}</span>
              </div>
              
              <button 
                className="btn btn-primary mt-4 w-full" 
                onClick={() => refreshMutation.mutate()}
                disabled={refreshMutation.isPending || statusData.mode !== 'LIVE'}
              >
                <RefreshCw size={12} className={refreshMutation.isPending ? "spin" : ""} /> 
                {refreshMutation.isPending ? 'SYNCING...' : statusData.mode === 'LIVE' ? 'SYNC DATALINK' : 'SYNC (DISABLED)'}
              </button>
            </div>
          ) : (
            <div className="text-secondary">NO SIGNAL</div>
          )}
        </div>

        <div className="panel">
          <div className="panel-header"><Cpu size={14}/> SYSTEM VALIDATION</div>
          {validationData ? (
            <div className="flex-col">
              {Object.entries(validationData.modules).map(([mod, stat]) => (
                <div className="flex-row justify-between mt-1" key={mod}>
                  <span className="data-label">{mod.replace('_', ' ')}</span>
                  <span className={stat === 'READY' ? 'text-safe font-mono font-bold text-sm' : 'text-danger font-mono font-bold text-sm'}>{stat as string}</span>
                </div>
              ))}
              <div className="mt-4 mb-2 text-primary font-bold text-sm" style={{ borderBottom: '1px solid var(--border-color)', paddingBottom: '4px' }}>SCIENTIFIC CHECKS</div>
              {Object.entries(validationData.scientific_checks).map(([chk, stat]) => (
                <div className="flex-row justify-between mt-1" key={chk}>
                  <span className="data-label">{chk.replace('_', ' ')}</span>
                  <span className={stat === 'PASS' ? 'text-safe font-mono font-bold text-sm' : 'text-danger font-mono font-bold text-sm'}>{stat as string}</span>
                </div>
              ))}
            </div>
          ) : (
            <div className="text-secondary">RUNNING DIAGNOSTICS...</div>
          )}
        </div>

        <div className="panel" style={{ flex: 1, borderBottom: 'none' }}>
          <div className="panel-header">COMMAND</div>
          <button 
            className="btn btn-safe w-full mt-2" 
            style={{ height: '40px' }}
            onClick={() => createAssessmentMutation.mutate()}
            disabled={createAssessmentMutation.isPending}
          >
            <Play size={14} className={createAssessmentMutation.isPending ? "spin" : ""} /> 
            {createAssessmentMutation.isPending ? 'EXECUTING PIPELINE...' : 'INITIATE ASSESSMENT'}
          </button>
          
          <button 
            className="btn btn-danger w-full mt-2" 
            onClick={() => resetMutation.mutate()}
            disabled={resetMutation.isPending}
          >
            <RotateCcw size={14}/> 
            {resetMutation.isPending ? 'RESETTING...' : 'RESET SYSTEM STATE'}
          </button>
        </div>
      </div>

      {/* BOTTOM ANALYTICS STRIP */}
      <div className="panel-region region-bottom">
        <div className="flex-row w-full h-full">
          <div className="panel h-full" style={{ width: '30%', borderBottom: 'none', borderRight: '1px solid var(--border-color)' }}>
             <div className="panel-header">RISK DISTRIBUTION</div>
             <div style={{ height: '120px', width: '100%' }}>
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={chartData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                    <XAxis dataKey="name" tick={{ fill: 'var(--text-secondary)', fontSize: 10, fontFamily: 'var(--font-mono)' }} />
                    <YAxis tick={{ fill: 'var(--text-secondary)', fontSize: 10, fontFamily: 'var(--font-mono)' }} />
                    <Tooltip contentStyle={{ backgroundColor: 'var(--bg-panel)', borderColor: 'var(--border-color)', color: 'white', fontSize: '12px' }} cursor={{ fill: 'rgba(255,255,255,0.05)' }} />
                    <Bar dataKey="count" radius={[0, 0, 0, 0]}>
                      {chartData.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={COLORS[entry.name as keyof typeof COLORS] || COLORS['UNKNOWN']} />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
             </div>
          </div>
          
          <div className="panel h-full flex-col" style={{ width: '20%', borderBottom: 'none', borderRight: '1px solid var(--border-color)', justifyContent: 'center' }}>
            <div className="text-center text-secondary text-sm font-bold mb-2">CRITICAL EVENTS</div>
            <div className="text-center font-mono font-bold text-danger" style={{ fontSize: '3rem', lineHeight: '1' }}>{highRiskCount}</div>
            <div className="text-center text-secondary mt-2" style={{ fontSize: '0.65rem' }}>AWAITING OPERATOR ACTION</div>
          </div>

          <div className="panel h-full" style={{ flex: 1, borderBottom: 'none' }}>
             <div className="panel-header">SYSTEM EVENTS LOG</div>
             <div className="font-mono text-sm" style={{ overflowY: 'auto', maxHeight: '120px' }}>
               {assessments?.slice(0, 6).map((a: any, i: number) => (
                 <div key={i} className="flex-row-small justify-between mt-1" style={{ borderBottom: '1px solid rgba(255,255,255,0.05)', paddingBottom: '2px' }}>
                   <span className="text-secondary">{a.generated_at.substring(11, 19)}</span>
                   <span>Assessment <span className="text-primary">{a.assessment_id.substring(0,8)}</span> completed.</span>
                   <span className={a.risk_class === 'CRITICAL' ? 'text-danger' : 'text-secondary'}>[{a.risk_class}]</span>
                 </div>
               ))}
             </div>
          </div>
        </div>
      </div>

    </div>
  );
}
