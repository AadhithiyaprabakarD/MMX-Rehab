import React from 'react';

interface ROMGaugeProps {
  currentAngle: number;
  startAngle: number;
  targetAngle: number;
  tolerance: number;
  isTargetReached: boolean;
  deviationDetected?: boolean;
  currentRom?: number;
}

export const ROMGauge: React.FC<ROMGaugeProps> = ({
  currentAngle,
  startAngle,
  targetAngle,
  tolerance,
  isTargetReached,
  deviationDetected = false,
  currentRom,
}) => {
  // Semicircle geometry
  const radius = 64;
  const strokeWidth = 8;
  const cx = 80;
  const cy = 76;

  // Total angular span from 0 to 180 degrees (mapped to semicircle PI rads)
  const angleToRad = (deg: number) => {
    const clamped = Math.max(0, Math.min(180, deg));
    // Semicircle from left (-PI) to right (0)
    return Math.PI - (clamped / 180) * Math.PI;
  };

  // Current indicator angle
  const currentRad = angleToRad(currentAngle);
  const indicatorX = cx + (radius - 2) * Math.cos(currentRad);
  const indicatorY = cy - (radius - 2) * Math.sin(currentRad);

  // Target wedge zone
  const targetMinRad = angleToRad(Math.min(targetAngle - tolerance, targetAngle + tolerance));
  const targetMaxRad = angleToRad(Math.max(targetAngle - tolerance, targetAngle + tolerance));

  const signalColor = deviationDetected ? '#FF6B5B' : isTargetReached ? '#C6F432' : '#C6F432';

  // Arc path generator
  const arcPath = `M ${cx - radius} ${cy} A ${radius} ${radius} 0 0 1 ${cx + radius} ${cy}`;

  // Gauge ticks at 0°, 45°, 90°, 135°, 180°
  const ticks = [0, 45, 90, 135, 180];

  return (
    <div className="flex flex-col items-center justify-center p-3 bg-[#14181B] rounded-[4px] border border-white/10 select-none">
      <div className="w-full flex items-center justify-between text-[10px] font-mono text-[#7E858B] uppercase tracking-wider mb-1">
        <span>ROM GAUGE</span>
        <span className="text-white/60">0° — 180°</span>
      </div>

      <div className="relative w-[160px] h-[90px] flex items-center justify-center">
        <svg viewBox="0 0 160 92" className="w-full h-full">
          {/* Base track */}
          <path
            d={arcPath}
            fill="none"
            stroke="#22272B"
            strokeWidth={strokeWidth}
            strokeLinecap="round"
          />

          {/* Target Zone Shaded Band */}
          {(() => {
            const minX = cx + radius * Math.cos(targetMinRad);
            const minY = cy - radius * Math.sin(targetMinRad);
            const maxX = cx + radius * Math.cos(targetMaxRad);
            const maxY = cy - radius * Math.sin(targetMaxRad);
            return (
              <path
                d={`M ${minX} ${minY} A ${radius} ${radius} 0 0 1 ${maxX} ${maxY}`}
                fill="none"
                stroke={isTargetReached ? '#C6F432' : 'rgba(198, 244, 50, 0.35)'}
                strokeWidth={strokeWidth + 2}
                opacity="0.8"
              />
            );
          })()}

          {/* Active progress arc */}
          {(() => {
            const minDeg = Math.min(startAngle, currentAngle);
            const maxDeg = Math.max(startAngle, currentAngle);
            const r1 = angleToRad(minDeg);
            const r2 = angleToRad(maxDeg);
            const x1 = cx + radius * Math.cos(r1);
            const y1 = cy - radius * Math.sin(r1);
            const x2 = cx + radius * Math.cos(r2);
            const y2 = cy - radius * Math.sin(r2);
            return (
              <path
                d={`M ${x1} ${y1} A ${radius} ${radius} 0 0 1 ${x2} ${y2}`}
                fill="none"
                stroke={signalColor}
                strokeWidth={strokeWidth - 1}
                strokeLinecap="round"
              />
            );
          })()}

          {/* Tick marks */}
          {ticks.map((deg) => {
            const rad = angleToRad(deg);
            const innerR = radius - strokeWidth / 2 - 3;
            const outerR = radius + strokeWidth / 2 + 4;
            return (
              <line
                key={`tick-${deg}`}
                x1={cx + innerR * Math.cos(rad)}
                y1={cy - innerR * Math.sin(rad)}
                x2={cx + outerR * Math.cos(rad)}
                y2={cy - outerR * Math.sin(rad)}
                stroke="#4E555B"
                strokeWidth="1"
              />
            );
          })}

          {/* Needle / indicator marker */}
          <circle cx={indicatorX} cy={indicatorY} r="4.5" fill="#0E1113" stroke={signalColor} strokeWidth="2" />
          <circle cx={indicatorX} cy={indicatorY} r="2" fill={signalColor} />

          {/* Center degree readout */}
          <text
            x={cx}
            y={cy - 8}
            textAnchor="middle"
            fill={signalColor}
            fontSize="18"
            fontFamily="JetBrains Mono"
            fontWeight="700"
          >
            {Math.round(currentAngle)}°
          </text>
          <text
            x={cx}
            y={cy + 8}
            textAnchor="middle"
            fill="#7E858B"
            fontSize="8"
            fontFamily="JetBrains Mono"
            letterSpacing="0.05em"
          >
            TARGET: {Math.round(targetAngle)}°
          </text>
        </svg>
      </div>

      <div className="w-full flex items-center justify-between text-[10px] font-mono pt-1 border-t border-white/5">
        <span className="text-[#7E858B]">
          {currentRom !== undefined && currentRom > 0 ? (
            <span className="text-[#C6F432] font-semibold">ROM {currentRom.toFixed(1)}°</span>
          ) : (
            `START: ${Math.round(startAngle)}°`
          )}
        </span>
        <span className={isTargetReached ? 'text-[#C6F432] font-semibold' : 'text-[#7E858B]'}>
          {isTargetReached ? '● TARGET HIT' : `Δ ${Math.abs(Math.round(targetAngle - currentAngle))}° REMAINING`}
        </span>
      </div>
    </div>
  );
};
