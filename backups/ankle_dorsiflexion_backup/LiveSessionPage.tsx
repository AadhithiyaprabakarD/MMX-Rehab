import React, { useState, useEffect, useRef } from 'react';
import {
  Play,
  Pause,
  RotateCcw,
  Square,
  ChevronDown,
  AlertCircle,
  CheckCircle,
} from 'lucide-react';
import { SIX_CORE_EXERCISES, type ExerciseDefinition } from '../mock/exercises';
import { computeExercisePose, type Landmark } from '../mock/poseLandmarks';
import { mmxApi } from '../services/mmxApi';
import { getExerciseConfig, DEFAULT_SHOULDER_STAGE_CONFIG } from '../lib/pose/angles';
import type { PosePipelineTelemetry, ExerciseSide, ShoulderStageConfig, ShoulderProgressionData } from '../lib/pose/types';
import { CameraViewport } from '../components/kinematics/CameraViewport';
import { TelemetryHUD } from '../components/kinematics/TelemetryHUD';
import { ROMGauge } from '../components/kinematics/ROMGauge';
import { SignalChart, type SignalDataPoint } from '../components/kinematics/SignalChart';

export interface CompletedSessionReport {
  exerciseId: string;
  side: ExerciseSide;
  reps: number;
  peakRom: number;
  durationSeconds: number;
  formQuality: number;
  targetReached: boolean;
  savedReportId?: number;
  saveFailed?: boolean;
  stoppedForPain?: boolean;
  isDemo?: boolean;
  sessionSource?: 'live_webcam' | 'synthetic_demo' | 'legacy' | string;
  angleSeries: SignalDataPoint[];
}

interface LiveSessionPageProps {
  initialExerciseId?: string;
  patientId?: string;
  onEndSession?: (report?: CompletedSessionReport) => void;
  onOpenDashboard?: () => void;
}

const EXERCISE_JOINT_CONFIG: Record<
  string,
  { activeJointId: number; proximalId: number; distalId: number; backendKey: string; backendExercise: string }
> = {
  shoulder_raise: { activeJointId: 12, proximalId: 24, distalId: 14, backendKey: 'right_shoulder', backendExercise: 'right_shoulder_raise' },
  elbow_flexion: { activeJointId: 14, proximalId: 12, distalId: 16, backendKey: 'right_elbow', backendExercise: 'right_elbow_flexion' },
  knee_flexion: { activeJointId: 25, proximalId: 23, distalId: 27, backendKey: 'left_knee', backendExercise: 'left_knee_flexion' },
  squat: { activeJointId: 25, proximalId: 23, distalId: 27, backendKey: 'left_knee', backendExercise: 'left_squat' },
  hip_flexion: { activeJointId: 23, proximalId: 11, distalId: 25, backendKey: 'left_hip', backendExercise: 'left_hip_flexion' },
  ankle_dorsiflexion: { activeJointId: 27, proximalId: 25, distalId: 31, backendKey: 'left_ankle', backendExercise: 'left_ankle_movement' },
};

