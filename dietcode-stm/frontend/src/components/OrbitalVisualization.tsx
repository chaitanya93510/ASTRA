import { useRef, useMemo } from 'react';
import { Canvas, useFrame } from '@react-three/fiber';
import { OrbitControls, Line, Sphere } from '@react-three/drei';
import * as THREE from 'three';
import { useQuery } from '@tanstack/react-query';
import { fetchCatalogState, fetchAssessmentVisualization } from '../api/client';

// Earth radius in km for scale
const EARTH_RADIUS = 6371;
const SCALE = 1 / 1000; // 1 unit in 3D space = 1000 km

// Utility to convert SGP4 TEME [x,y,z] in km to Three.js [x,y,z] scaled
// SGP4 Z is North Pole. Three.js Y is UP.
const sgp4ToThree = (pos: number[]) => {
  if (!pos || pos.length < 3) return new THREE.Vector3(0,0,0);
  return new THREE.Vector3(pos[0] * SCALE, pos[2] * SCALE, -pos[1] * SCALE);
};

// Calculate approximate GMST (Greenwich Mean Sidereal Time) for a given date
// Returns radians to rotate the Earth around its polar axis
const getGMST = (date: Date) => {
  const jd = date.getTime() / 86400000.0 + 2440587.5;
  const d = jd - 2451545.0;
  let gmst = 18.697374558 + 24.06570982441908 * d;
  gmst = gmst % 24;
  return (gmst / 24) * 2 * Math.PI;
};

// Earth Component
const Earth = () => {
  const earthRef = useRef<THREE.Mesh>(null);
  const currentRotation = getGMST(new Date());

  // Subtle rotation for live feel (Earth rotates 360 deg / 24h = ~0.00007 rad/sec)
  useFrame(() => {
    if (earthRef.current) {
      earthRef.current.rotation.y += 0.00005;
    }
  });

  return (
    <group>
      <Sphere ref={earthRef} args={[EARTH_RADIUS * SCALE, 64, 64]} rotation={[0, currentRotation, 0]}>
        {/* Deep control-room style Earth */}
        <meshStandardMaterial color="#061224" roughness={0.7} metalness={0.1} />
      </Sphere>
      {/* Wireframe overlay for technical feel */}
      <Sphere args={[(EARTH_RADIUS + 10) * SCALE, 32, 32]} rotation={[0, currentRotation, 0]}>
        <meshBasicMaterial color="#1e3a5f" wireframe={true} transparent opacity={0.15} />
      </Sphere>
    </group>
  );
};

// Background Catalog Objects
const BackgroundObjects = () => {
  const { data: catalog } = useQuery({
    queryKey: ['catalog-state'],
    queryFn: fetchCatalogState,
    refetchInterval: 10000 // Refresh every 10s
  });

  const positions = useMemo(() => {
    if (!catalog) return new Float32Array(0);
    const arr = new Float32Array(catalog.length * 3);
    catalog.forEach((obj: any, i: number) => {
      const v = sgp4ToThree(obj.position);
      arr[i * 3] = v.x;
      arr[i * 3 + 1] = v.y;
      arr[i * 3 + 2] = v.z;
    });
    return arr;
  }, [catalog]);

  if (!catalog || catalog.length === 0) return null;

  return (
    <points>
      <bufferGeometry>
        <bufferAttribute attach="attributes-position" args={[positions, 3]} />
      </bufferGeometry>
      <pointsMaterial color="#64748b" size={0.08} sizeAttenuation={true} transparent opacity={0.6} />
    </points>
  );
};

