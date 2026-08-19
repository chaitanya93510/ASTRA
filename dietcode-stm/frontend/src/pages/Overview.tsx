import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { useNavigate } from 'react-router-dom';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from 'recharts';
import { fetchOverview, fetchDataSourceStatus, refreshDataSource, fetchAssessments, createAssessment, fetchSystemValidation, fetchSystemHealth, resetAssessments } from '../api/client';
import { RefreshCw, Database, Play, AlertOctagon, RotateCcw } from 'lucide-react';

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
      <div className="flex-col" style={{ alignItems: 'center', justifyContent: 'center', minHeight: '60vh', gap: '1rem' }}>
        <AlertOctagon size={64} className="text-danger" />
        <h1 className="text-xl font-bold text-danger">BACKEND UNAVAILABLE</h1>
        <div className="text-secondary">Cannot connect to DietCode STM Backend API. Is it running?</div>
      </div>
    );
  }

  if (health?.components?.orbital_data === 'UNAVAILABLE' || statusData?.status?.includes('ERROR')) {
    return (
      <div className="flex-col" style={{ alignItems: 'center', justifyContent: 'center', minHeight: '60vh', gap: '1rem' }}>
        <AlertOctagon size={64} className="text-warning" />
        <h1 className="text-xl font-bold text-warning">DATA SOURCE UNAVAILABLE</h1>
        <div className="text-secondary text-center" style={{ maxWidth: '400px' }}>
          API is reachable, but the configured orbital data source is unavailable. 
          If in LIVE mode, verify Space-Track credentials in .env. 
          Otherwise switch to DEMO mode.
        </div>
      </div>
    );
  }

  if (isLoading) {
    return <div className="text-secondary">LOADING DASHBOARD METRICS...</div>;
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

  return (
    <div className="flex-col" style={{ gap: '2rem' }}>
      
      {/* KPIs */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '1rem' }}>
        <div className="kpi-card">
          <div className="kpi-value">{data?.kpis.tracked_objects.toLocaleString()}</div>
          <div className="kpi-label">TRACKED OBJECTS</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-value">{data?.system_metrics?.total_assessments || 0}</div>
          <div className="kpi-label">TOTAL ASSESSMENTS</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-value text-danger">{data?.kpis.high_risk_events}</div>
          <div className="kpi-label">HIGH RISK EVENTS</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-value">{data?.kpis.data_processing_time_ms} ms</div>
          <div className="kpi-label">AVG PROCESSING TIME</div>
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: '2rem' }}>
        {/* DATA SOURCE CONTROL */}
        <div className="panel" style={{ borderColor: statusData?.mode === 'LIVE' ? 'var(--color-info)' : 'var(--border-color)' }}>
          <div className="panel-header flex-row"><Database size={16}/> DATA SOURCE</div>
          {statusData ? (
            <div className="flex-col" style={{ gap: '1rem', marginTop: '1rem' }}>
              <div className="flex-row justify-between">
                <span className="text-secondary">MODE</span>
                <span className={statusData.mode === 'LIVE' ? "text-safe font-bold" : "text-warning font-bold"}>
                  ● {statusData.mode}
                </span>
              </div>
              <div className="flex-row justify-between">
                <span className="text-secondary">PROVIDER</span>
                <span className="font-mono">{statusData.provider}</span>
              </div>
              <div className="flex-row justify-between">
                <span className="text-secondary">UPDATED (UTC)</span>
                <span className="font-mono">{statusData.retrieved_at.replace('T', ' ').replace('Z', '')}</span>
              </div>
              <div className="flex-row justify-between">
                <span className="text-secondary">OBJECTS CACHED</span>
                <span className="font-mono font-bold">{statusData.object_count.toLocaleString()}</span>
              </div>
              <div className="flex-row justify-between">
                <span className="text-secondary">STATUS</span>
                <span className={statusData.status.includes('ERROR') ? 'text-danger font-bold' : 'text-safe font-bold'}>{statusData.status}</span>
              </div>
              <button 
                className="btn btn-primary mt-4" 
                onClick={() => refreshMutation.mutate()}
                disabled={refreshMutation.isPending || statusData.mode !== 'LIVE'}
              >
                <RefreshCw size={16} className={refreshMutation.isPending ? "spin" : ""} /> 
                {refreshMutation.isPending ? 'REFRESHING...' : statusData.mode === 'LIVE' ? 'REFRESH DATA' : 'LIVE REFRESH DISABLED IN DEMO'}
              </button>
            </div>
          ) : (
            <div className="text-secondary mt-4">Loading status...</div>
          )}
        </div>

        {/* RISK DISTRIBUTION */}
        <div className="panel">
          <div className="panel-header">RISK DISTRIBUTION</div>
          <div style={{ height: '200px', marginTop: '1rem' }}>
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData} margin={{ top: 0, right: 0, left: -25, bottom: 0 }}>
                <XAxis dataKey="name" tick={{ fill: 'var(--text-secondary)', fontSize: 12 }} />
                <YAxis tick={{ fill: 'var(--text-secondary)', fontSize: 12 }} />
                <Tooltip contentStyle={{ backgroundColor: 'var(--bg-panel)', borderColor: 'var(--border-color)', color: 'white' }} cursor={{ fill: 'rgba(255,255,255,0.05)' }} />
                <Bar dataKey="count" radius={[2, 2, 0, 0]}>
                  {chartData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[entry.name as keyof typeof COLORS] || COLORS['UNKNOWN']} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
        
        {/* SYSTEM VALIDATION / ACTION */}
        <div className="panel flex-col" style={{ gap: '1rem' }}>
          <div className="panel-header">SYSTEM VALIDATION</div>
          {validationData ? (
            <div className="flex-col" style={{ gap: '0.25rem', fontSize: '0.85rem' }}>
              <div className="flex-row justify-between">
                <span className="text-secondary">Data Source</span>
                <span className="font-mono text-info">{validationData.data_source}</span>
              </div>
              {Object.entries(validationData.modules).map(([mod, stat]) => (
                <div className="flex-row justify-between" key={mod}>
                  <span className="text-secondary">{mod.replace('_', ' ').toUpperCase()}</span>
                  <span className={stat === 'READY' ? 'text-safe font-mono font-bold' : 'text-danger font-mono font-bold'}>{stat as string}</span>
                </div>
              ))}
              <div className="mt-2 text-secondary font-bold">SCIENTIFIC CHECKS</div>
              {Object.entries(validationData.scientific_checks).map(([chk, stat]) => (
                <div className="flex-row justify-between" key={chk}>
                  <span className="text-secondary">{chk.replace('_', ' ').toUpperCase()}</span>
                  <span className={stat === 'PASS' ? 'text-safe font-mono font-bold' : 'text-danger font-mono font-bold'}>{stat as string}</span>
                </div>
              ))}
            </div>
          ) : (
            <div className="text-secondary">Loading validation status...</div>
          )}

          <div className="panel-header mt-4">OPERATIONAL ACTIONS</div>
          <button 
            className="btn btn-primary mt-2 py-3 text-sm" 
            onClick={() => createAssessmentMutation.mutate()}
            disabled={createAssessmentMutation.isPending}
          >
            <Play size={16} className={createAssessmentMutation.isPending ? "spin" : ""} /> 
            {createAssessmentMutation.isPending ? 'RUNNING PIPELINE...' : 'START NEW ASSESSMENT'}
          </button>
          
          <button 
            className="btn btn-danger mt-2 py-2 text-sm badge-outline" 
            onClick={() => resetMutation.mutate()}
            disabled={resetMutation.isPending}
            style={{ width: '100%', display: 'flex', justifyContent: 'center' }}
          >
            <RotateCcw size={16}/> 
            {resetMutation.isPending ? 'RESETTING...' : 'RESET DEMO STATE'}
          </button>
        </div>
      </div>

      {/* ASSESSMENT HISTORY LIST */}
      <div className="panel">
        <div className="panel-header mb-4">ASSESSMENT HISTORY</div>
        <table className="data-table">
          <thead>
            <tr>
              <th>ID</th>
              <th>TIME (UTC)</th>
              <th>SOURCE</th>
              <th>PRIMARY</th>
              <th>SECONDARY</th>
              <th>RISK</th>
              <th>STATUS</th>
              <th>ACTION</th>
            </tr>
          </thead>
          <tbody>
            {assessments?.map((a: any) => (
              <tr key={a.assessment_id}>
                <td className="font-mono">{a.assessment_id.substring(0, 8)}</td>
                <td className="font-mono">{a.generated_at.replace('T', ' ').substring(0, 19)}</td>
                <td className="font-mono">{a.data_source}</td>
                <td className="font-mono">{a.primary_object || '-'}</td>
                <td className="font-mono">{a.secondary_object || '-'}</td>
                <td className={`font-mono ${a.risk_class === 'CRITICAL' || a.risk_class === 'HIGH' ? 'text-danger font-bold' : ''}`}>
                  {a.risk_class || '-'}
                </td>
                <td className="font-mono">
                  <span className={`badge ${a.status === 'APPROVED' ? 'bg-safe' : a.status === 'REJECTED' ? 'text-danger badge-outline' : a.status === 'AWAITING_OPERATOR' ? 'text-warning badge-outline' : ''}`}>
                    {a.status}
                  </span>
                </td>
                <td>
                  <button className="btn btn-primary" style={{ padding: '0.25rem 0.5rem', fontSize: '0.75rem' }} onClick={() => navigate(`/conjunctions/${a.assessment_id}`)}>
                    VIEW
                  </button>
                </td>
              </tr>
            ))}
            {!assessments?.length && (
              <tr><td colSpan={8} className="text-center text-secondary py-4">No assessments found. Start a new assessment.</td></tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
