import React from 'react';

interface AngleArcProps {
  center: { x: number; y: number };
  proximal: { x: number; y: number };
  distal: { x: number; y: number };
  angle: number;
  targetAngle: number;
  tolerance?: number;
  direction?: 'increasing' | 'decreasing';
  isTargetReached: boolean;
  isDeviation?: boolean;
  radius?: number;
}

export const AngleArc: React.FC<AngleArcProps> = ({
  center,
  proximal,
  distal,
  angle,
  targetAngle,
  tolerance = 5.0,
  direction = 'increasing',
  isTargetReached,
  isDeviation = false,
  radius = 42,
}) => {
  // Vector angles relative to positive x-axis
  const angleProximal = Math.atan2(proximal.y - center.y, proximal.x - center.x);
  const angleDistal = Math.atan2(distal.y - center.y, distal.x - center.x);

  // Normalize angular difference between limbs to (-PI, PI] to strictly draw interior acute angle
  let delta = angleDistal - angleProximal;
  while (delta > Math.PI) delta -= 2 * Math.PI;
  while (delta <= -Math.PI) delta += 2 * Math.PI;

  const sweepFlag = delta > 0 ? 1 : 0;

  // Arc path generator: strictly spans between proximal and distal limb vectors
  const startX = center.x + radius * Math.cos(angleProximal);
  const startY = center.y + radius * Math.sin(angleProximal);
  const endX = center.x + radius * Math.cos(angleDistal);
  const endY = center.y + radius * Math.sin(angleDistal);

  // Signal color selection
  const strokeColor = isDeviation
    ? '#FF6B5B' // Soft Coral (warning)
    : isTargetReached
    ? '#C6F432' // Electric Lime (success)
    : '#A0A7AE'; // Neutral slate line

  const targetWedgeColor = isTargetReached ? 'rgba(198, 244, 50, 0.22)' : 'rgba(255, 255, 255, 0.08)';

  return (
    <g className="select-none pointer-events-none">
      {/* Target zone shaded wedge indicator */}
      <circle
        cx={center.x}
        cy={center.y}
        r={radius + 6}
        fill="none"
        stroke={targetWedgeColor}
        strokeWidth="10"
        strokeDasharray="4 3"
        opacity="0.8"
      />

      {/* Sweeping dynamic measured arc strictly between limb vectors */}
      <path
        d={`M ${startX} ${startY} A ${radius} ${radius} 0 0 ${sweepFlag} ${endX} ${endY}`}
        fill="none"
        stroke={strokeColor}
        strokeWidth="2.5"
        strokeLinecap="round"
      />

      {/* Vector Ray Line to Proximal */}
      <line
        x1={center.x}
        y1={center.y}
        x2={center.x + (radius + 12) * Math.cos(angleProximal)}
        y2={center.y + (radius + 12) * Math.sin(angleProximal)}
        stroke={strokeColor}
        strokeWidth="1"
        strokeDasharray="2 2"
        opacity="0.6"
      />

      {/* Vector Ray Line to Distal */}
      <line
        x1={center.x}
        y1={center.y}
        x2={center.x + (radius + 12) * Math.cos(angleDistal)}
        y2={center.y + (radius + 12) * Math.sin(angleDistal)}
        stroke={strokeColor}
        strokeWidth="1"
        strokeDasharray="2 2"
        opacity="0.6"
      />

      {/* Center Joint Landmark Reticle */}
      <circle
        cx={center.x}
        cy={center.y}
        r="6"
        fill={isDeviation ? '#FF6B5B' : '#C6F432'}
        stroke="#0E1113"
        strokeWidth="2"
      />

      {/* Concentric precision ring on active joint */}
      <circle
        cx={center.x}
        cy={center.y}
        r="14"
        fill="none"
        stroke={isDeviation ? '#FF6B5B' : '#C6F432'}
        strokeWidth="1.2"
        opacity={isTargetReached ? '0.9' : '0.4'}
        className={isTargetReached ? 'animate-ping' : ''}
      />

      {/* Mathematical Angle Callout Badge */}
      <g transform={`translate(${center.x + radius + 12}, ${center.y - 18})`}>
        {/* Background box with 1px hairline border */}
        <rect
          x="0"
          y="0"
          width="82"
          height="32"
          rx="4"
          fill="#14181B"
          stroke={strokeColor}
          strokeWidth="1"
          opacity="0.95"
        />
        {/* Corner tick */}
        <line x1="2" y1="2" x2="6" y2="2" stroke={strokeColor} strokeWidth="1" opacity="0.6" />
        <line x1="2" y1="2" x2="2" y2="6" stroke={strokeColor} strokeWidth="1" opacity="0.6" />

        <text x="8" y="12" fill="#7E858B" fontSize="9" fontFamily="JetBrains Mono" fontWeight="500">
          θ JOINT
        </text>
        <text
          x="8"
          y="26"
          fill={isDeviation ? '#FF6B5B' : isTargetReached ? '#C6F432' : '#F0F2EE'}
          fontSize="13"
          fontFamily="JetBrains Mono"
          fontWeight="700"
        >
          {angle.toFixed(1)}°
        </text>
      </g>
    </g>
  );
};
