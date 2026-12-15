import React, { useState, useEffect } from 'react';
import { Play, Pause, RefreshCw, Eye, Activity, Camera } from 'lucide-react';

interface ExercisePreset {
  name: string;
  joint: string;
  startAngle: number;
  targetAngle: number;
  side: 'left' | 'right';
}

const PRESETS: Record<string, ExercisePreset> = {
  knee: { name: 'Knee Flexion', joint: 'Left Knee', startAngle: 15, targetAngle: 110, side: 'left' },
  squat: { name: 'Squat', joint: 'Bilateral Knees', startAngle: 15, targetAngle: 90, side: 'left' },
  shoulder: { name: 'Shoulder Raise', joint: 'Right Shoulder', startAngle: 20, targetAngle: 90, side: 'right' },
};

export const LiveSkeletonSimulator: React.FC = () => {
  const [selectedKey, setSelectedKey] = useState<string>('knee');
  const [isRunning, setIsRunning] = useState<boolean>(true);
  const [showSkeleton, setShowSkeleton] = useState<boolean>(true);
  const [reps, setReps] = useState<number>(3);
  const [phaseProgress, setPhaseProgress] = useState<number>(0); // 0 to 1 cycle
  const [direction, setDirection] = useState<'flexing' | 'extending'>('flexing');

  const preset = PRESETS[selectedKey];

  useEffect(() => {
    if (!isRunning) return;

    const interval = setInterval(() => {
      setPhaseProgress((prev) => {
        let next = prev + 0.035;
        if (next >= 1) {
          next = 0;
          setDirection((d) => {
            if (d === 'flexing') {
              return 'extending';
            } else {
              setReps((r) => (r >= 10 ? 1 : r + 1));
              return 'flexing';
            }
          });
        }
        return next;
      });
    }, 50);

    return () => clearInterval(interval);
  }, [isRunning]);

  // Sine interpolation for natural human movement
  const cycleVal = direction === 'flexing' ? Math.sin((phaseProgress * Math.PI) / 2) : Math.cos((phaseProgress * Math.PI) / 2);
  const currentAngle = Number(
    (preset.startAngle + (preset.targetAngle - preset.startAngle) * cycleVal).toFixed(1)
  );
  const romReached = currentAngle >= preset.targetAngle - 5;

  return (
    <div className="relative rounded-2xl bg-slate-950 border border-slate-800 shadow-2xl shadow-cyan-950/40 overflow-hidden flex flex-col">
      {/* Top Telemetry Bar */}
      <div className="flex items-center justify-between px-4 py-2.5 bg-slate-900/90 border-b border-slate-800/80 text-xs font-mono">
        <div className="flex items-center gap-2">
          <span className="w-2 h-2 rounded-full bg-emerald-400 animate-ping" />
          <span className="text-emerald-400 font-semibold tracking-wide">MMX LIVE FEED</span>
          <span className="text-slate-500">|</span>
          <span className="text-slate-400 flex items-center gap-1">
            <Camera className="w-3 h-3 text-cyan-400" />
            Standard 1080p Webcam
          </span>
        </div>
        <div className="flex items-center gap-3 text-slate-400">
          <span className="hidden sm:inline">Model: MediaPipe Full</span>
          <span className="text-cyan-400 font-semibold">EMA α=0.10</span>
          <span className="bg-cyan-500/10 text-cyan-400 px-2 py-0.5 rounded border border-cyan-500/20">30 FPS</span>
        </div>
      </div>

      {/* Main Augmented Camera Canvas Area */}
      <div className="relative h-[380px] sm:h-[420px] w-full bg-gradient-to-b from-slate-950 via-[#091122] to-slate-950 flex items-center justify-center overflow-hidden pt-16 sm:pt-0">
        {/* Subtle grid and target guide */}
        <div className="absolute inset-0 bg-[linear-gradient(to_right,#1e293b12_1px,transparent_1px),linear-gradient(to_bottom,#1e293b12_1px,transparent_1px)] bg-[size:24px_24px]" />
        
        {/* XR Scanner Sweep Line */}
        <div className="absolute inset-x-0 h-[2px] bg-gradient-to-r from-transparent via-cyan-400/30 to-transparent animate-scanline pointer-events-none" />

        {/* Augmented Reality Skeleton SVG Layer */}
        <svg
          viewBox="0 0 400 400"
          className="w-full h-full max-h-[380px] select-none pointer-events-none"
        >
          {/* Defs for gradients & glows */}
          <defs>
            <radialGradient id="jointGlow" cx="50%" cy="50%" r="50%">
              <stop offset="0%" stopColor="#06b6d4" stopOpacity="1" />
              <stop offset="100%" stopColor="#06b6d4" stopOpacity="0" />
            </radialGradient>
            <filter id="glow">
              <feGaussianBlur stdDeviation="3" result="coloredBlur" />
              <feMerge>
                <feMergeNode in="coloredBlur" />
                <feMergeNode in="SourceGraphic" />
              </feMerge>
            </filter>
          </defs>

          {/* Body Silhouette Outline (Ghost representation of patient) */}
          <g opacity="0.25" stroke="#475569" strokeWidth="1.5" fill="none">
            {/* Head */}
            <circle cx="200" cy="70" r="28" fill="#1e293b" />
            {/* Torso */}
            <path d="M 172 105 L 228 105 L 218 210 L 182 210 Z" fill="#1e293b" />
          </g>

          {/* Skeletal Rig Overlay */}
          {showSkeleton && (
            <g>
              {/* Torso & Spine */}
              <line x1="200" y1="98" x2="200" y2="210" stroke="#06b6d4" strokeWidth="3" opacity="0.6" strokeDasharray="4 2" />
              {/* Shoulder Bar */}
              <line x1="160" y1="110" x2="240" y2="110" stroke="#06b6d4" strokeWidth="3" opacity="0.8" />
              {/* Pelvis Bar */}
              <line x1="175" y1="210" x2="225" y2="210" stroke="#06b6d4" strokeWidth="3" opacity="0.8" />

              {/* Right Arm (Stationary) */}
              <line x1="240" y1="110" x2="265" y2="160" stroke="#06b6d4" strokeWidth="2.5" />
              <line x1="265" y1="160" x2="275" y2="215" stroke="#06b6d4" strokeWidth="2.5" />
              <circle cx="265" cy="160" r="4" fill="#06b6d4" />
              <circle cx="275" cy="215" r="3.5" fill="#06b6d4" />

              {/* Left Arm */}
              <line x1="160" y1="110" x2="135" y2="160" stroke="#06b6d4" strokeWidth="2.5" />
              <line x1="135" y1="160" x2="125" y2="215" stroke="#06b6d4" strokeWidth="2.5" />
              <circle cx="135" cy="160" r="4" fill="#06b6d4" />
              <circle cx="125" cy="215" r="3.5" fill="#06b6d4" />

              {/* Right Leg (Ground support) */}
              <line x1="225" y1="210" x2="230" y2="295" stroke="#06b6d4" strokeWidth="3" opacity="0.7" />
              <line x1="230" y1="295" x2="232" y2="370" stroke="#06b6d4" strokeWidth="3" opacity="0.7" />
              <circle cx="230" cy="295" r="4" fill="#06b6d4" />
              <circle cx="232" cy="370" r="4" fill="#06b6d4" />

              {/* Dynamic Left Leg with Flexion Kinematics */}
              {(() => {
                const hipX = 175;
                const hipY = 210;
                // Knee position
                const kneeX = 165 - (currentAngle / 110) * 18;
                const kneeY = 295 - (currentAngle / 110) * 8;
                // Ankle angle rotates backward with knee flexion
                const rad = ((180 - currentAngle) * Math.PI) / 180;
                const tibiaLen = 78;
                const ankleX = kneeX - Math.sin(rad * 0.9) * tibiaLen * 0.85;
                const ankleY = kneeY + Math.cos(rad * 0.9) * tibiaLen;

                return (
                  <g>
                    {/* Femur (Thigh) */}
                    <line x1={hipX} y1={hipY} x2={kneeX} y2={kneeY} stroke="#06b6d4" strokeWidth="3.5" />
                    {/* Tibia (Shin) */}
                    <line x1={kneeX} y1={kneeY} x2={ankleX} y2={ankleY} stroke={romReached ? '#10b981' : '#06b6d4'} strokeWidth="3.5" />

                    {/* Target Angle Arc at Knee Joint */}
                    <path
                      d={`M ${kneeX - 18} ${kneeY} A 22 22 0 0 1 ${kneeX - 4} ${kneeY + 20}`}
                      fill="none"
                      stroke={romReached ? '#10b981' : '#38bdf8'}
                      strokeWidth="2"
                      strokeDasharray="2 2"
                    />

                    {/* Measured Knee Landmark (Hero Highlight) */}
                    <circle cx={kneeX} cy={kneeY} r="9" fill="url(#jointGlow)" opacity="0.8" />
                    <circle cx={kneeX} cy={kneeY} r="5" fill={romReached ? '#10b981' : '#06b6d4'} stroke="#fff" strokeWidth="1.5" />

                    {/* HUD Callout Pin on Knee */}
                    <g transform={`translate(${kneeX - 110}, ${kneeY - 14})`}>
                      <rect width="94" height="32" rx="6" fill="#090d16" stroke={romReached ? '#10b981' : '#06b6d4'} strokeWidth="1.2" opacity="0.95" />
                      <text x="8" y="14" fill="#94a3b8" fontSize="9" fontFamily="monospace">KNEE ANGLE</text>
                      <text x="8" y="27" fill={romReached ? '#34d399' : '#38bdf8'} fontSize="13" fontWeight="bold" fontFamily="monospace">
                        {currentAngle}°
                      </text>
                    </g>

                    {/* Ankle landmark */}
                    <circle cx={ankleX} cy={ankleY} r="4" fill="#06b6d4" />
                  </g>
                );
              })()}

              {/* Head landmark */}
              <circle cx="200" cy="70" r="5" fill="#06b6d4" />
              {/* Shoulders */}
              <circle cx="160" cy="110" r="4.5" fill="#06b6d4" />
              <circle cx="240" cy="110" r="4.5" fill="#06b6d4" />
              {/* Hips */}
              <circle cx="175" cy="210" r="4.5" fill="#06b6d4" />
              <circle cx="225" cy="210" r="4.5" fill="#06b6d4" />
            </g>
          )}
        </svg>

        {/* Live HUD Floating Badges & Metric Panels */}
        {/* Top-left: Exercise Target Status */}
        <div className="absolute top-3 left-3 sm:top-4 sm:left-4 flex flex-col gap-1.5 sm:gap-2">
          <div className="bg-slate-900/90 border border-slate-700/80 rounded-lg p-2 sm:p-2.5 backdrop-blur-md shadow-md min-w-[108px] sm:min-w-[130px]">
            <div className="text-[10px] uppercase font-mono text-slate-400">Target Angle</div>
            <div className="text-base font-bold font-mono text-cyan-400 flex items-baseline gap-1">
              <span>{preset.targetAngle}°</span>
              <span className="text-[10px] text-slate-400">± 5°</span>
            </div>
          </div>
          <div className="bg-slate-900/90 border border-slate-700/80 rounded-lg p-2.5 backdrop-blur-md shadow-md min-w-[130px]">
            <div className="text-[10px] uppercase font-mono text-slate-400">Repetitions</div>
            <div className="text-xl font-extrabold font-mono text-white flex items-baseline gap-1">
              <span>{reps}</span>
              <span className="text-xs text-slate-400 font-normal">/ 10</span>
            </div>
          </div>
        </div>

        {/* Top-right: Real-time Feedback Banner */}
        <div className="absolute top-3 right-3 sm:top-4 sm:right-4 flex flex-col items-end gap-1.5 sm:gap-2 max-w-[155px] sm:max-w-[200px]">
          <div
            className={`px-3 py-2 rounded-lg border text-xs font-medium backdrop-blur-md shadow-md transition-all duration-300 ${
              romReached
                ? 'bg-emerald-950/80 border-emerald-500/60 text-emerald-300 shadow-emerald-500/20'
                : 'bg-slate-900/90 border-cyan-500/40 text-cyan-200'
            }`}
          >
            <div className="flex items-center gap-1.5">
              <Activity className="w-3.5 h-3.5 shrink-0" />
              <span className="font-semibold">{romReached ? 'Target Reached!' : 'Tracking Motion'}</span>
            </div>
            <p className="text-[10px] mt-0.5 text-slate-300">
              {romReached ? 'Complete full extension slowly.' : 'Smooth continuous flexion.'}
            </p>
          </div>

          <div className="bg-slate-900/80 border border-slate-800 rounded-md px-2 py-1 text-[10px] font-mono text-slate-400">
            CONFIDENCE: <span className="text-emerald-400 font-bold">98.4%</span>
          </div>
        </div>

        {/* Bottom Bar within Camera Overlay: Range of Motion Progress */}
        <div className="absolute bottom-3 inset-x-4">
          <div className="bg-slate-900/90 border border-slate-800 rounded-lg p-2.5 backdrop-blur-md flex items-center justify-between gap-3">
            <span className="text-[11px] font-mono text-slate-400 whitespace-nowrap">ROM PROGRESS</span>
            <div className="w-full bg-slate-800 rounded-full h-2.5 overflow-hidden">
              <div
                className={`h-full transition-all duration-75 rounded-full ${
                  romReached ? 'bg-gradient-to-r from-emerald-500 to-teal-400' : 'bg-gradient-to-r from-cyan-500 to-sky-400'
                }`}
                style={{ width: `${Math.min(100, (currentAngle / preset.targetAngle) * 100)}%` }}
              />
            </div>
            <span className="text-xs font-mono font-bold text-slate-200 whitespace-nowrap">
              {Math.round((currentAngle / preset.targetAngle) * 100)}%
            </span>
          </div>
        </div>
      </div>

      {/* Simulator Interactive Control Deck */}
      <div className="px-4 py-3 bg-slate-900/95 border-t border-slate-800 flex flex-wrap items-center justify-between gap-3 text-xs">
        {/* Preset Selector */}
        <div className="flex items-center gap-1.5 bg-slate-950 p-1 rounded-lg border border-slate-800">
          {Object.entries(PRESETS).map(([key, p]) => (
            <button
              key={key}
              onClick={() => {
                setSelectedKey(key);
                setReps(1);
              }}
              className={`px-2.5 py-1 rounded text-xs font-medium transition-all ${
                selectedKey === key
                  ? 'bg-cyan-500 text-slate-950 font-semibold'
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              {p.name}
            </button>
          ))}
        </div>

        {/* Playback Toggles */}
        <div className="flex items-center gap-2">
          <button
            onClick={() => setShowSkeleton(!showSkeleton)}
            className={`p-1.5 rounded border transition-colors flex items-center gap-1 ${
              showSkeleton
                ? 'bg-cyan-500/10 text-cyan-400 border-cyan-500/30'
                : 'bg-slate-800 text-slate-400 border-slate-700'
            }`}
            title="Toggle Skeleton Overlay"
          >
            <Eye className="w-3.5 h-3.5" />
            <span className="hidden sm:inline">Overlay</span>
          </button>
          <button
            onClick={() => setIsRunning(!isRunning)}
            className="p-1.5 rounded bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 transition-colors flex items-center gap-1"
            title={isRunning ? 'Pause Simulation' : 'Resume Simulation'}
          >
            {isRunning ? <Pause className="w-3.5 h-3.5" /> : <Play className="w-3.5 h-3.5" />}
            <span className="hidden sm:inline">{isRunning ? 'Pause' : 'Resume'}</span>
          </button>
          <button
            onClick={() => {
              setReps(0);
              setPhaseProgress(0);
            }}
            className="p-1.5 rounded bg-slate-800 hover:bg-slate-700 text-slate-400 hover:text-slate-200 border border-slate-700 transition-colors"
            title="Reset Counter"
          >
            <RefreshCw className="w-3.5 h-3.5" />
          </button>
        </div>
      </div>
    </div>
  );
};
