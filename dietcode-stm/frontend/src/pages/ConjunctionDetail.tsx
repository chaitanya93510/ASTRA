import { useParams, useNavigate } from 'react-router-dom';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { fetchAssessmentById, approveAssessmentManeuver, rejectAssessment } from '../api/client';
import { CheckCircle, XCircle, AlertTriangle, Cpu, Globe, ArrowLeft, BarChart2 } from 'lucide-react';
import { AreaChart, Area, XAxis, Tooltip, ResponsiveContainer } from 'recharts';
import OrbitalVisualization from '../components/OrbitalVisualization';

export default function ConjunctionDetail() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const queryClient = useQueryClient();

  const { data: assessment, isLoading, isError } = useQuery({
    queryKey: ['assessment', id],
    queryFn: () => fetchAssessmentById(id as string),
    enabled: !!id,
    refetchInterval: (data: any) => 
      data?.status === 'COMPLETED' || data?.status === 'APPROVED' || data?.status === 'REJECTED' || data?.status === 'FAILED' ? false : 2000
  });

  const approveMutation = useMutation({
    mutationFn: (maneuverId: string) => approveAssessmentManeuver(id as string, maneuverId),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['assessment', id] })
  });

  const rejectMutation = useMutation({
    mutationFn: () => rejectAssessment(id as string),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['assessment', id] })
  });

  if (isLoading) return <div className="p-4 font-mono text-secondary">LOADING ASSESSMENT TELEMETRY...</div>;
  if (isError || !assessment) return (
    <div className="flex-col w-full" style={{ height: '100%', alignItems: 'center', justifyContent: 'center', gap: '1rem', backgroundColor: 'var(--bg-main)' }}>
      <h2 className="text-danger text-xl font-bold">ASSESSMENT DATA UNAVAILABLE</h2>
      <button className="btn btn-primary mt-4" onClick={() => navigate('/')}><ArrowLeft size={14}/> RETURN TO OP CENTER</button>
    </div>
  );

  const cnj = assessment.conjunction;
  const risk = assessment.risk;
  const uncertainty = assessment.uncertainty;
  const maneuvers = assessment.maneuvers;
  const recommendation = assessment.recommendation;
  const operatorDecision = assessment.operator_decision;
  const reproducibility = assessment.reproducibility;

  // Fake chart data for the Monte Carlo distribution visualization
  const getDistributionData = () => {
    if (!uncertainty?.baseline) return [];
    const mean = uncertainty.baseline.mean_miss_distance_km;
    const std = uncertainty.baseline.standard_deviation_km || 1;
    let dist = [];
    for (let x = mean - 3*std; x <= mean + 3*std; x += std/2) {
      if (x < 0) continue;
      dist.push({
        distance: parseFloat(x.toFixed(2)),
        frequency: Math.exp(-Math.pow(x - mean, 2) / (2 * Math.pow(std, 2)))
      });
    }
    return dist;
  };

  return (
    <div className="control-room-grid">
      
      {/* LEFT OPERATIONS PANEL - PHYSICAL TRUTH */}
      <div className="panel-region region-left">
        <div className="panel" style={{ padding: '0.5rem 1rem' }}>
          <button className="btn" onClick={() => navigate('/')} style={{ background: 'transparent', border: 'none', padding: 0, color: 'var(--text-secondary)' }}>
            <ArrowLeft size={14}/> BACK
          </button>
        </div>

        <div className="panel text-center" style={{ borderBottom: assessment.status === 'FAILED' ? '2px solid var(--color-danger)' : '1px solid var(--border-color)' }}>
          <div className="data-label mb-2">ASSESSMENT ID</div>
          <div className="font-mono text-primary font-bold text-sm">{assessment.assessment_id}</div>
          
          <div className="mt-4 mb-2">
            <span className={`badge ${assessment.status === 'APPROVED' ? 'bg-safe' : assessment.status === 'REJECTED' ? 'badge-outline text-danger' : assessment.status === 'FAILED' ? 'bg-danger' : 'badge-outline text-warning'}`}>
              STATUS: {assessment.status.replace('_', ' ')}
            </span>
          </div>
          
          <div className="flex-row justify-between mt-4 font-mono font-bold">
            <span className="text-info">{assessment.primary_object?.object_id || 'UNK'}</span>
            <span className="text-secondary text-sm">vs</span>
            <span className="text-info">{assessment.secondary_object?.object_id || 'UNK'}</span>
          </div>
        </div>

        <div className="panel" style={{ flex: 1 }}>
          <div className="panel-header text-primary"><Globe size={14}/> PHYSICAL ANALYSIS (TRUTH)</div>
          {cnj ? (
            <div className="flex-col mt-4">
              <div className="data-group">
                <div className="data-label">TCA (UTC)</div>
                <div className="data-value">{cnj.tca.replace('T', ' ').substring(0, 19)}</div>
              </div>
              <div className="data-group">
                <div className="data-label">MISS DISTANCE</div>
                <div className="data-value large">{cnj.miss_distance_km.toFixed(2)} km</div>
              </div>
              <div className="data-group">
                <div className="data-label">REL VELOCITY</div>
                <div className="data-value">{cnj.relative_velocity_km_s.toFixed(2)} km/s</div>
              </div>
              <div className="text-secondary mt-4" style={{ fontSize: '0.65rem' }}>SRC: SGP4 PROPAGATION ENGINE</div>
            </div>
          ) : (
             <div className="text-secondary font-mono mt-4">AWAITING PHYSICS ENGINE...</div>
          )}
        </div>
      </div>

      {/* MAIN OPERATIONS AREA - VISUALIZATION & UNCERTAINTY */}
      <div className="panel-region region-main flex-col" style={{ padding: '0', display: 'grid', gridTemplateRows: '1fr 200px' }}>
        
        {/* 3D Conjunction Geometry */}
        <div style={{ position: 'relative', borderBottom: '1px solid var(--border-color)', backgroundColor: 'var(--bg-main)' }}>
          <div className="panel-header" style={{ position: 'absolute', top: '1rem', left: '1rem', zIndex: 10 }}>CONJUNCTION GEOMETRY</div>
          <OrbitalVisualization assessmentId={id} conjunctionData={cnj} />
        </div>

        {/* Monte Carlo Distribution */}
        <div style={{ padding: '1rem', backgroundColor: 'var(--bg-panel)' }}>
           <div className="panel-header"><BarChart2 size={14}/> MONTE CARLO DISTRIBUTION</div>
           {uncertainty ? (
             <div style={{ height: '140px', marginTop: '0.5rem' }}>
               <ResponsiveContainer width="100%" height="100%">
                 <AreaChart data={getDistributionData()} margin={{ top: 5, right: 10, left: -20, bottom: 0 }}>
                   <XAxis dataKey="distance" tick={{ fill: 'var(--text-secondary)', fontSize: 10, fontFamily: 'var(--font-mono)' }} />
                   <Tooltip contentStyle={{ backgroundColor: 'var(--bg-panel)', borderColor: 'var(--border-color)', color: 'white', fontSize: '12px' }} />
                   <Area type="monotone" dataKey="frequency" stroke="var(--color-info)" fill="var(--color-info)" fillOpacity={0.15} />
                 </AreaChart>
               </ResponsiveContainer>
             </div>
           ) : (
             <div className="text-secondary font-mono mt-4">AWAITING MONTE CARLO ENGINE...</div>
           )}
        </div>
      </div>

      {/* RIGHT ANALYSIS PANEL - ML & DECISION */}
      <div className="panel-region region-right">
        
        {/* ML Risk Assessment */}
        <div className="panel" style={{ borderTop: '2px solid var(--color-warning)' }}>
          <div className="panel-header text-warning"><Cpu size={14}/> MODEL ASSESSMENT</div>
          {risk ? (
            <div className="flex-col mt-2">
              <div className="flex-row justify-between">
                <span className="data-label">CLASSIFICATION</span>
                <span className={`data-value ${risk.risk_class === 'CRITICAL' ? 'text-danger' : 'text-warning'}`}>{risk.risk_class}</span>
              </div>
              <div className="flex-row justify-between mt-2">
                <span className="data-label">TENSORFLOW STATUS</span>
                <span className="text-safe font-mono font-bold text-sm">COMPLETE</span>
              </div>
              <div className="flex-row justify-between mt-2">
                <span className="data-label">PYTORCH KINEMATICS</span>
                <span className="text-safe font-mono font-bold text-sm">COMPLETE</span>
              </div>
              <div className="text-warning mt-4" style={{ fontSize: '0.65rem' }}>SUPPORT ONLY. NOT GROUND TRUTH.</div>
            </div>
          ) : (
            <div className="text-secondary font-mono mt-2">
              {assessment.status === 'FAILED' ? 'MODEL UNAVAILABLE' : 'INFERENCING...'}
            </div>
          )}
        </div>

        {/* DECISION SUPPORT */}
        {recommendation && (
          <div className="panel" style={{ flex: 1, borderColor: operatorDecision?.decision === 'APPROVED' ? 'var(--color-safe)' : operatorDecision?.decision === 'REJECTED' ? 'var(--color-danger)' : 'var(--color-info)' }}>
            <div className="panel-header text-info mb-4">OPERATOR DECISION</div>
            
            <div className="flex-col mb-4">
              <span className="data-label">SYS RECOMMENDATION</span>
              <span className="data-value large text-primary">{recommendation.maneuver.maneuver_id}</span>
              <span className="text-secondary text-sm mt-1">Expected safety +{recommendation.risk_reduction_proxy.toFixed(2)} km</span>
            </div>
            
            {!operatorDecision ? (
              <div className="flex-col" style={{ gap: '0.5rem', marginTop: 'auto' }}>
                <button className="btn btn-safe w-full py-2" onClick={() => approveMutation.mutate(recommendation.maneuver.maneuver_id)} disabled={approveMutation.isPending || rejectMutation.isPending}>
                  <CheckCircle size={14}/> {approveMutation.isPending ? 'TRANSMITTING...' : 'APPROVE'}
                </button>
                <button className="btn btn-danger w-full" onClick={() => rejectMutation.mutate()} disabled={rejectMutation.isPending || approveMutation.isPending}>
                  <XCircle size={14}/> {rejectMutation.isPending ? 'PROCESSING...' : 'REJECT'}
                </button>
              </div>
            ) : (
              <div className="mt-auto">
                 <div className="data-label mb-2">FINAL DECISION</div>
                 <div className={`badge w-full text-center py-2 ${operatorDecision.decision === 'APPROVED' ? 'bg-safe text-safe' : 'badge-outline text-danger'}`}>
                   {operatorDecision.decision}
                 </div>
              </div>
            )}
          </div>
        )}

        {/* COMMAND PACKAGE */}
        {operatorDecision?.decision === 'APPROVED' && operatorDecision.simulated_command_package && (
          <div className="panel" style={{ backgroundColor: '#000', border: '1px dashed var(--color-warning)' }}>
            <div className="text-warning font-bold flex-row-small mb-2 text-sm"><AlertTriangle size={14}/> SIMULATED COMMAND</div>
            <pre className="font-mono text-secondary" style={{ fontSize: '0.65rem', whiteSpace: 'pre-wrap' }}>
              STATUS:  <span className="text-safe">{operatorDecision.simulated_command_package.status}</span>{'\n'}
              EXEC:    {operatorDecision.simulated_command_package.execution_time}{'\n'}
              ΔV(m/s): {operatorDecision.simulated_command_package.delta_v_m_s.toFixed(2)}{'\n'}
              {'\n'}
              <span className="text-danger font-bold">{operatorDecision.simulated_command_package.warning}</span>
            </pre>
          </div>
        )}

        <div className="panel" style={{ borderBottom: 'none' }}>
           <div className="data-label">REPRODUCIBILITY</div>
           <div className="text-secondary font-mono" style={{ fontSize: '0.65rem' }}>
             DEMO ID: {reproducibility?.demo_run_id || 'N/A'}<br/>
             SEED: {reproducibility?.random_seed || 'N/A'}
           </div>
        </div>

      </div>

      {/* BOTTOM ANALYTICS STRIP */}
      <div className="panel-region region-bottom">
        
        {/* BASELINE UNCERTAINTY */}
        {uncertainty && (
          <div className="panel h-full" style={{ width: '240px', borderBottom: 'none', borderRight: '1px solid var(--border-color)' }}>
            <div className="panel-header">BASELINE UNCERTAINTY</div>
            <div className="flex-col mt-2">
              <div className="flex-row justify-between">
                <span className="data-label">MEAN</span>
                <span className="data-value">{uncertainty.baseline.mean_miss_distance_km.toFixed(2)} km</span>
              </div>
              <div className="flex-row justify-between mt-1">
                <span className="data-label">MEDIAN (P50)</span>
                <span className="data-value">{uncertainty.baseline.percentile_50_km.toFixed(2)} km</span>
              </div>
              <div className="flex-row justify-between mt-1">
                <span className="data-label">WORST (P01)</span>
                <span className="data-value text-danger">{uncertainty.baseline.percentile_1_km.toFixed(2)} km</span>
              </div>
              <div className="flex-row justify-between mt-1">
                <span className="data-label">STD DEV</span>
                <span className="data-value">{uncertainty.baseline.standard_deviation_km.toFixed(2)} km</span>
              </div>
            </div>
          </div>
        )}

        {/* MANEUVERS TABLE */}
        {maneuvers && (
          <div className="panel h-full" style={{ flex: 1, borderBottom: 'none', padding: 0 }}>
            <div className="panel-header" style={{ padding: '0.75rem 1rem 0 1rem' }}>SIMULATED MANEUVERS EVALUATION</div>
            <div style={{ overflowY: 'auto', height: 'calc(100% - 30px)' }}>
              <table className="data-table">
                <thead style={{ position: 'sticky', top: 0, backgroundColor: 'var(--bg-panel)' }}>
                  <tr>
                    <th>MANEUVER ID</th>
                    <th>ΔV (m/s)</th>
                    <th>DIRECTION</th>
                    <th>MEDIAN MISS</th>
                    <th>P05 (SAFETY)</th>
                    <th>EVAL STATUS</th>
                  </tr>
                </thead>
                <tbody>
                  {maneuvers.map((m: any) => {
                    const isRec = recommendation?.maneuver?.maneuver_id === m.maneuver.maneuver_id;
                    return (
                      <tr key={m.maneuver.maneuver_id} style={{ backgroundColor: isRec ? 'rgba(16, 185, 129, 0.1)' : 'transparent' }}>
                        <td className="font-bold text-primary">{m.maneuver.maneuver_id}</td>
                        <td>{(m.maneuver.delta_v_magnitude * 1000).toFixed(2)}</td>
                        <td>{m.maneuver.description}</td>
                        <td>{m.monte_carlo_stats.median_miss_distance_km.toFixed(2)} km</td>
                        <td>{m.monte_carlo_stats.percentile_5_km.toFixed(2)} km</td>
                        <td>
                          {isRec ? <span className="badge bg-safe" style={{border: 'none', color: 'var(--color-safe)'}}>RECOMMENDED</span> : m.rejected ? <span className="badge badge-outline text-danger">REJECTED</span> : <span className="badge badge-outline">EVALUATED</span>}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </div>

    </div>
  );
}
