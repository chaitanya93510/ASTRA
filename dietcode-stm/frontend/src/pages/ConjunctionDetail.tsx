import { useParams, useNavigate } from 'react-router-dom';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { fetchAssessmentById, approveAssessmentManeuver, rejectAssessment } from '../api/client';
import { CheckCircle, XCircle, AlertTriangle, Cpu, Globe } from 'lucide-react';
import { AreaChart, Area, XAxis, Tooltip, ResponsiveContainer } from 'recharts';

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

  if (isLoading) return <div className="panel"><h2 className="text-secondary">LOADING ASSESSMENT...</h2></div>;
  if (isError || !assessment) return <div className="panel"><h2 className="text-danger">ASSESSMENT NOT FOUND</h2><button className="btn btn-primary mt-4" onClick={() => navigate('/')}>RETURN</button></div>;

  const cnj = assessment.conjunction;
  const risk = assessment.risk;
  const uncertainty = assessment.uncertainty;
  const maneuvers = assessment.maneuvers;
  const recommendation = assessment.recommendation;
  const operatorDecision = assessment.operator_decision;
  const reproducibility = assessment.reproducibility;

  // Fake chart data for the Monte Carlo distribution visualization based on baseline stats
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
    <div className="flex-col" style={{ gap: '2rem' }}>
      
      {/* HEADER */}
      <div className="panel" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderColor: assessment.status === 'FAILED' ? 'var(--color-danger)' : 'var(--border-color)' }}>
        <div>
          <div className="text-secondary text-sm">ASSESSMENT ID: {assessment.assessment_id}</div>
          <h1 className="text-xl font-bold mt-2">STATUS: {assessment.status.replace('_', ' ')}</h1>
          <div className="flex-row mt-4">
            <span className="font-mono">{assessment.primary_object?.object_id || 'UNKNOWN'}</span>
            <span className="text-secondary">vs</span>
            <span className="font-mono">{assessment.secondary_object?.object_id || 'UNKNOWN'}</span>
          </div>
        </div>
        <div className="flex-col" style={{ alignItems: 'flex-end' }}>
          <div className="text-secondary text-sm">REPRODUCIBILITY</div>
          <div className="text-xs font-mono">DEMO ID: {reproducibility?.demo_run_id || 'N/A'}</div>
          <div className="text-xs font-mono">SEED: {reproducibility?.random_seed || 'N/A'}</div>
        </div>
      </div>

      {assessment.error_message && (
        <div className="panel" style={{ borderColor: 'var(--color-danger)' }}>
          <h2 className="text-danger">SYSTEM FAILURE</h2>
          <p className="font-mono mt-2">{assessment.error_message}</p>
        </div>
      )}

      {/* PHYSICS VS ML SECTION */}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '2rem' }}>
        {/* PHYSICAL METRICS */}
        <div className="panel" style={{ borderTop: '4px solid var(--color-primary)' }}>
          <div className="panel-header flex-row text-primary"><Globe size={18}/> PHYSICAL CONJUNCTION ANALYSIS</div>
          {cnj ? (
            <div className="flex-col mt-4" style={{ gap: '1rem' }}>
              <div>
                <div className="text-secondary text-sm">TIME OF CLOSEST APPROACH (TCA)</div>
                <div className="font-mono font-bold text-lg">{cnj.tca.replace('T', ' ').substring(0, 19)} UTC</div>
              </div>
              <div>
                <div className="text-secondary text-sm">MISS DISTANCE</div>
                <div className="font-mono font-bold text-lg">{cnj.miss_distance_km.toFixed(2)} km</div>
              </div>
              <div>
                <div className="text-secondary text-sm">RELATIVE VELOCITY</div>
                <div className="font-mono font-bold text-lg">{cnj.relative_velocity_km_s.toFixed(2)} km/s</div>
              </div>
              <div className="text-xs text-secondary mt-2">Source of Truth: SGP4 Propagation Engine</div>
            </div>
          ) : (
             <div className="text-secondary mt-4">Awaiting physics engine...</div>
          )}
        </div>

        {/* ML RISK ASSESSMENT */}
        <div className="panel" style={{ borderTop: '4px solid var(--color-warning)' }}>
          <div className="panel-header flex-row text-warning"><Cpu size={18}/> MODEL ASSESSMENT (DECISION SUPPORT)</div>
          {risk ? (
            <div className="flex-col mt-4" style={{ gap: '1rem' }}>
              <div>
                <div className="text-secondary text-sm">RISK CLASSIFICATION</div>
                <div className="font-mono font-bold text-danger text-lg">{risk.risk_class}</div>
              </div>
              <div>
                <div className="text-secondary text-sm">TENSORFLOW MODEL STATUS</div>
                <div className="font-mono font-bold text-safe">INFERENCE COMPLETE</div>
              </div>
              <div>
                <div className="text-secondary text-sm">PYTORCH PHYSICS-INFORMED TRAJECTORY</div>
                <div className="font-mono font-bold text-safe">INFERENCE COMPLETE</div>
              </div>
              <div className="text-xs text-warning mt-2">Note: ML output is for decision support only. Not physical ground truth.</div>
            </div>
          ) : (
            <div className="text-secondary mt-4">
              {assessment.status === 'FAILED' ? 'RISK MODEL UNAVAILABLE' : 'Awaiting model inference...'}
            </div>
          )}
        </div>
      </div>

      {/* MONTE CARLO UNCERTAINTY */}
      {uncertainty && (
        <div className="panel">
          <div className="panel-header">MONTE CARLO UNCERTAINTY ESTIMATE</div>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '2rem', marginTop: '1rem' }}>
            <div>
              <div className="text-secondary text-sm mb-4">BASELINE UNCERTAINTY ({uncertainty.baseline.sample_count} SAMPLES)</div>
              <table className="data-table">
                <tbody>
                  <tr><td>MEAN MISS DISTANCE</td><td className="font-mono font-bold">{uncertainty.baseline.mean_miss_distance_km.toFixed(2)} km</td></tr>
                  <tr><td>MEDIAN (P50)</td><td className="font-mono font-bold">{uncertainty.baseline.percentile_50_km.toFixed(2)} km</td></tr>
                  <tr><td>WORST CASE (P01)</td><td className="font-mono font-bold text-danger">{uncertainty.baseline.percentile_1_km.toFixed(2)} km</td></tr>
                  <tr><td>STANDARD DEVIATION</td><td className="font-mono font-bold">{uncertainty.baseline.standard_deviation_km.toFixed(2)} km</td></tr>
                </tbody>
              </table>
              <div className="text-xs text-secondary mt-2">Requires prototype safety boundary verification.</div>
            </div>
            <div>
               <div className="text-secondary text-sm mb-4">MISS DISTANCE DISTRIBUTION</div>
               <div style={{ height: '150px' }}>
                 <ResponsiveContainer width="100%" height="100%">
                   <AreaChart data={getDistributionData()} margin={{ top: 5, right: 0, left: -20, bottom: 5 }}>
                     <XAxis dataKey="distance" tick={{ fill: 'var(--text-secondary)', fontSize: 12 }} />
                     <Tooltip contentStyle={{ backgroundColor: 'var(--bg-panel)', borderColor: 'var(--border-color)', color: 'white' }} />
                     <Area type="monotone" dataKey="frequency" stroke="var(--color-info)" fill="var(--color-info)" fillOpacity={0.3} />
                   </AreaChart>
                 </ResponsiveContainer>
               </div>
            </div>
          </div>
        </div>
      )}

      {/* MANEUVERS */}
      {maneuvers && (
        <div className="panel">
          <div className="panel-header mb-4">SIMULATED MANEUVERS</div>
          <table className="data-table">
            <thead>
              <tr>
                <th>MANEUVER</th>
                <th>ΔV (m/s)</th>
                <th>DIRECTION</th>
                <th>MEDIAN MISS</th>
                <th>P05 (SAFETY)</th>
                <th>STATUS</th>
              </tr>
            </thead>
            <tbody>
              {maneuvers.map((m: any) => {
                const isRec = recommendation?.maneuver?.maneuver_id === m.maneuver.maneuver_id;
                return (
                  <tr key={m.maneuver.maneuver_id} style={{ backgroundColor: isRec ? 'rgba(16, 185, 129, 0.1)' : 'transparent' }}>
                    <td className="font-mono font-bold">{m.maneuver.maneuver_id}</td>
                    <td className="font-mono">{(m.maneuver.delta_v_magnitude * 1000).toFixed(2)}</td>
                    <td className="font-mono">{m.maneuver.description}</td>
                    <td className="font-mono">{m.monte_carlo_stats.median_miss_distance_km.toFixed(2)} km</td>
                    <td className="font-mono">{m.monte_carlo_stats.percentile_5_km.toFixed(2)} km</td>
                    <td>
                      {isRec ? <span className="badge bg-safe">RECOMMENDED</span> : m.rejected ? <span className="badge badge-outline text-danger">REJECTED</span> : <span className="badge badge-outline">EVALUATED</span>}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}

      {/* RECOMMENDATION & OPERATOR DECISION */}
      {recommendation && (
        <div className="panel" style={{ borderColor: operatorDecision?.decision === 'APPROVED' ? 'var(--color-safe)' : operatorDecision?.decision === 'REJECTED' ? 'var(--color-danger)' : 'var(--color-info)' }}>
          <div className="panel-header text-info mb-4">SYSTEM RECOMMENDATION vs OPERATOR DECISION</div>
          
          <div className="flex-row justify-between">
            <div className="flex-col" style={{ gap: '0.5rem' }}>
              <div className="text-sm text-secondary">SYSTEM RECOMMENDATION:</div>
              <div className="text-xl font-bold font-mono">{recommendation.maneuver.maneuver_id}</div>
              <div className="text-secondary">Expected Safety Improvement: <span className="font-mono text-primary">+{recommendation.risk_reduction_proxy.toFixed(2)} km</span></div>
              <div className="text-secondary text-sm">Reason: Deterministic optimizer selected based on configured safety threshold and ΔV cost.</div>
            </div>
            
            <div className="flex-col" style={{ alignItems: 'flex-end', gap: '1rem' }}>
              <div className="text-sm text-secondary">OPERATOR DECISION:</div>
              {!operatorDecision ? (
                <div className="flex-row">
                  <button className="btn btn-danger" onClick={() => rejectMutation.mutate()} disabled={rejectMutation.isPending || approveMutation.isPending}>
                    <XCircle size={16}/> {rejectMutation.isPending ? 'REJECTING...' : 'REJECT'}
                  </button>
                  <button className="btn btn-primary" onClick={() => approveMutation.mutate(recommendation.maneuver.maneuver_id)} disabled={approveMutation.isPending || rejectMutation.isPending}>
                    <CheckCircle size={16}/> {approveMutation.isPending ? 'APPROVING...' : 'APPROVE'}
                  </button>
                </div>
              ) : (
                <div className={`badge text-lg p-4 ${operatorDecision.decision === 'APPROVED' ? 'bg-safe' : 'badge-outline text-danger'}`}>
                  {operatorDecision.decision}
                </div>
              )}
            </div>
          </div>
        </div>
      )}

      {/* COMMAND PACKAGE */}
      {operatorDecision?.decision === 'APPROVED' && operatorDecision.simulated_command_package && (
        <div className="panel" style={{ backgroundColor: '#111827', border: '1px dashed var(--color-warning)' }}>
          <div className="text-warning font-bold flex-row mb-4"><AlertTriangle size={18}/> SIMULATED COMMAND PACKAGE (NO FLIGHT UPLINK)</div>
          <pre className="font-mono text-sm text-secondary">
            STATUS:           <span className="text-safe">{operatorDecision.simulated_command_package.status}</span>{'\n'}
            ASSESSMENT ID:    {operatorDecision.simulated_command_package.assessment_id}{'\n'}
            EXECUTION TIME:   {operatorDecision.simulated_command_package.execution_time}{'\n'}
            ΔV (m/s):         {operatorDecision.simulated_command_package.delta_v_m_s.toFixed(2)}{'\n'}
            SOURCE:           {operatorDecision.simulated_command_package.source}{'\n'}
            {'\n'}
            <span className="text-danger font-bold">WARNING:          {operatorDecision.simulated_command_package.warning}</span>
          </pre>
        </div>
      )}

    </div>
  );
}
