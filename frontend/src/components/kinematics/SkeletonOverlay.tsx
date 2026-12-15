import React from 'react';
import { type Landmark } from '../../mock/poseLandmarks';
import { AngleArc } from './AngleArc';

// Clinical anatomical skeleton connections (matches backend/mmx_kinematics/visualization.py)
// Omits unstable face and finger micro-meshes to guarantee a rock-solid, jitter-free skeleton
export const CLINICAL_CONNECTIONS: [number, number][] = [
  // Shoulders & Torso
  [11, 12],
  [11, 23],
  [12, 24],
  [23, 24],
  // Left arm
  [11, 13],
  [13, 15],
  // Right arm
  [12, 14],
  [14, 16],
  // Left leg
  [23, 25],
  [25, 27],
  // Right leg
  [24, 26],
  [26, 28],
  // Feet
  [27, 31],
  [28, 32],
  // Head / Neck anchor
  [0, 11],
  [0, 12],
];

// Core clinical landmark joints (no face fluttering, no finger fluttering)
const CLINICAL_LANDMARKS = new Set([0, 11, 12, 13, 14, 15, 16, 23, 24, 25, 26, 27, 28, 31, 32]);

interface SkeletonOverlayProps {
  landmarks: Landmark[];
  width: number;
  height: number;
  activeJointId: number;
  proximalId: number;
  distalId: number;
  currentAngle: number;
  targetAngle: number;
  tolerance: number;
  direction?: 'increasing' | 'decreasing';
  isTargetReached: boolean;
  deviationDetected?: boolean;
  showPlumbLine?: boolean;
  isMirrored?: boolean;
}

