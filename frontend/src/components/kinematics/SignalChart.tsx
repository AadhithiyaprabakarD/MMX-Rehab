import React from 'react';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  ResponsiveContainer,
  ReferenceLine,
} from 'recharts';

export interface SignalDataPoint {
  frame: number;
  raw: number;
  filtered: number;
  target: number;
}

interface SignalChartProps {
  data: SignalDataPoint[];
  targetAngle: number;
  currentRaw: number;
  currentFiltered: number;
  alpha?: number;
}

export const SignalChart: React.FC<SignalChartProps> = ({
  data,
  targetAngle,
  currentRaw,
  currentFiltered,
  alpha = 0.1,
}) => {
  return (
    <div className="w-full bg-[#14181B] rounded-[4px] border border-white/10 p-3 select-none flex flex-col justify-between">
      {/* Header telemetry line */}
      <div className="flex items-center justify-between text-[10px] font-mono mb-2 pb-1 border-b border-white/5">
        <div className="flex items-center gap-3">
          <span className="text-white font-semibold flex items-center gap-1.5">
            <span className="w-1.5 h-1.5 rounded-full bg-[#C6F432]" />
            SIGNAL FILTER (EMA)
          </span>
          <span className="text-[#7E858B]">α = {alpha.toFixed(2)}</span>
        </div>
        <div className="flex items-center gap-4">
          <span className="text-[#7E858B] flex items-center gap-1">
            <span className="inline-block w-2.5 h-[1px] bg-[#6B7277]" />
            RAW: <strong className="text-white">{currentRaw.toFixed(1)}°</strong>
          </span>
          <span className="text-[#C6F432] flex items-center gap-1">
            <span className="inline-block w-2.5 h-[2px] bg-[#C6F432]" />
            EMA: <strong className="text-[#C6F432]">{currentFiltered.toFixed(1)}°</strong>
          </span>
        </div>
      </div>

      {/* Chart Canvas */}
      <div className="h-[75px] w-full">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={data} margin={{ top: 4, right: 8, bottom: 0, left: -24 }}>
            <YAxis
              domain={[0, 150]}
              tick={{ fill: '#4E555B', fontSize: 9, fontFamily: 'JetBrains Mono' }}
              tickLine={false}
              axisLine={false}
              interval="preserveStartEnd"
            />
            <XAxis dataKey="frame" hide />
            {/* Target threshold guideline */}
            <ReferenceLine
              y={targetAngle}
              stroke="rgba(198, 244, 50, 0.4)"
              strokeDasharray="3 3"
              strokeWidth={1}
            />
            {/* Raw noisy camera sensor line */}
            <Line
              type="linear"
              dataKey="raw"
              stroke="#525B64"
              strokeWidth={1}
              dot={false}
              isAnimationActive={false}
            />
            {/* EMA Filtered Smooth Kinematics line (Electric Lime) */}
            <Line
              type="monotone"
              dataKey="filtered"
              stroke="#C6F432"
              strokeWidth={2}
              dot={false}
              isAnimationActive={false}
            />
          </LineChart>
        </ResponsiveContainer>
      </div>

      {/* Footer scale notation */}
      <div className="flex items-center justify-between text-[9px] font-mono text-[#7E858B] pt-1">
        <span>T - 30 FRAMES</span>
        <span>MMX NUMPY EMA ENGINE (30 FPS)</span>
        <span>REAL-TIME</span>
      </div>
    </div>
  );
};