// Conjunction Trajectories
const ConjunctionView = ({ assessmentId }: { assessmentId: string }) => {
  const { data: visData } = useQuery({
    queryKey: ['assessment-visualization', assessmentId],
    queryFn: () => fetchAssessmentVisualization(assessmentId),
    enabled: !!assessmentId,
    refetchInterval: false
  });

  if (!visData) return null;

  const pointsA = visData.primary_trajectory.map((s: any) => sgp4ToThree(s.position));
  const pointsB = visData.secondary_trajectory.map((s: any) => sgp4ToThree(s.position));
  
  // Find TCA (assuming middle of trajectory for simplicity, or just use the closest points)
  const tcaIndex = Math.floor(pointsA.length / 2);
  const tcaPosA = pointsA[tcaIndex] || new THREE.Vector3();
  const tcaPosB = pointsB[tcaIndex] || new THREE.Vector3();

  return (
    <group>
      {pointsA.length > 0 && (
        <Line points={pointsA} color="#3b82f6" lineWidth={2} dashed={false} />
      )}
      {pointsB.length > 0 && (
        <Line points={pointsB} color="#ef4444" lineWidth={2} dashed={false} />
      )}
      
      {/* Object A Marker */}
      {pointsA.length > 0 && (
        <mesh position={tcaPosA}>
          <sphereGeometry args={[0.15, 16, 16]} />
          <meshBasicMaterial color="#3b82f6" />
        </mesh>
      )}
      
      {/* Object B Marker */}
      {pointsB.length > 0 && (
        <mesh position={tcaPosB}>
          <sphereGeometry args={[0.15, 16, 16]} />
          <meshBasicMaterial color="#ef4444" />
        </mesh>
      )}

      {/* TCA Connecting Line */}
      {pointsA.length > 0 && pointsB.length > 0 && (
        <Line points={[tcaPosA, tcaPosB]} color="#f59e0b" lineWidth={1} dashed={true} dashSize={0.2} gapSize={0.1} />
      )}
    </group>
  );
};

interface OrbitalVisualizationProps {
  assessmentId?: string;
  conjunctionData?: any; // To pass TCA data for overlay
}

export default function OrbitalVisualization({ assessmentId, conjunctionData }: OrbitalVisualizationProps) {
  return (
    <div style={{ width: '100%', height: '100%', position: 'relative', backgroundColor: 'var(--bg-main)' }}>
      {/* 3D Canvas */}
      <Canvas camera={{ position: [15, 5, 15], fov: 45 }}>
        <ambientLight intensity={0.5} />
        <pointLight position={[100, 10, -50]} intensity={1.5} color="#ffffff" />
        <Earth />
        <BackgroundObjects />
        {assessmentId && <ConjunctionView assessmentId={assessmentId} />}
        <OrbitControls enablePan={true} enableZoom={true} enableRotate={true} />
      </Canvas>

      {/* Analytical Overlay */}
      {assessmentId && conjunctionData && (
        <div style={{
          position: 'absolute', 
          top: '1rem', 
          right: '1rem', 
          backgroundColor: 'rgba(13, 18, 24, 0.85)', 
          border: '1px solid var(--border-color)',
          padding: '1rem',
          borderRadius: '4px',
          fontFamily: 'var(--font-mono)',
          pointerEvents: 'none',
          backdropFilter: 'blur(4px)'
        }}>
          <div className="text-info font-bold text-xs mb-2 border-b border-gray-700 pb-1">ANALYTICAL OVERLAY</div>
          
          <div className="flex-col" style={{ gap: '0.5rem', fontSize: '0.75rem' }}>
            <div>
              <div className="text-secondary text-[0.6rem]">TCA (UTC)</div>
              <div className="text-primary">{conjunctionData.tca?.replace('T', ' ').substring(0, 19)}</div>
            </div>
            <div>
              <div className="text-secondary text-[0.6rem]">MISS DISTANCE</div>
              <div className="text-warning font-bold">{conjunctionData.miss_distance_km?.toFixed(2)} km</div>
            </div>
            <div>
              <div className="text-secondary text-[0.6rem]">REL VELOCITY</div>
              <div className="text-primary">{conjunctionData.relative_velocity_km_s?.toFixed(2)} km/s</div>
            </div>
            <div>
              <div className="text-secondary text-[0.6rem]">COORD FRAME</div>
              <div className="text-primary">TEME (ECI)</div>
            </div>
          </div>
        </div>
      )}

      {/* Legend */}
      <div style={{ position: 'absolute', bottom: '1rem', left: '1rem', pointerEvents: 'none' }}>
        <div className="flex-row text-xs font-mono text-secondary" style={{ gap: '1rem' }}>
          <div className="flex-row-small"><div style={{width: 8, height: 8, backgroundColor: '#64748b', borderRadius: '50%'}}></div> CATALOG</div>
          {assessmentId && (
            <>
              <div className="flex-row-small"><div style={{width: 8, height: 8, backgroundColor: '#3b82f6', borderRadius: '50%'}}></div> PRIMARY</div>
              <div className="flex-row-small"><div style={{width: 8, height: 8, backgroundColor: '#ef4444', borderRadius: '50%'}}></div> SECONDARY</div>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