export const LiveSessionPage: React.FC<LiveSessionPageProps> = ({
  initialExerciseId = 'shoulder_raise',
  patientId = 'pt-001',
  onEndSession,
  onOpenDashboard,
}) => {
  // Current exercise selection
  const [selectedExerciseId, setSelectedExerciseId] = useState<string>(initialExerciseId);
  const [selectedSide, setSelectedSide] = useState<ExerciseSide>(
    SIX_CORE_EXERCISES[initialExerciseId]?.side ?? 'right'
  );
  const exercise: ExerciseDefinition = SIX_CORE_EXERCISES[selectedExerciseId] || SIX_CORE_EXERCISES.shoulder_raise;

  // Session State (start clean at 0 so real readings are never polluted by mock defaults)
  const [isSessionActive, setIsSessionActive] = useState<boolean>(true);
  const [isPaused, setIsPaused] = useState<boolean>(false);
  const [reps, setReps] = useState<number>(0);
  const [currentSet, setCurrentSet] = useState<number>(1);
  const totalSets = 3;
  const targetReps = 10;
  const setRepOffsetRef = useRef<number>(0);
  const lastTelemetryRepCountRef = useRef<number>(0);
  const totalRepsRef = useRef<number>(0);
  const [elapsedSeconds, setElapsedSeconds] = useState<number>(0);
  const sessionStartTimeRef = useRef<string>(new Date().toISOString());
  const peakRomRef = useRef<number>(0);
  const fullAngleSeriesRef = useRef<SignalDataPoint[]>([]);
  const formQualitySamplesRef = useRef<number[]>([]);
  const hadLiveWebcamTelemetryRef = useRef<boolean>(false);
  const idempotencyKeyRef = useRef<string>(
    typeof crypto !== 'undefined' && typeof crypto.randomUUID === 'function'
      ? crypto.randomUUID()
      : `mmx-${Date.now()}-${Math.random().toString(36).slice(2, 10)}`
  );
  const [voiceEnabled, setVoiceEnabled] = useState<boolean>(true);
  const [simulateDeviation, setSimulateDeviation] = useState<boolean>(false);
  const [formQuality, setFormQuality] = useState<number>(96);

  // Kinematic cycle animation
  const [cycleProgress, setCycleProgress] = useState<number>(0);
  const [cycleDirection, setCycleDirection] = useState<'forward' | 'return'>('forward');

  // Backend Integration State
  const [backendConnected, setBackendConnected] = useState<boolean>(false);
  const [backendSessionId, setBackendSessionId] = useState<string | null>(null);
  const [isLiveVisionActive, setIsLiveVisionActive] = useState<boolean>(false);
  const [isWebcamActive, setIsWebcamActive] = useState<boolean>(false);
  const [backendLatencyMs, setBackendLatencyMs] = useState<number>(24);
  const [backendFps, setBackendFps] = useState<number>(30.0);
  const lastFrameTimeRef = useRef<number>(performance.now());

  // Check backend health
  useEffect(() => {
    let active = true;
    const check = () => {
      mmxApi
        .checkHealth()
        .then((h) => {
          if (active && h.status === 'ok') {
            setBackendConnected(true);
          }
        })
        .catch(() => {
          if (active) setBackendConnected(false);
        });
    };
    check();
    const interval = setInterval(check, 2000);
    return () => {
      active = false;
      clearInterval(interval);
    };
  }, []);

  // Initialize Backend Session (with auto-recreation if session expired or lost)
  useEffect(() => {
    if (!backendConnected || backendSessionId) return;
    let active = true;

    const config = EXERCISE_JOINT_CONFIG[selectedExerciseId];
    const backendExerciseName = config?.backendExercise || selectedExerciseId;

    mmxApi
      .createSession({
        exercise: backendExerciseName,
        measurement_mode: '3d',
        min_visibility: 0.40,
        alpha: exercise.emaAlpha,
      })
      .then((res) => {
        if (active) {
          setBackendSessionId(res.session_id);
        }
      })
      .catch((err) => {
        console.warn('Backend session creation deferred:', err);
      });

    return () => {
      active = false;
    };
  }, [backendConnected, backendSessionId, selectedExerciseId, exercise.emaAlpha]);

  // Framing & Pose Detection State
  const [framingGuidance, setFramingGuidance] = useState<string | null>(null);
  const [poseDetected, setPoseDetected] = useState<boolean>(false);
  const [resetSignal, setResetSignal] = useState<number>(0);
  const [shoulderStageConfig, setShoulderStageConfig] = useState<ShoulderStageConfig>(DEFAULT_SHOULDER_STAGE_CONFIG);
  const [shoulderProgression, setShoulderProgression] = useState<ShoulderProgressionData | null>(null);
  const undetectedCountRef = useRef<number>(0);
  const prevTargetReachedRef = useRef<boolean>(false);
  const prevShoulderStepRef = useRef<1 | 2>(1);
  const lastDeviationCueTimeRef = useRef<number>(0);

  // Synchronize joint chain indices whenever selectedExerciseId or selectedSide changes
  useEffect(() => {
    const resolved = getExerciseConfig(selectedExerciseId, selectedSide);
    const [proximal, center, distal] = resolved.jointTriplet;
    setActiveJointId(center);
    setProximalId(proximal);
    setDistalId(distal);
  }, [selectedExerciseId, selectedSide]);

  // Throttled (~9 Hz) telemetry handler from in-browser MediaPipe + One Euro pipeline
  const handleLiveTelemetry = (telemetry: PosePipelineTelemetry): void => {
    setBackendFps(telemetry.cameraFps);
    setBackendLatencyMs(telemetry.totalLatencyMs);

    if (telemetry.isPosePresent) {
      undetectedCountRef.current = 0;
      setPoseDetected(true);
      setIsLiveVisionActive(true);

      if (!telemetry.isMeasurementValid) {
        setFramingGuidance(
          telemetry.invalidReason || `Tracking ${telemetry.measurementState.toLowerCase().replace(/_/g, ' ')} — hold steady`
        );
        setCurrentFilteredAngle(telemetry.currentAngle);
        setCurrentRawAngle(telemetry.rawAngle);
        setReps(telemetry.repCount);
        setCurrentRom(telemetry.peakRom);
        return;
      }

      hadLiveWebcamTelemetryRef.current = true;
      const minConfRequired = selectedExerciseId === 'ankle_dorsiflexion' ? 0.15 : 0.45;
      if (telemetry.activeConfidence < minConfRequired) {
        setFramingGuidance(`Step back: ${exercise.name} target joint is partially out of frame`);
      } else {
        setFramingGuidance(null);
      }

      setCurrentRawAngle(telemetry.rawAngle);
      setCurrentFilteredAngle(telemetry.currentAngle);
      const nextPeakRom = Math.max(peakRomRef.current, telemetry.peakRom);
      peakRomRef.current = nextPeakRom;
      setCurrentRom(nextPeakRom);
      if (typeof telemetry.formQuality === 'number') {
        setFormQuality(telemetry.formQuality);
        formQualitySamplesRef.current.push(telemetry.formQuality);
        if (formQualitySamplesRef.current.length > 600) {
          formQualitySamplesRef.current.shift();
        }
      }
      if (telemetry.shoulderProgression) {
        setShoulderProgression(telemetry.shoulderProgression);
        if (telemetry.shoulderProgression.activeStep === 2 && prevShoulderStepRef.current === 1) {
          speakCue('Step 1 complete! Continue raising your arm overhead for Step 2.');
        }
        prevShoulderStepRef.current = telemetry.shoulderProgression.activeStep;
      } else {
        setShoulderProgression(null);
      }

      // Voice cue on target reached transition
      if (telemetry.isTargetReached && !prevTargetReachedRef.current) {
        speakCue('Target reached, hold and return');
      }
      prevTargetReachedRef.current = telemetry.isTargetReached;

      const effectiveGoal =
        selectedExerciseId === 'shoulder_raise'
          ? shoulderStageConfig.step1RepsGoal + shoulderStageConfig.step2RepsGoal
          : targetReps;
      lastTelemetryRepCountRef.current = telemetry.repCount;
      totalRepsRef.current = telemetry.repCount;
      const repsInSet = Math.max(0, telemetry.repCount - setRepOffsetRef.current);

      if (repsInSet >= effectiveGoal) {
        if (currentSet < totalSets) {
          const nextSet = currentSet + 1;
          setRepOffsetRef.current = telemetry.repCount;
          setCurrentSet(nextSet);
          setReps(0);
          speakCue(`Set ${currentSet} complete. Starting set ${nextSet}.`);
        } else {
          setReps(repsInSet);
          speakCue('All sets complete, great work!');
        }
      } else {
        setReps((prevReps) => {
          if (repsInSet > prevReps) {
            speakCue(`Repetition ${repsInSet}`);
          }
          return repsInSet;
        });
      }

      const hasDeviation = simulateDeviation || telemetry.deviationDetected;
      setDeviationDetected(hasDeviation);
      setDeviationMessage(
        simulateDeviation
          ? 'VALGUS SIMULATED: Keep joint aligned in primary plane'
          : telemetry.deviationMessage
      );

      // Throttled corrective voice cue (max once per 6s)
      if (hasDeviation && telemetry.deviationMessage && performance.now() - lastDeviationCueTimeRef.current > 6000) {
        lastDeviationCueTimeRef.current = performance.now();
        speakCue(telemetry.deviationMessage.split(':')[0]);
      }

      frameCountRef.current += 1;
      const newPoint: SignalDataPoint = {
        frame: frameCountRef.current,
        raw: telemetry.rawAngle,
        filtered: telemetry.currentAngle,
        target: exercise.targetAngle,
      };
      fullAngleSeriesRef.current.push(newPoint);
      if (fullAngleSeriesRef.current.length > 600) {
        fullAngleSeriesRef.current.shift();
      }
      setSignalBuffer((prev) => {
        const updated = [...prev, newPoint];
        return updated.length > 30 ? updated.slice(updated.length - 30) : updated;
      });
    } else {
      undetectedCountRef.current += 1;
      if (undetectedCountRef.current > 2) {
        setPoseDetected(false);
        setFramingGuidance('No body detected. Step back and position yourself in frame.');
      }
    }
  };

  // Pose & Telemetry state
  const [landmarks, setLandmarks] = useState<Landmark[]>([]);
  const [currentRawAngle, setCurrentRawAngle] = useState<number>(15.0);
  const [currentFilteredAngle, setCurrentFilteredAngle] = useState<number>(15.0);
  const initialConfig = EXERCISE_JOINT_CONFIG['shoulder_raise'] || { activeJointId: 12, proximalId: 24, distalId: 14 };
  const [activeJointId, setActiveJointId] = useState<number>(initialConfig.activeJointId);
  const [proximalId, setProximalId] = useState<number>(initialConfig.proximalId);
  const [distalId, setDistalId] = useState<number>(initialConfig.distalId);
  const [deviationDetected, setDeviationDetected] = useState<boolean>(false);
  const [deviationMessage, setDeviationMessage] = useState<string | undefined>(undefined);
  const [currentRom, setCurrentRom] = useState<number>(0);
  const [jointVelocity, setJointVelocity] = useState<number>(0);

  // Signal History Buffer for Raw vs EMA chart (last 30 frames)
  const [signalBuffer, setSignalBuffer] = useState<SignalDataPoint[]>([]);
  const frameCountRef = useRef<number>(0);

  // Audio Speech Synthesis feedback helper
  const speakCue = (text: string) => {
    if (!voiceEnabled || typeof window === 'undefined' || !window.speechSynthesis) return;
    try {
      window.speechSynthesis.cancel();
      const utterance = new SpeechSynthesisUtterance(text);
      utterance.rate = 1.05;
      utterance.pitch = 1.0;
      utterance.volume = 0.8;
      window.speechSynthesis.speak(utterance);
    } catch (e) {
      // Audio cue fallback
    }
  };

  // Timer loop
  useEffect(() => {
    if (!isSessionActive || isPaused) return;
    const timer = setInterval(() => {
      setElapsedSeconds((s) => s + 1);
    }, 1000);
    return () => clearInterval(timer);
  }, [isSessionActive, isPaused]);

  // High-frequency Kinematic Loop (30 FPS fallback simulation)
  useEffect(() => {
    if (!isSessionActive || isPaused || isLiveVisionActive || isWebcamActive) return;

    const frameInterval = setInterval(() => {
      // Advance cycle progress
      setCycleProgress((prev) => {
        let next = prev + 0.032;
        if (next >= 1.0) {
          next = 0.0;
          setCycleDirection((d) => {
            if (d === 'forward') {
              // Target inflection reached!
              speakCue('Target angle reached. Hold, then return.');
              return 'return';
            } else {
              // Rep completed
              setReps((r) => {
                const updated = r + 1;
                totalRepsRef.current += 1;
                if (updated >= targetReps) {
                  if (currentSet < totalSets) {
                    const nextSet = currentSet + 1;
                    setCurrentSet(nextSet);
                    speakCue(`Set ${currentSet} complete. Starting set ${nextSet}.`);
                    return 0;
                  }
                  speakCue('All sets complete, great work!');
                  return updated;
                }
                speakCue(`Repetition ${updated}`);
                return updated;
              });
              return 'forward';
            }
          });
        }
        return next;
      });
    }, 33); // ~30 FPS

    return () => clearInterval(frameInterval);
  }, [isSessionActive, isPaused, targetReps, voiceEnabled, isLiveVisionActive, isWebcamActive]);

  // Compute 3D Landmarks and angles based on cycle progress (fallback simulation)
  useEffect(() => {
    if (isLiveVisionActive || isWebcamActive) return;

    // Sine wave interpolation for smooth physiological motion
    const normalizedProgress =
      cycleDirection === 'forward'
        ? Math.sin((cycleProgress * Math.PI) / 2)
        : Math.cos((cycleProgress * Math.PI) / 2);

    const result = computeExercisePose(selectedExerciseId, normalizedProgress, simulateDeviation);

    setLandmarks(result.landmarks);
    setCurrentRawAngle(result.rawAngle);
    setCurrentFilteredAngle(result.filteredAngle);
    setActiveJointId(result.activeJointId);
    setProximalId(result.proximalId);
    setDistalId(result.distalId);
    setDeviationDetected(result.deviationDetected);
    setDeviationMessage(result.deviationMessage);

    // Update form quality & excursion ROM
    if (result.deviationDetected) {
      setFormQuality((prev) => Math.max(68, prev - 2));
    } else {
      setFormQuality((prev) => Math.min(98, prev + 1));
    }
    const simExcursion = Math.abs(result.filteredAngle - exercise.startAngle);
    if (simExcursion > peakRomRef.current) {
      peakRomRef.current = simExcursion;
      setCurrentRom(simExcursion);
    }

    // Append to Raw vs EMA signal buffer
    frameCountRef.current += 1;
    const newPoint: SignalDataPoint = {
      frame: frameCountRef.current,
      raw: result.rawAngle,
      filtered: result.filteredAngle,
      target: exercise.targetAngle,
    };
    fullAngleSeriesRef.current.push(newPoint);
    if (fullAngleSeriesRef.current.length > 600) {
      fullAngleSeriesRef.current.shift();
    }
    setSignalBuffer((prev) => {
      const updated = [...prev, newPoint];
      return updated.length > 30 ? updated.slice(updated.length - 30) : updated;
    });
  }, [cycleProgress, cycleDirection, selectedExerciseId, simulateDeviation, exercise.targetAngle, isLiveVisionActive, isWebcamActive]);

  const effectiveTargetAngle =
    selectedExerciseId === 'shoulder_raise' && shoulderProgression
      ? shoulderProgression.activeStep === 2
        ? shoulderStageConfig.step2Max
        : shoulderStageConfig.step1Max
      : exercise.targetAngle;

  // Determine whether current angle is in target zone
  const isTargetReached =
    selectedExerciseId === 'shoulder_raise' && shoulderProgression
      ? shoulderProgression.stepTargetReached
      : exercise.direction === 'increasing'
      ? currentFilteredAngle >= exercise.targetAngle - exercise.tolerance
      : currentFilteredAngle <= exercise.targetAngle + exercise.tolerance;

  const [isSavingReport, setIsSavingReport] = useState<boolean>(false);

  // Save live webcam session summary to SQLite backend (synthetic demo sessions are never saved as clinical records)
  const handleCompleteAndSave = async (stoppedForPain = false) => {
    if (isSavingReport) return;
    setIsSavingReport(true);
    const isLiveMode = isWebcamActive || hadLiveWebcamTelemetryRef.current;
    const finalRom = Number(Math.max(peakRomRef.current, currentRom).toFixed(1));
    const samples = formQualitySamplesRef.current;
    const finalFormQuality =
      samples.length > 0
        ? Math.round(samples.reduce((sum, val) => sum + val, 0) / samples.length)
        : formQuality;
    const finalSeries =
      fullAngleSeriesRef.current.length > 0 ? [...fullAngleSeriesRef.current] : signalBuffer;

    const totalRepsForSession = Math.max(totalRepsRef.current, reps);
    let savedReportId: number | undefined;
    let saveFailed = false;
    if (isLiveMode) {
      try {
        const res = await mmxApi.saveReport({
          exercise: selectedExerciseId,
          joint: `${selectedSide}_${exercise.jointName.toLowerCase().replace(/\s+/g, '_')}`,
          start_time: sessionStartTimeRef.current,
          end_time: new Date().toISOString(),
          duration_seconds: elapsedSeconds,
          repetitions: totalRepsForSession,
          rom: finalRom,
          target_reached: isTargetReached || totalRepsForSession > 0,
          feedback: stoppedForPain
            ? 'Session halted early due to patient pain/discomfort'
            : deviationMessage || `Form Quality ${finalFormQuality}%`,
          session_source: 'live_webcam',
          idempotency_key: idempotencyKeyRef.current,
          patient_id: patientId,
          stopped_for_pain: stoppedForPain,
        });
        savedReportId = res.id;
      } catch (err) {
        saveFailed = true;
        console.warn('Backend report save failed:', err);
      }
    }

    setIsSavingReport(false);
    onEndSession?.({
      exerciseId: selectedExerciseId,
      side: selectedSide,
      reps: totalRepsForSession,
      peakRom: finalRom,
      durationSeconds: elapsedSeconds,
      formQuality: finalFormQuality,
      targetReached: isTargetReached || totalRepsForSession > 0,
      savedReportId,
      saveFailed,
      stoppedForPain,
      isDemo: !isLiveMode,
      sessionSource: isLiveMode ? 'live_webcam' : 'synthetic_demo',
      angleSeries: finalSeries,
    });
  };

  // Advance manually to the next set
  const handleNextSet = () => {
    if (currentSet >= totalSets) return;
    const nextSet = currentSet + 1;
    setRepOffsetRef.current = lastTelemetryRepCountRef.current;
    setCurrentSet(nextSet);
    setReps(0);
    setCycleProgress(0);
    setCycleDirection('forward');
    prevTargetReachedRef.current = false;
    speakCue(`Moving to set ${nextSet} of ${totalSets}`);
  };

  // Reset all live session counters cleanly
  const resetSessionMetrics = () => {
    setReps(0);
    setCurrentSet(1);
    setRepOffsetRef.current = 0;
    lastTelemetryRepCountRef.current = 0;
    totalRepsRef.current = 0;
    setElapsedSeconds(0);
    setCurrentRom(0);
    setCycleProgress(0);
    peakRomRef.current = 0;
    fullAngleSeriesRef.current = [];
    formQualitySamplesRef.current = [];
    hadLiveWebcamTelemetryRef.current = false;
    idempotencyKeyRef.current =
      typeof crypto !== 'undefined' && typeof crypto.randomUUID === 'function'
        ? crypto.randomUUID()
        : `mmx-${Date.now()}-${Math.random().toString(36).slice(2, 10)}`;
    frameCountRef.current = 0;
    setSignalBuffer([]);
    sessionStartTimeRef.current = new Date().toISOString();
    prevTargetReachedRef.current = false;
  };

  const handleWebcamToggle = (active: boolean) => {
    setIsWebcamActive(active);
    if (active) {
      resetSessionMetrics();
      setResetSignal((s) => s + 1);
    }
  };

  // Exercise change handler
  const handleSelectExercise = (id: string) => {
    const nextEx = SIX_CORE_EXERCISES[id];
    setSelectedExerciseId(id);
    setSelectedSide(nextEx?.side ?? 'right');
    setBackendSessionId(null);
    setIsLiveVisionActive(false);
    setCycleDirection('forward');
    resetSessionMetrics();
    setResetSignal((s) => s + 1);
  };

  return (
    <div className="min-h-screen bg-[#0E1113] text-[#F0F2EE] font-body flex flex-col justify-between selection:bg-[#C6F432] selection:text-black">
      {/* Precision Top Instrumentation Bar */}
      <header className="h-14 px-4 sm:px-6 bg-[#0E1113] border-b border-white/10 flex items-center justify-between z-40 select-none">
        {/* Brand & Mode Identification */}
        <div className="flex items-center gap-3">
          <div className="flex items-center gap-2">
            <span className="w-2.5 h-2.5 rounded-full bg-[#C6F432] animate-pulse" />
            <span className="font-heading font-extrabold text-lg tracking-tight text-white">MMX</span>
            <span className="text-[10px] font-mono px-1.5 py-0.5 rounded-[2px] bg-white/5 border border-white/10 text-[#7E858B] uppercase">
              KINEMATICS LAB v1.0
            </span>
          </div>

          <div className="h-4 w-[1px] bg-white/10 hidden sm:block" />

          {/* Protocol dropdown selector */}
          <div className="relative group">
            <select
              value={selectedExerciseId}
              onChange={(e) => handleSelectExercise(e.target.value)}
              className="appearance-none bg-[#14181B] text-[#F0F2EE] font-mono text-xs font-semibold px-2.5 py-1.5 pr-7 rounded-[3px] border border-white/15 focus:outline-none focus:border-[#C6F432] cursor-pointer whitespace-nowrap min-w-[165px]"
            >
              {Object.values(SIX_CORE_EXERCISES).map((ex) => (
                <option key={ex.id} value={ex.id}>
                  {ex.name.toUpperCase()}
                </option>
              ))}
            </select>
            <ChevronDown className="w-3.5 h-3.5 text-[#7E858B] absolute right-2 top-2.5 pointer-events-none" />
          </div>

          {/* Side Selector (Left / Right / Bilateral) */}
          <div className="flex items-center bg-[#14181B] border border-white/15 rounded-[3px] p-0.5 font-mono text-[10px]">
            {(['left', 'right', ...(selectedExerciseId === 'squat' ? ['bilateral'] : [])] as ExerciseSide[]).map((s) => (
              <button
                key={s}
                onClick={() => {
                  setSelectedSide(s);
                  setReps(0);
                }}
                className={`px-2 py-1 rounded-[2px] uppercase transition-colors cursor-pointer ${
                  selectedSide === s
                    ? 'bg-[#C6F432] text-black font-bold'
                    : 'text-[#7E858B] hover:text-white'
                }`}
                title={`Track ${s} side`}
              >
                {s === 'bilateral' ? 'BOTH' : s}
              </button>
            ))}
          </div>

          {/* Backend Connection Indicator Badge */}
          {backendConnected ? (
            <span className="hidden sm:flex items-center gap-1.5 px-2 py-1 rounded-[3px] bg-emerald-950/70 border border-emerald-500/60 text-emerald-300 font-mono text-[10px] font-bold uppercase shadow-sm">
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse" />
              BACKEND 8000 LIVE
            </span>
          ) : (
            <span className="hidden sm:flex items-center gap-1.5 px-2 py-1 rounded-[3px] bg-amber-950/70 border border-amber-500/60 text-amber-300 font-mono text-[10px] uppercase">
              <span className="w-1.5 h-1.5 rounded-full bg-amber-400" />
              CLIENT STANDALONE
            </span>
          )}
        </div>

        {/* Clinical Disclaimer & Quick Actions */}
        <div className="flex items-center gap-3 font-mono text-xs">
          <div className="hidden lg:flex items-center gap-2 text-[#7E858B] text-[11px]">
            <span>MODEL: MediaPipe 3D Pose</span>
            <span>·</span>
            <span>FILTER: One Euro (minCutoff 1.0)</span>
          </div>

          <button
            onClick={() => setSimulateDeviation(!simulateDeviation)}
            className={`px-2 py-1 rounded-[3px] border text-[11px] font-mono uppercase transition-colors flex items-center gap-1.5 ${
              simulateDeviation
                ? 'bg-[#FF6B5B]/15 border-[#FF6B5B] text-[#FF6B5B] font-bold'
                : 'bg-white/5 border-white/10 text-[#7E858B] hover:text-white'
            }`}
            title="Toggle simulated compensatory deviation (tests Soft Coral error state)"
          >
            <AlertCircle className="w-3 h-3" />
            <span>{simulateDeviation ? 'VALGUS SIMULATED' : 'SIMULATE DEVIATION'}</span>
          </button>

          <button
            onClick={() => handleCompleteAndSave(false)}
            disabled={isSavingReport}
            className="px-3 py-1 rounded-[3px] bg-[#1A1E21] hover:bg-[#FF6B5B]/20 text-[#FF6B5B] border border-white/10 hover:border-[#FF6B5B]/40 font-mono text-xs font-semibold uppercase transition-colors flex items-center gap-1.5 cursor-pointer disabled:opacity-60"
          >
            <Square className="w-3 h-3 fill-[#FF6B5B]" />
            <span>{isSavingReport ? 'SAVING...' : 'END SESSION'}</span>
          </button>
        </div>
      </header>

      {/* Main Studio Work Area */}
      <main className="flex-1 max-w-[1720px] w-full mx-auto p-3 sm:p-4 lg:p-6 grid grid-cols-1 lg:grid-cols-12 gap-4 items-start">
        {/* Left Column (8 cols): Camera Feed with Skeleton Overlay + Arm's Length Telemetry HUD */}
        <div className="lg:col-span-8 flex flex-col gap-3">
          {/* Real-time Camera Viewport */}
          <CameraViewport
            landmarks={landmarks}
            activeJointId={activeJointId}
            proximalId={proximalId}
            distalId={distalId}
            currentAngle={currentFilteredAngle}
            targetAngle={effectiveTargetAngle}
            tolerance={exercise.tolerance}
            direction={exercise.direction}
            isTargetReached={isTargetReached}
            deviationDetected={deviationDetected}
            isPaused={isPaused}
            exerciseId={selectedExerciseId}
            exerciseSide={selectedSide}
            resetSignal={resetSignal}
            shoulderStageConfig={shoulderStageConfig}
            onShoulderStageConfigChange={setShoulderStageConfig}
            onLiveTelemetry={handleLiveTelemetry}
            isBackendConnected={backendConnected}
            backendLatencyMs={backendLatencyMs}
            backendFps={backendFps}
            isLiveTracking={isLiveVisionActive}
            framingGuidance={framingGuidance}
            poseDetected={poseDetected}
            onWebcamToggle={handleWebcamToggle}
          />

          {/* Arm's Length Telemetry HUD: Giant Numerals readable from 1-2 meters */}
          <TelemetryHUD
            currentAngle={currentFilteredAngle}
            targetAngle={effectiveTargetAngle}
            reps={reps}
            targetReps={
              selectedExerciseId === 'shoulder_raise'
                ? shoulderStageConfig.step1RepsGoal + shoulderStageConfig.step2RepsGoal
                : targetReps
            }
            currentSet={currentSet}
            totalSets={totalSets}
            isTargetReached={isTargetReached}
            deviationDetected={deviationDetected}
            deviationMessage={deviationMessage}
            formQuality={formQuality}
            elapsedSeconds={elapsedSeconds}
            voiceFeedbackEnabled={voiceEnabled}
            onToggleVoice={() => setVoiceEnabled(!voiceEnabled)}
            direction={exercise.direction}
          />
        </div>

        {/* Right Column (4 cols): Kinematic Gauges, Raw vs EMA Chart, and Session Controls */}
        <div className="lg:col-span-4 flex flex-col gap-3">
          {/* ROM Semicircle Gauge Card */}
          <ROMGauge
            currentAngle={currentFilteredAngle}
            startAngle={exercise.startAngle}
            targetAngle={effectiveTargetAngle}
            tolerance={exercise.tolerance}
            isTargetReached={isTargetReached}
            deviationDetected={deviationDetected}
            currentRom={currentRom}
          />

          {/* Raw vs EMA Signal Chart (Recharts real-time sparkline) */}
          <SignalChart
            data={signalBuffer}
            targetAngle={exercise.targetAngle}
            currentRaw={currentRawAngle}
            currentFiltered={currentFilteredAngle}
            alpha={exercise.emaAlpha}
          />

          {/* Protocol Clinical Specifications Panel */}
          <div className="p-3 bg-[#14181B] rounded-[4px] border border-white/10 font-mono text-xs select-none">
            <div className="flex items-center justify-between text-[#7E858B] text-[10px] pb-2 border-b border-white/5 uppercase">
              <span>PROTOCOL SPECIFICATION</span>
              <span className="text-[#C6F432]">ACTIVE</span>
            </div>

            <div className="py-2.5 space-y-2 text-[11px]">
              <div className="flex items-center justify-between">
                <span className="text-[#7E858B]">TARGET ANGLE:</span>
                <span className="font-bold text-[#C6F432]">
                  {exercise.targetAngle}° (±{exercise.tolerance}°)
                </span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-[#7E858B]">START / NEUTRAL:</span>
                <span className="text-white">{exercise.startAngle}°</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-[#7E858B]">ANATOMICAL PLANE:</span>
                <span className="text-white">{exercise.primaryPlane}</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-[#7E858B]">KEY LANDMARK CHAIN:</span>
                <span className="text-white text-[10px] truncate max-w-[190px]">
                  {exercise.proximalLandmark} → {exercise.jointLandmark}
                </span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-[#7E858B]">DIRECTION:</span>
                <span className="text-white uppercase">{exercise.direction}</span>
              </div>
            </div>

            <div className="pt-2 border-t border-white/5 text-[10px] text-[#7E858B] flex items-center justify-between">
              <span>COMPENSATION GUARDS:</span>
              <span className="text-white truncate max-w-[160px]">{exercise.compensatoryChecks[0]}</span>
            </div>
          </div>

          {/* Primary Session Control Deck */}
          <div className="p-3 bg-[#14181B] rounded-[4px] border border-white/10 flex flex-col gap-2">
            <div className="text-[10px] font-mono text-[#7E858B] uppercase tracking-wider mb-0.5">
              SESSION CONTROLS
            </div>

            <div className="grid grid-cols-2 gap-2">
              {/* Play / Pause Toggle */}
              <button
                onClick={() => setIsPaused(!isPaused)}
                className={`py-3 px-4 rounded-[4px] font-mono text-xs font-bold uppercase flex items-center justify-center gap-2 transition-colors ${
                  isPaused
                    ? 'bg-[#C6F432] text-black hover:bg-[#A6D220]'
                    : 'bg-[#1A1E21] hover:bg-[#22272B] text-white border border-white/10'
                }`}
              >
                {isPaused ? <Play className="w-4 h-4 fill-black" /> : <Pause className="w-4 h-4 fill-white" />}
                <span>{isPaused ? 'RESUME SESSION' : 'PAUSE SESSION'}</span>
              </button>

              {/* Reset Repetition Counter */}
              <button
                onClick={() => {
                  resetSessionMetrics();
                  setResetSignal((s) => s + 1);
                  if (backendSessionId) {
                    mmxApi.resetSession(backendSessionId).catch(() => {});
                  }
                  speakCue('Counter reset to zero');
                }}
                className="py-3 px-4 rounded-[4px] bg-[#1A1E21] hover:bg-[#22272B] text-[#7E858B] hover:text-white border border-white/10 font-mono text-xs font-semibold uppercase flex items-center justify-center gap-2 transition-colors"
                title="Reset session counter and timer"
              >
                <RotateCcw className="w-3.5 h-3.5" />
                <span>RESET REPS</span>
              </button>
            </div>

            {/* Move to Next Set */}
            <button
              onClick={handleNextSet}
              disabled={currentSet >= totalSets}
              className={`w-full py-2.5 rounded-[4px] font-mono text-xs font-bold uppercase transition-colors flex items-center justify-center gap-2 cursor-pointer disabled:opacity-40 disabled:cursor-not-allowed ${
                reps >=
                  (selectedExerciseId === 'shoulder_raise'
                    ? shoulderStageConfig.step1RepsGoal + shoulderStageConfig.step2RepsGoal
                    : targetReps) && currentSet < totalSets
                  ? 'bg-[#C6F432] text-black hover:bg-[#A6D220]'
                  : 'bg-[#1A1E21] hover:bg-[#22272B] text-[#C6F432] border border-[#C6F432]/30'
              }`}
              title="Advance to next set and reset current set reps"
            >
              <span>
                {currentSet >= totalSets
                  ? `FINAL SET (${currentSet} OF ${totalSets})`
                  : `NEXT SET (SET ${currentSet + 1} OF ${totalSets})`}
              </span>
            </button>

            {/* End & Save Protocol Action */}
            <button
              onClick={() => handleCompleteAndSave(false)}
              disabled={isSavingReport}
              className="w-full py-2.5 rounded-[4px] bg-white/5 hover:bg-white/10 text-[#F0F2EE] border border-white/10 font-mono text-xs font-bold uppercase transition-colors flex items-center justify-center gap-2 cursor-pointer disabled:opacity-60"
            >
              <CheckCircle className="w-4 h-4 text-[#C6F432]" />
              <span>{isSavingReport ? 'SAVING...' : 'COMPLETE & SAVE REPORT'}</span>
            </button>

            {/* Patient Safety: Immediate Pain / Discomfort Stop */}
            <button
              onClick={() => handleCompleteAndSave(true)}
              disabled={isSavingReport}
              className="w-full py-2 rounded-[4px] bg-[#FF6B5B]/10 hover:bg-[#FF6B5B]/20 text-[#FF6B5B] border border-[#FF6B5B]/30 font-mono text-[11px] font-semibold uppercase transition-colors flex items-center justify-center gap-1.5 cursor-pointer disabled:opacity-60"
            >
              <AlertCircle className="w-3.5 h-3.5" />
              <span>STOP — PAIN / DISCOMFORT</span>
            </button>
          </div>
        </div>
      </main>

      {/* Footer Instrument Status Ribbon */}
      <footer className="h-9 px-4 sm:px-6 bg-[#0E1113] border-t border-white/10 flex items-center justify-between text-[11px] font-mono text-[#7E858B] select-none">
        <div className="flex items-center gap-4">
          <span className="flex items-center gap-1 text-white">
            <span className="w-1.5 h-1.5 rounded-full bg-[#C6F432]" />
            MMX PYTHON BIOMECHANICS PIPELINE CONNECTED
          </span>
          <span className="hidden md:inline">EMA FILTER α=0.10</span>
          <span className="hidden md:inline">CONFIRMATION FRAMES: N=2</span>
        </div>
        <div className="flex items-center gap-4">
          <span className="hidden sm:inline">TELEMETRY PROTOTYPE · GONIOMETER VALIDATION PENDING</span>
          <span className="text-white font-semibold">MMX LAB</span>
        </div>
      </footer>
    </div>
  );
};