export const SkeletonOverlay: React.FC<SkeletonOverlayProps> = ({
  landmarks,
  width,
  height,
  activeJointId,
  proximalId,
  distalId,
  currentAngle,
  targetAngle,
  tolerance,
  direction = 'increasing',
  isTargetReached,
  deviationDetected = false,
  showPlumbLine = true,
  isMirrored = false,
}) => {
  if (!landmarks || landmarks.length < 33) {
    return (
      <div className="absolute inset-0 flex items-center justify-center pointer-events-none select-none z-10">
        <div className="px-3 py-1.5 rounded-[3px] bg-black/60 border border-white/10 text-[#7E858B] font-mono text-xs uppercase tracking-wider flex items-center gap-2">
          <span className="w-2 h-2 rounded-full bg-[#C6F432] animate-ping" />
          <span>POSITION FULL BODY IN FRAME</span>
        </div>
      </div>
    );
  }

  // Convert normalized landmark (0..1) to pixel space with camera mirroring and viewport boundary clamping
  const toPx = (lm?: Landmark) => ({
    x: lm ? Math.max(0, Math.min(width, (isMirrored ? (1 - lm.x) : lm.x) * width)) : 0,
    y: lm ? Math.max(0, Math.min(height, lm.y * height)) : 0,
  });

  const activeJoint = toPx(landmarks[activeJointId]);
  const proximal = toPx(landmarks[proximalId]);
  const distal = toPx(landmarks[distalId]);
  const activeConfidence = landmarks[activeJointId]?.visibility ?? 1.0;

  return (
    <svg
      width={width}
      height={height}
      viewBox={`0 0 ${width} ${height}`}
      className="absolute inset-0 w-full h-full pointer-events-none select-none z-10"
    >
      {/* Precision calibration grid & plumb line */}
      {showPlumbLine && (
        <g opacity="0.3">
          {/* Vertical gravity center axis */}
          <line
            x1={width / 2}
            y1={0}
            x2={width / 2}
            y2={height}
            stroke="#7E858B"
            strokeWidth="1"
            strokeDasharray="4 4"
          />
          {/* Horizontal pelvic level guide */}
          {landmarks[23] && landmarks[24] && (
            <line
              x1={0}
              y1={((landmarks[23].y + landmarks[24].y) / 2) * height}
              x2={width}
              y2={((landmarks[23].y + landmarks[24].y) / 2) * height}
              stroke="#7E858B"
              strokeWidth="1"
              strokeDasharray="4 4"
              opacity="0.5"
            />
          )}
        </g>
      )}

      {/* Clinical Anatomical Bone Lines (Matching backend visualization, no face/finger flutter) */}
      <g>
        {CLINICAL_CONNECTIONS.map(([i1, i2], idx) => {
          const lm1 = landmarks[i1];
          const lm2 = landmarks[i2];
          if (!lm1 || !lm2) return null;

          // Gate visibility: completely eliminate phantom dancing limbs when seated or occluded
          if (lm1.visibility < 0.45 || lm2.visibility < 0.45) return null;

          const p1 = toPx(lm1);
          const p2 = toPx(lm2);
          const isLowVis = lm1.visibility < 0.60 || lm2.visibility < 0.60;

          // Check if this connection is part of the active kinematic chain
          const isActiveChain =
            (i1 === proximalId && i2 === activeJointId) ||
            (i1 === activeJointId && i2 === proximalId) ||
            (i1 === activeJointId && i2 === distalId) ||
            (i1 === distalId && i2 === activeJointId);

          if (isActiveChain) {
            return (
              <line
                key={`conn-${idx}`}
                x1={p1.x}
                y1={p1.y}
                x2={p2.x}
                y2={p2.y}
                stroke={deviationDetected ? '#FF6B5B' : isTargetReached ? '#C6F432' : '#C6F432'}
                strokeWidth="3.5"
                strokeLinecap="round"
                opacity={isLowVis ? 0.70 : 0.95}
              />
            );
          }

          return (
            <line
              key={`conn-${idx}`}
              x1={p1.x}
              y1={p1.y}
              x2={p2.x}
              y2={p2.y}
              stroke={isLowVis ? 'rgba(160, 174, 192, 0.45)' : 'rgba(255, 255, 255, 0.85)'}
              strokeWidth="2"
              strokeLinecap="round"
            />
          );
        })}
      </g>

      {/* Clinical Anatomical Joints (Only stable clinical points, no facial jitter) */}
      <g>
        {landmarks.map((lm) => {
          // Only render primary clinical landmarks, discard face & finger noise
          if (!CLINICAL_LANDMARKS.has(lm.id)) return null;

          // Hide occluded joints to prevent jumping phantom keypoints
          if (lm.visibility < 0.45) return null;

          const pt = toPx(lm);
          const isActive = lm.id === activeJointId;
          const isChain = lm.id === proximalId || lm.id === distalId;
          const isLowVis = lm.visibility < 0.60;

          if (isActive) {
            // Active joint is rendered by AngleArc with precision reticle
            return null;
          }

          if (isChain) {
            return (
              <g key={`lm-${lm.id}`}>
                <circle
                  cx={pt.x}
                  cy={pt.y}
                  r="6"
                  fill="#0E1113"
                  stroke={deviationDetected ? '#FF6B5B' : '#C6F432'}
                  strokeWidth="2.5"
                />
                <circle cx={pt.x} cy={pt.y} r="3" fill={deviationDetected ? '#FF6B5B' : '#C6F432'} />
              </g>
            );
          }

          return (
            <g key={`lm-${lm.id}`}>
              <circle
                cx={pt.x}
                cy={pt.y}
                r={lm.id === 0 ? '4' : '3.5'}
                fill={isLowVis ? '#718096' : '#FFFFFF'}
                stroke="#0E1113"
                strokeWidth="1.2"
                opacity={isLowVis ? 0.6 : 0.95}
              />
            </g>
          );
        })}
      </g>

      {/* Dynamic Angle Arc and Shaded Wedge Overlay on the Active Joint */}
      <AngleArc
        center={activeJoint}
        proximal={proximal}
        distal={distal}
        angle={currentAngle}
        targetAngle={targetAngle}
        tolerance={tolerance}
        direction={direction}
        isTargetReached={isTargetReached}
        isDeviation={deviationDetected}
      />

      {/* Real-time Tracking Confidence Warning Indicator */}
      {activeConfidence < 0.60 && (
        <g opacity="0.95">
          <rect
            x={width / 2 - 140}
            y={20}
            width="280"
            height="26"
            rx="3"
            fill="#0E1113"
            stroke="#FF6B5B"
            strokeWidth="1"
          />
          <circle cx={width / 2 - 124} cy={33} r="3" fill="#FF6B5B" />
          <text
            x={width / 2 + 5}
            y={37}
            textAnchor="middle"
            fill="#FF6B5B"
            fontFamily="monospace"
            fontSize="10"
            fontWeight="bold"
            letterSpacing="0.05em"
          >
            LOW JOINT VISIBILITY ({(activeConfidence * 100).toFixed(0)}%) · ADJUST POSITION
          </text>
        </g>
      )}
    </svg>
  );
};
