import React from 'react';
import { Volume2, VolumeX, ShieldAlert, CheckCircle2, Activity } from 'lucide-react';

interface TelemetryHUDProps {
  currentAngle: number;
  targetAngle: number;
  reps: number;
  targetReps: number;
  currentSet?: number;
  totalSets?: number;
  isTargetReached: boolean;
  deviationDetected: boolean;
  deviationMessage?: string;
  formQuality: number; // 0..100
  elapsedSeconds: number;
  voiceFeedbackEnabled: boolean;
  onToggleVoice: () => void;
  direction?: 'increasing' | 'decreasing';
}

export const TelemetryHUD: React.FC<TelemetryHUDProps> = ({
  currentAngle,
  targetAngle,
  reps,
  targetReps,
  currentSet = 1,
  totalSets = 3,
  isTargetReached,
  deviationDetected,
  deviationMessage,
  formQuality,
  elapsedSeconds,
  voiceFeedbackEnabled,
  onToggleVoice,
  direction = 'increasing',
}) => {
  // Format MM:SS
  const mins = Math.floor(elapsedSeconds / 60);
  const secs = elapsedSeconds % 60;
  const timeFormatted = `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;

  // Formulate dynamic clinical movement guidance instruction
  const diff = Math.round(targetAngle - currentAngle);
  let feedbackText = 'Maintain smooth, steady motion';
  let bannerState: 'normal' | 'success' | 'warning' = 'normal';

  if (deviationDetected) {
    bannerState = 'warning';
    feedbackText = deviationMessage || 'Compensatory movement detected: restore neutral posture';
  } else if (isTargetReached) {
    bannerState = 'success';
    feedbackText = 'TARGET ANGLE REACHED · Return slowly to starting position';
  } else if (direction === 'increasing' && diff > 0) {
    feedbackText = `Bend further: ${diff}° needed to reach target threshold`;
  } else if (direction === 'decreasing' && diff < 0) {
    feedbackText = `Flex further: ${Math.abs(diff)}° needed to reach target threshold`;
  }

  return (
    <div className="w-full flex flex-col gap-3 select-none">
      {/* Dynamic Audio/Visual Guidance Banner (High Visibility at Arm's Length) */}
      <div
        className={`w-full px-4 py-3 rounded-lg border flex items-center justify-between transition-all duration-200 shadow-md ${
          bannerState === 'warning'
            ? 'bg-[#FF6B5B]/20 border-[#FF6B5B] text-[#FF6B5B] animate-pulse ring-2 ring-[#FF6B5B]/30'
            : bannerState === 'success'
            ? 'bg-[#C6F432]/20 border-[#C6F432] text-[#C6F432] ring-2 ring-[#C6F432]/30'
            : 'bg-[#14181B] border-white/15 text-[#F0F2EE]'
        }`}
      >
        <div className="flex items-center gap-3 min-w-0 flex-1">
          {bannerState === 'warning' ? (
            <ShieldAlert className="w-6 h-6 shrink-0 text-[#FF6B5B]" />
          ) : bannerState === 'success' ? (
            <CheckCircle2 className="w-6 h-6 shrink-0 text-[#C6F432]" />
          ) : (
            <Activity className="w-6 h-6 shrink-0 text-[#C6F432]" />
          )}
          <div className="min-w-0 flex-1">
            <div className="text-[10px] font-mono tracking-wider uppercase opacity-75">
              {bannerState === 'warning' ? 'POSTURE CORRECTION ALERT' : bannerState === 'success' ? 'EXCURSION CONFIRMED' : 'REAL-TIME EXERCISE GUIDANCE'}
            </div>
            <span className="font-mono text-xs sm:text-base font-bold tracking-tight uppercase block break-words leading-snug">
              {feedbackText}
            </span>
          </div>
        </div>

        {/* Voice guidance button */}
        <button
          onClick={onToggleVoice}
          className={`shrink-0 p-2 rounded-md border text-xs font-mono flex items-center gap-1.5 transition-colors cursor-pointer ${
            voiceFeedbackEnabled
              ? 'border-[#C6F432]/40 text-[#C6F432] bg-[#C6F432]/10'
              : 'border-white/10 text-[#7E858B] hover:text-white'
          }`}
          title={voiceFeedbackEnabled ? 'Voice Guidance Active' : 'Voice Guidance Muted'}
        >
          {voiceFeedbackEnabled ? <Volume2 className="w-4 h-4" /> : <VolumeX className="w-4 h-4" />}
          <span className="hidden sm:inline text-[10px] uppercase font-bold">
            {voiceFeedbackEnabled ? 'VOICE ON' : 'MUTED'}
          </span>
        </button>
      </div>

      {/* Arm's Length Metric Tiles (Giant Typography readable from 1-2 meters) */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-2.5">
        {/* Metric 1: Joint Angle (Hero Readout) */}
        <div className="p-3.5 bg-[#14181B] rounded-lg border border-white/10 flex flex-col justify-between shadow-xs">
          <div className="flex items-center justify-between text-[10px] font-mono text-[#7E858B] uppercase tracking-wider">
            <span>JOINT ANGLE θ</span>
            <span className={isTargetReached ? 'text-[#C6F432] font-bold' : 'text-white/40'}>
              TARGET {Math.round(targetAngle)}°
            </span>
          </div>
          <div className="mt-1 flex items-baseline">
            <span
              className={`font-mono font-extrabold text-5xl sm:text-6xl tracking-tighter ${
                deviationDetected
                  ? 'text-[#FF6B5B]'
                  : isTargetReached
                  ? 'text-[#C6F432]'
                  : 'text-[#F0F2EE]'
              }`}
            >
              {Math.round(currentAngle)}
            </span>
            <span className="text-xl sm:text-2xl font-mono text-[#7E858B] ml-0.5">°</span>
          </div>
          <div className="text-[10px] font-mono text-[#7E858B] mt-0.5 flex items-center justify-between">
            <span>3D VECTOR (±5°)</span>
            <span className="text-[#C6F432]">EMA SMOOTHED</span>
          </div>
        </div>

        {/* Metric 2: Repetition Counter (Giant) */}
        <div className="p-3.5 bg-[#14181B] rounded-lg border border-white/10 flex flex-col justify-between shadow-xs">
          <div className="flex items-center justify-between text-[10px] font-mono text-[#7E858B] uppercase tracking-wider">
            <span>REPETITIONS</span>
            <span className="text-cyan-400 font-bold">SET {currentSet} OF {totalSets}</span>
          </div>
          <div className="mt-1 flex items-baseline">
            <span className="font-mono font-extrabold text-5xl sm:text-6xl tracking-tighter text-[#F0F2EE]">
              {reps.toString().padStart(2, '0')}
            </span>
            <span className="text-xl sm:text-2xl font-mono text-[#7E858B] ml-1">
              / {targetReps.toString().padStart(2, '0')}
            </span>
          </div>
          <div className="text-[10px] font-mono text-[#7E858B] mt-0.5 flex items-center justify-between">
            <span>HYSTERESIS (N=2)</span>
            <span className="text-white">REPS THIS SET</span>
          </div>
        </div>

        {/* Metric 3: Movement Quality Score */}
        <div className="p-3.5 bg-[#14181B] rounded-lg border border-white/10 flex flex-col justify-between shadow-xs">
          <div className="flex items-center justify-between text-[10px] font-mono text-[#7E858B] uppercase tracking-wider">
            <span>FORM QUALITY</span>
            <span className={formQuality >= 90 ? 'text-[#C6F432] font-bold' : 'text-[#FF6B5B] font-bold'}>
              {formQuality >= 90 ? 'OPTIMAL' : 'DEVIATED'}
            </span>
          </div>
          <div className="mt-1 flex items-baseline">
            <span
              className={`font-mono font-extrabold text-5xl sm:text-6xl tracking-tighter ${
                formQuality >= 90 ? 'text-[#C6F432]' : 'text-[#FF6B5B]'
              }`}
            >
              {formQuality}
            </span>
            <span className="text-xl sm:text-2xl font-mono text-[#7E858B] ml-0.5">%</span>
          </div>
          <div className="text-[10px] font-mono text-[#7E858B] mt-0.5">
            ALGORITHM ESTIMATE (SMOOTHNESS)
          </div>
        </div>

        {/* Metric 4: Session Timer */}
        <div className="p-3.5 bg-[#14181B] rounded-lg border border-white/10 flex flex-col justify-between shadow-xs">
          <div className="flex items-center justify-between text-[10px] font-mono text-[#7E858B] uppercase tracking-wider">
            <span>ACTIVE TIME</span>
            <span className="text-[#C6F432] font-bold animate-pulse">● LIVE</span>
          </div>
          <div className="mt-1 flex items-baseline">
            <span className="font-mono font-extrabold text-4xl sm:text-5xl tracking-tighter text-[#F0F2EE]">
              {timeFormatted}
            </span>
          </div>
          <div className="text-[10px] font-mono text-[#7E858B] mt-0.5">
            CADENCE: 3.2s / REP (TARGET 4.0s)
          </div>
        </div>
      </div>
    </div>
  );
};
