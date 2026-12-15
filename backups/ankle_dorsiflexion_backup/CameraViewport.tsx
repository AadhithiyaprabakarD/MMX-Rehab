import React, { useRef, useEffect, useState } from 'react';
import { Camera, SwitchCamera, AlertTriangle, Eye, EyeOff, Info } from 'lucide-react';
import { SkeletonOverlay } from './SkeletonOverlay';
import { SkeletonCanvas, type SkeletonCanvasRef } from '../SkeletonCanvas';
import type { Landmark } from '../../mock/poseLandmarks';
import { BrowserPoseDetector } from '../../lib/pose/detector';
import { LandmarkStreamFilter, JointAngleFilter } from '../../lib/pose/oneEuroFilter';
import {
  calculate3DJointAngle,
  calculate2DVectorAngle,
  AnkleBaselineCalibrator,
  AnkleExcursionRepTracker,
  getExerciseConfig,
  RepetitionTracker,
  TwoStepShoulderTracker,
  DEFAULT_SHOULDER_STAGE_CONFIG,
} from '../../lib/pose/angles';
import { ExerciseBiofeedbackAnalyzer } from '../../lib/pose/biofeedback';
import { MeasurementQualityGate } from '../../lib/pose/measurementQuality';
import type {
  OneEuroParams,
  PosePipelineTelemetry,
  ExerciseSide,
  AnkleDiagnosticData,
  ShoulderStageConfig,
  ShoulderProgressionData,
} from '../../lib/pose/types';

interface CameraViewportProps {
  landmarks: Landmark[];
  activeJointId: number;
  proximalId: number;
  distalId: number;
  currentAngle: number;
  targetAngle: number;
  tolerance: number;
  direction?: 'increasing' | 'decreasing';
  isTargetReached: boolean;
  deviationDetected: boolean;
  isPaused: boolean;
  exerciseId?: string;
  exerciseSide?: ExerciseSide;
  resetSignal?: number;
  shoulderStageConfig?: ShoulderStageConfig;
  onShoulderStageConfigChange?: (cfg: ShoulderStageConfig) => void;
  onFrameCapture?: (blob: Blob) => Promise<void> | void;
  onLiveTelemetry?: (telemetry: PosePipelineTelemetry) => void;
  isBackendConnected?: boolean;
  backendLatencyMs?: number;
  backendFps?: number;
  isLiveTracking?: boolean;
  framingGuidance?: string | null;
  poseDetected?: boolean;
  onWebcamToggle?: (enabled: boolean) => void;
}

export const CameraViewport: React.FC<CameraViewportProps> = ({
  landmarks,
  activeJointId,
  proximalId,
  distalId,
  currentAngle,
  targetAngle,
  tolerance,
  direction,
  isTargetReached,
  deviationDetected,
  isPaused,
  exerciseId = 'shoulder_raise',
  exerciseSide,
  resetSignal = 0,
  shoulderStageConfig = DEFAULT_SHOULDER_STAGE_CONFIG,
  onShoulderStageConfigChange,
  onLiveTelemetry,
  isBackendConnected = false,
  backendLatencyMs = 28,
  backendFps = 30.0,
  isLiveTracking = false,
  framingGuidance = null,
  onWebcamToggle,
}) => {
  const containerRef = useRef<HTMLDivElement>(null);
  const videoRef = useRef<HTMLVideoElement>(null);
  const skeletonCanvasRef = useRef<SkeletonCanvasRef>(null);

  // Mutable pipeline refs (zero React re-render per frame)
  const detectorRef = useRef<BrowserPoseDetector | null>(null);
  const imageFilterRef = useRef<LandmarkStreamFilter>(new LandmarkStreamFilter({ minCutoff: 1.2, beta: 8.0, dCutoff: 1.0 }));
  const worldFilterRef = useRef<LandmarkStreamFilter>(new LandmarkStreamFilter({ minCutoff: 1.2, beta: 8.0, dCutoff: 1.0 }));
  const angleFilterRef = useRef<JointAngleFilter>(new JointAngleFilter(0.35));
  const ankleAngleBFilterRef = useRef<JointAngleFilter>(new JointAngleFilter(0.35));
  const repTrackerRef = useRef<RepetitionTracker>(new RepetitionTracker(getExerciseConfig(exerciseId, exerciseSide)));
  const ankleRepTrackerRef = useRef<AnkleExcursionRepTracker>(new AnkleExcursionRepTracker());
  const shoulderTrackerRef = useRef<TwoStepShoulderTracker>(new TwoStepShoulderTracker(shoulderStageConfig));
  const ankleCalibratorRef = useRef<AnkleBaselineCalibrator>(new AnkleBaselineCalibrator(10));
  const biofeedbackRef = useRef<ExerciseBiofeedbackAnalyzer>(new ExerciseBiofeedbackAnalyzer());
  const qualityGateRef = useRef<MeasurementQualityGate>(new MeasurementQualityGate(3, 2000));
  const isDetectingRef = useRef<boolean>(false);
  const lastValidAngleRef = useRef<number | null>(null);
  const lastValidRawAngleRef = useRef<number | null>(null);
  const lastValidRepStateRef = useRef<{
    reps: number;
    rom: number;
    peakRom: number;
    state: 'idle' | 'inflection' | 'target_reached';
    isTargetReached: boolean;
    shoulderProgression?: ShoulderProgressionData;
  } | null>(null);
  const prevAnklePosRef = useRef<{ x: number; y: number } | null>(null);
  const fpsCounterRef = useRef<{ frames: number; lastTime: number; fps: number }>({ frames: 0, lastTime: performance.now(), fps: 30 });
  const lastUiEmitRef = useRef<number>(0);

  const onLiveTelemetryRef = useRef(onLiveTelemetry);
  useEffect(() => {
    onLiveTelemetryRef.current = onLiveTelemetry;
  });

  const exerciseIdRef = useRef(exerciseId);
  const exerciseSideRef = useRef<ExerciseSide | undefined>(exerciseSide);
  useEffect(() => {
    shoulderTrackerRef.current.setConfig(shoulderStageConfig);
  }, [shoulderStageConfig]);

  useEffect(() => {
    exerciseIdRef.current = exerciseId;
    exerciseSideRef.current = exerciseSide;
    const cfg = getExerciseConfig(exerciseId, exerciseSide);
    repTrackerRef.current.setConfig(cfg);
    shoulderTrackerRef.current.reset();
    angleFilterRef.current.reset();
    ankleAngleBFilterRef.current.reset();
    ankleCalibratorRef.current.reset();
    ankleRepTrackerRef.current.reset();
    biofeedbackRef.current.reset();
    qualityGateRef.current.reset();
    lastValidAngleRef.current = null;
    lastValidRawAngleRef.current = null;
    lastValidRepStateRef.current = null;
    prevAnklePosRef.current = null;
  }, [exerciseId, exerciseSide]);

  useEffect(() => {
    if (resetSignal > 0) {
      repTrackerRef.current.reset();
      shoulderTrackerRef.current.reset();
      ankleRepTrackerRef.current.reset();
      ankleAngleBFilterRef.current.reset();
      biofeedbackRef.current.reset();
      qualityGateRef.current.reset();
      lastValidAngleRef.current = null;
      lastValidRawAngleRef.current = null;
      lastValidRepStateRef.current = null;
    }
  }, [resetSignal]);

  const [dimensions, setDimensions] = useState({ width: 640, height: 480 });
  const [useRealCamera, setUseRealCamera] = useState(false);
  const [cameraError, setCameraError] = useState<string | null>(null);
  const [showSkeleton, setShowSkeleton] = useState(true);
  const showSkeletonRef = useRef(showSkeleton);
  useEffect(() => {
    showSkeletonRef.current = showSkeleton;
  }, [showSkeleton]);
  const [facingMode, setFacingMode] = useState<'user' | 'environment'>('user');
  const [streamResolution, setStreamResolution] = useState<{ width: number; height: number } | null>(null);
  const [detectorReady, setDetectorReady] = useState(false);
  const [liveConfidence, setLiveConfidence] = useState<number>(0);
  const [liveQualityState, setLiveQualityState] = useState<string>('TRACKING_UNAVAILABLE');
  const [filterParams, setFilterParams] = useState<OneEuroParams>({
    minCutoff: 1.2,
    beta: 8.0,
    dCutoff: 1.0,
  });

  // Update One Euro filter parameters live from tuning sliders
  const handleFilterParamsChange = (next: OneEuroParams) => {
    setFilterParams(next);
    imageFilterRef.current.updateParams(next);
    worldFilterRef.current.updateParams(next);
  };

  // Track viewport container dimensions responsively via ResizeObserver
  useEffect(() => {
    const el = containerRef.current;
    if (!el) return;

    const updateSize = () => {
      setDimensions({
        width: el.clientWidth,
        height: el.clientHeight,
      });
    };

    updateSize();
    const observer = new ResizeObserver(updateSize);
    observer.observe(el);
    window.addEventListener('resize', updateSize);
    return () => {
      observer.disconnect();
      window.removeEventListener('resize', updateSize);
    };
  }, []);

  // Initialize in-browser MediaPipe Pose Landmarker when webcam is enabled
  useEffect(() => {
    if (!useRealCamera) return;
    let active = true;

    const initDetector = async () => {
      if (!detectorRef.current) {
        detectorRef.current = new BrowserPoseDetector();
      }
      if (!detectorRef.current.isReady()) {
        await detectorRef.current.initialize('lite');
      }
      if (active) {
        setDetectorReady(true);
      }
    };

    initDetector().catch((err) => {
      console.error('[MMX Pose] Failed to initialize browser detector:', err);
      if (active) {
        setCameraError('Failed to load in-browser MediaPipe Pose Landmarker.');
      }
    });

    return () => {
      active = false;
      if (detectorRef.current) {
        detectorRef.current.close();
        detectorRef.current = null;
        setDetectorReady(false);
      }
    };
  }, [useRealCamera]);

  // Reset filter & quality gate on browser tab backgrounding to prevent dt spikes
  useEffect(() => {
    const handleVisibilityChange = () => {
      if (document.hidden) {
        imageFilterRef.current.reset();
        worldFilterRef.current.reset();
        angleFilterRef.current.reset();
        qualityGateRef.current.reset();
      }
    };
    document.addEventListener('visibilitychange', handleVisibilityChange);
    return () => document.removeEventListener('visibilitychange', handleVisibilityChange);
  }, []);

  // Handle actual camera feed (640x480 @ 30-60 FPS)
  useEffect(() => {
    let stream: MediaStream | null = null;

    if (useRealCamera) {
      setCameraError(null);
      navigator.mediaDevices
        ?.getUserMedia({
          video: {
            facingMode,
            width: { ideal: 1280 },
            height: { ideal: 720 },
            frameRate: { ideal: 60, min: 30 },
          },
          audio: false,
        })
        .then((s) => {
          stream = s;
          if (videoRef.current) {
            videoRef.current.srcObject = s;
            videoRef.current.play().catch((playErr) => console.warn('Video play interrupted:', playErr));
          }
        })
        .catch((err) => {
          console.warn('Camera access denied or unavailable:', err);
          let message = 'Webcam not found. Running mathematical simulation model.';
          if (err.name === 'NotAllowedError' || err.name === 'PermissionDeniedError') {
            message = 'Camera permission denied. Allow camera access in your browser to enable live AI pose tracking.';
          } else if (err.name === 'NotReadableError' || err.name === 'TrackStartError') {
            message = 'Camera is already in use by another application. Please close other camera apps and retry.';
          } else if (err.name === 'NotFoundError' || err.name === 'DevicesNotFoundError') {
            message = 'No video capture hardware detected. Using kinematic simulation model.';
          }
          setCameraError(message);
          setUseRealCamera(false);
        });
    } else {
      if (videoRef.current) {
        videoRef.current.srcObject = null;
      }
      setStreamResolution(null);
      imageFilterRef.current.reset();
      worldFilterRef.current.reset();
      angleFilterRef.current.reset();
      skeletonCanvasRef.current?.clear();
    }

    return () => {
      if (stream) {
        stream.getTracks().forEach((t) => t.stop());
      }
    };
  }, [useRealCamera, facingMode]);

  // Zero-allocation real-time pose loop using requestVideoFrameCallback (fallback: requestAnimationFrame)
  useEffect(() => {
    if (!useRealCamera || isPaused || !detectorReady) return;

    const video = videoRef.current;
    if (!video) return;

    let cancelled = false;
    let rafId: number | null = null;
    let vfcId: number | null = null;
    const hasRVFC = 'requestVideoFrameCallback' in HTMLVideoElement.prototype;

    const processVideoFrame = () => {
      if (cancelled) return;

      const scheduleNext = () => {
        if (cancelled) return;
        if (hasRVFC) {
          vfcId = (video as any).requestVideoFrameCallback(processVideoFrame);
        } else {
          rafId = requestAnimationFrame(processVideoFrame);
        }
      };

      // Skip frame if previous inference is still running (never queue frames)
      if (isDetectingRef.current || !detectorRef.current?.isReady() || video.readyState < 2) {
        scheduleNext();
        return;
      }

      isDetectingRef.current = true;
      const captureStart = performance.now();

      try {
        // 1. Run MediaPipe Pose Landmarker in VIDEO mode
        const inferStart = performance.now();
        const poseResult = detectorRef.current.detectFrame(video, inferStart);
        const inferEnd = performance.now();
        const inferenceMs = inferEnd - inferStart;

        // Update camera FPS measurement
        fpsCounterRef.current.frames += 1;
        const fpsElapsed = inferEnd - fpsCounterRef.current.lastTime;
        if (fpsElapsed >= 500) {
          fpsCounterRef.current.fps = (fpsCounterRef.current.frames * 1000) / fpsElapsed;
          fpsCounterRef.current.frames = 0;
          fpsCounterRef.current.lastTime = inferEnd;
        }

        if (poseResult) {
          const filterStart = performance.now();
          const cfg = getExerciseConfig(exerciseIdRef.current, exerciseSideRef.current);
          const [idxA, idxB, idxC] = cfg.worldTriplet;
          const requiredVis = cfg.id === 'ankle_dorsiflexion' ? 0.15 : 0.35;

          // 2. Apply One Euro Filter per landmark per axis (x, y, z)
          const filteredImage = imageFilterRef.current.filterLandmarks(poseResult.imageLandmarks, inferEnd, 0.65, requiredVis);
          const filteredWorld = worldFilterRef.current.filterLandmarks(poseResult.worldLandmarks, inferEnd, 0.65, requiredVis);

          // 3. Check visibility of active joint triplet
          // For seated shoulder_raise, if hip (24/23) is occluded below the desk,
          // synthesize a vertical gravity reference directly below the shoulder so abduction tracks smoothly.
          let lmA = filteredWorld[idxA];
          const lmB = filteredWorld[idxB];
          const lmC = filteredWorld[idxC];

          let effectiveVisA = lmA?.visibility ?? 0;
          if (
            cfg.id === 'shoulder_raise' &&
            lmB &&
            (lmB.visibility ?? 0) >= 0.45 &&
            effectiveVisA < 0.45
          ) {
            lmA = { x: lmB.x, y: lmB.y + 0.5, z: lmB.z, visibility: lmB.visibility };
            effectiveVisA = lmB.visibility;
          }

          const minVis = Math.min(effectiveVisA, lmB?.visibility ?? 0, lmC?.visibility ?? 0);

          let rawAngle: number | null = null;
          let isLandmarkReliable = false;
          let invalidReason: string | undefined;
          let ankleDiagnostic: AnkleDiagnosticData | undefined;

          if (cfg.id === 'ankle_dorsiflexion') {
            // Ankle dorsiflexion: evaluate all 4 landmarks (Knee, Ankle, Heel, Foot Index)
            const heelIdx = cfg.side === 'left' ? 29 : 30;
            const oppKneeIdx = cfg.side === 'left' ? 26 : 25;
            const oppAnkleIdx = cfg.side === 'left' ? 28 : 27;
            const oppToeIdx = cfg.side === 'left' ? 32 : 31;
            const imgK = filteredImage[idxA];
            const imgA = filteredImage[idxB];
            const imgH = filteredImage[heelIdx];
            const imgT = filteredImage[idxC];
            const imgOppK = filteredImage[oppKneeIdx];
            const imgOppA = filteredImage[oppAnkleIdx];
            const imgOppT = filteredImage[oppToeIdx];

            const visKnee = imgK?.visibility ?? 0;
            const visAnkle = imgA?.visibility ?? 0;
            const visHeel = imgH?.visibility ?? 0;
            const visToe = imgT?.visibility ?? 0;
            const minConfidence = Math.min(visKnee, visAnkle, visHeel, visToe);
            const coreAnkleConf = Math.min(visKnee, visAnkle, visToe);
            const oppAnkleConf = Math.min(
              imgOppK?.visibility ?? 0,
              imgOppA?.visibility ?? 0,
              imgOppT?.visibility ?? 0
            );

            // Detect edge-clipping only when ankle/toe actually hits the very frame border
            const isEdgeClipped = Boolean(
              imgA && imgT &&
              (imgA.y > 0.985 || imgT.y > 0.985 || imgA.x < 0.015 || imgA.x > 0.985 || imgT.x < 0.015 || imgT.x > 0.985)
            );

            // Anti-swap guard: detect if MediaPipe swapped Left/Right leg IDs in single-leg side profile
            let isIdSwapped = false;
            if (imgA && prevAnklePosRef.current) {
              const jumpDist = Math.hypot(imgA.x - prevAnklePosRef.current.x, imgA.y - prevAnklePosRef.current.y);
              const oppDist = imgOppA
                ? Math.hypot(imgOppA.x - prevAnklePosRef.current.x, imgOppA.y - prevAnklePosRef.current.y)
                : 999;
              if (jumpDist > 0.12 && oppDist < 0.06) {
                isIdSwapped = true;
              }
            }
            if (imgA && !isIdSwapped && coreAnkleConf >= 0.15) {
              prevAnklePosRef.current = { x: imgA.x, y: imgA.y };
            }

            const isReliable = Boolean(imgK && imgA && imgT && coreAnkleConf >= 0.15 && !isIdSwapped && !isEdgeClipped);
            const trackingStatus: AnkleDiagnosticData['trackingStatus'] = isIdSwapped
              ? 'ID_SWAP_HELD'
              : isEdgeClipped
              ? 'EDGE_CLIP'
              : isReliable
              ? 'RELIABLE'
              : 'LOW_CONF';

            const vW = video.videoWidth || 1280;
            const vH = video.videoHeight || 720;

            let rawAngleA = 0;
            let rawAngleB = 0;
            let angleB = 0;
            let diagAngleA = lastValidAngleRef.current ?? 0;

            if (isReliable && imgK && imgA && imgT) {
              const svx = (imgK.x - imgA.x) * vW;
              const svy = (imgK.y - imgA.y) * vH;

              // Method A (Primary): Shank vs Ankle->FootIndex (measurably lower variance & delta)
              rawAngleA = calculate2DVectorAngle(svx, svy, (imgT.x - imgA.x) * vW, (imgT.y - imgA.y) * vH);
              rawAngle = rawAngleA;
              diagAngleA = rawAngleA;
              isLandmarkReliable = true;

              // Method B (Comparison): Shank vs Heel->FootIndex (now smoothed with JointAngleFilter)
              if (imgH && visHeel >= 0.25) {
                rawAngleB = calculate2DVectorAngle(svx, svy, (imgT.x - imgH.x) * vW, (imgT.y - imgH.y) * vH);
                angleB = ankleAngleBFilterRef.current.process(rawAngleB, inferEnd).display;
              }
            } else {
              const selectedSideLabel = cfg.side === 'left' ? 'LEFT' : 'RIGHT';
              const oppSideLabel = cfg.side === 'left' ? 'RIGHT' : 'LEFT';
              invalidReason =
                trackingStatus === 'LOW_CONF' && oppAnkleConf >= 0.20
                  ? `${selectedSideLabel} ankle occluded (${oppSideLabel} foot detected — switch to ${oppSideLabel})`
                  : `Ankle tracking ${trackingStatus}`;
            }

            ankleDiagnostic = {
              angleA: diagAngleA,
              rawAngleA: Math.round(rawAngleA * 10) / 10,
              angleB: Math.round(angleB * 10) / 10,
              rawAngleB: Math.round(rawAngleB * 10) / 10,
              neutralBaseline: null,
              excursion: null,
              calibrationProgress: 0,
              visKnee,
              visAnkle,
              visHeel,
              visToe,
              minConfidence,
              isReliable,
              trackingStatus,
            };
          } else if (lmA && lmB && lmC && minVis >= requiredVis) {
            if (cfg.id === 'elbow_flexion') {
              // Use aspect-corrected 2D image coordinates for elbow_flexion so MediaPipe
              // worldLandmarks z-depth noise does not prematurely pull the angle to 90° before perpendicular.
              const imgA = filteredImage[idxA];
              const imgB = filteredImage[idxB];
              const imgC = filteredImage[idxC];
              const vW = video.videoWidth || 1280;
              const vH = video.videoHeight || 720;
              if (imgA && imgB && imgC) {
                rawAngle = calculate2DVectorAngle(
                  (imgA.x - imgB.x) * vW,
                  (imgA.y - imgB.y) * vH,
                  (imgC.x - imgB.x) * vW,
                  (imgC.y - imgB.y) * vH
                );
                isLandmarkReliable = true;
              } else {
                invalidReason = 'Missing 2D elbow landmarks';
              }
            } else if (cfg.id === 'shoulder_raise') {
              // Dampen MediaPipe worldLandmarks z-depth noise (0.3x) so upright overhead
              // elevation reaches true 170°-180° instead of sagging to 150°-160°,
              // while preserving 0°-20° rest and 90° horizontal angles.
              rawAngle = calculate3DJointAngle(
                { ...lmA, z: lmA.z * 0.3 },
                { ...lmB, z: lmB.z * 0.3 },
                { ...lmC, z: lmC.z * 0.3 }
              );
              isLandmarkReliable = true;
            } else if (cfg.id === 'squat' && cfg.side === 'bilateral') {
              // Bilateral squat: measure both right [24, 26, 28] and left [23, 25, 27] knees
              const lA = filteredWorld[23];
              const lB = filteredWorld[25];
              const lC = filteredWorld[27];
              const leftMinVis = Math.min(lA?.visibility ?? 0, lB?.visibility ?? 0, lC?.visibility ?? 0);
              const rightAngle = calculate3DJointAngle(lmA, lmB, lmC);
              if (lA && lB && lC && leftMinVis >= requiredVis) {
                const leftAngle = calculate3DJointAngle(lA, lB, lC);
                rawAngle = (rightAngle + leftAngle) / 2;
              } else {
                rawAngle = rightAngle;
              }
              isLandmarkReliable = true;
            } else {
              rawAngle = calculate3DJointAngle(lmA, lmB, lmC);
              isLandmarkReliable = true;
            }
          } else {
            invalidReason = `Low landmark visibility (${minVis.toFixed(2)} < ${requiredVis})`;
          }

          // 4. Evaluate explicit measurement-quality state machine (never feed invalid/0° data into filter or rep tracker)
          const qualityDecision = qualityGateRef.current.evaluate(
            { isPosePresent: true, isLandmarkReliable, rawAngle, reason: invalidReason },
            inferEnd
          );

          if (qualityDecision.shouldResetFilter) {
            angleFilterRef.current.reset();
          }

          if (qualityDecision.shouldResetRepetitionState) {
            repTrackerRef.current.reset();
            shoulderTrackerRef.current.reset();
            ankleRepTrackerRef.current.reset();
            lastValidRepStateRef.current = null;
          }

          let displayAngle = lastValidAngleRef.current ?? 0;
          let reportedRawAngle = lastValidRawAngleRef.current ?? 0;

          if (qualityDecision.shouldFeedFilter && rawAngle !== null) {
            const smoothedAngle = angleFilterRef.current.process(rawAngle, inferEnd);
            if (qualityDecision.isMeasurementValid) {
              displayAngle = smoothedAngle.display;
              reportedRawAngle = Math.round(rawAngle * 10) / 10;
              lastValidAngleRef.current = displayAngle;
              lastValidRawAngleRef.current = reportedRawAngle;
              if (ankleDiagnostic) {
                ankleDiagnostic.angleA = displayAngle;
                const cal = ankleCalibratorRef.current.update(displayAngle, true);
                ankleDiagnostic.neutralBaseline = cal.baseline;
                ankleDiagnostic.excursion = cal.excursion;
                ankleDiagnostic.calibrationProgress = cal.progress;
              }
            }
          }

          let repState = lastValidRepStateRef.current ?? {
            reps: 0,
            rom: 0,
            peakRom: 0,
            state: 'idle' as const,
            isTargetReached: false,
            shoulderProgression: undefined,
          };

          if (qualityDecision.isMeasurementValid && qualityDecision.shouldUpdateRepTracker) {
            const shoulderProgResult =
              cfg.id === 'shoulder_raise'
                ? shoulderTrackerRef.current.update(displayAngle, inferEnd)
                : null;
            const ankleExcursionResult =
              cfg.id === 'ankle_dorsiflexion' && ankleDiagnostic
                ? ankleRepTrackerRef.current.update(ankleDiagnostic.excursion, inferEnd)
                : null;
            const tracked =
              shoulderProgResult ??
              ankleExcursionResult ??
              repTrackerRef.current.update(displayAngle, inferEnd);
            repState = {
              reps: tracked.reps,
              rom: tracked.rom,
              peakRom: tracked.peakRom,
              state: tracked.state,
              isTargetReached: tracked.isTargetReached,
              shoulderProgression: shoulderProgResult?.progression,
            };
            lastValidRepStateRef.current = repState;
          }

          const biofeedback = qualityDecision.isMeasurementValid
            ? biofeedbackRef.current.analyze(filteredImage, cfg, displayAngle, inferEnd)
            : { deviationDetected: false, deviationMessage: undefined, formQuality: undefined };
          const filterEnd = performance.now();

          const telemetry: PosePipelineTelemetry = {
            cameraFps: fpsCounterRef.current.fps,
            inferenceMs,
            filterAngleMs: filterEnd - filterStart,
            totalLatencyMs: performance.now() - captureStart,
            currentAngle: displayAngle,
            rawAngle: reportedRawAngle,
            repCount: repState.reps,
            currentRom: repState.rom,
            peakRom: repState.peakRom,
            state: repState.state,
            isTargetReached: repState.isTargetReached,
            deviationDetected: biofeedback.deviationDetected,
            deviationMessage: biofeedback.deviationMessage,
            formQuality: biofeedback.formQuality,
            activeConfidence: ankleDiagnostic ? Math.min(ankleDiagnostic.visKnee, ankleDiagnostic.visAnkle, ankleDiagnostic.visToe) : minVis,
            isPosePresent: true,
            measurementState: qualityDecision.state,
            isMeasurementValid: qualityDecision.isMeasurementValid,
            isAngleStale: !qualityDecision.isMeasurementValid && lastValidAngleRef.current !== null,
            invalidReason: qualityDecision.invalidReason,
            repetitionResetDueToLoss: qualityDecision.shouldResetRepetitionState,
            ankleDiagnostic,
            shoulderProgression: repState.shoulderProgression,
          };

          // 5. Render skeleton & angle arc directly onto HTML5 Canvas (0 React re-renders!)
          if (showSkeletonRef.current) {
            skeletonCanvasRef.current?.renderFrame(filteredImage, telemetry, cfg);
          } else {
            skeletonCanvasRef.current?.clear();
          }

          // 6. Emit slow-changing telemetry to React UI at ~9 Hz (every 110ms)
          if (inferEnd - lastUiEmitRef.current >= 110) {
            lastUiEmitRef.current = inferEnd;
            setLiveConfidence(telemetry.activeConfidence);
            setLiveQualityState(telemetry.measurementState);
            onLiveTelemetryRef.current?.(telemetry);
          }
        } else {
          skeletonCanvasRef.current?.clear();
          const noPoseDecision = qualityGateRef.current.evaluate(
            { isPosePresent: false, isLandmarkReliable: false, rawAngle: null, reason: 'No pose detected' },
            inferEnd
          );
          if (noPoseDecision.shouldResetRepetitionState) {
            repTrackerRef.current.reset();
            shoulderTrackerRef.current.reset();
            lastValidRepStateRef.current = null;
          }
          if (inferEnd - lastUiEmitRef.current >= 200) {
            lastUiEmitRef.current = inferEnd;
            setLiveConfidence(0);
            setLiveQualityState(noPoseDecision.state);
            const heldRep = lastValidRepStateRef.current;
            onLiveTelemetryRef.current?.({
              cameraFps: fpsCounterRef.current.fps,
              inferenceMs,
              filterAngleMs: 0,
              totalLatencyMs: performance.now() - captureStart,
              currentAngle: lastValidAngleRef.current ?? 0,
              rawAngle: lastValidRawAngleRef.current ?? 0,
              repCount: heldRep?.reps ?? 0,
              currentRom: heldRep?.rom ?? 0,
              peakRom: heldRep?.peakRom ?? 0,
              state: heldRep?.state ?? 'idle',
              isTargetReached: false,
              deviationDetected: false,
              activeConfidence: 0,
              isPosePresent: false,
              measurementState: noPoseDecision.state,
              isMeasurementValid: false,
              isAngleStale: lastValidAngleRef.current !== null,
              invalidReason: noPoseDecision.invalidReason,
              repetitionResetDueToLoss: noPoseDecision.shouldResetRepetitionState,
            });
          }
        }
      } finally {
        isDetectingRef.current = false;
      }

      scheduleNext();
    };

    if (hasRVFC) {
      vfcId = (video as any).requestVideoFrameCallback(processVideoFrame);
    } else {
      rafId = requestAnimationFrame(processVideoFrame);
    }

    return () => {
      cancelled = true;
      if (hasRVFC && vfcId !== null && (video as any).cancelVideoFrameCallback) {
        (video as any).cancelVideoFrameCallback(vfcId);
      }
      if (rafId !== null) {
        cancelAnimationFrame(rafId);
      }
      isDetectingRef.current = false;
    };
  }, [useRealCamera, isPaused, detectorReady]);

  return (
    <div
      ref={containerRef}
      className="relative w-full aspect-video min-h-[360px] max-h-[580px] bg-[#0A0D0E] rounded-lg border border-white/10 overflow-hidden flex items-center justify-center select-none shadow-xl"
    >
      {/* Corner Precision Ticks */}
      <span className="absolute top-2 left-2 text-[#7E858B] font-mono text-xs z-30 opacity-60">+</span>
      <span className="absolute top-2 right-2 text-[#7E858B] font-mono text-xs z-30 opacity-60">+</span>
      <span className="absolute bottom-2 left-2 text-[#7E858B] font-mono text-xs z-30 opacity-60">+</span>
      <span className="absolute bottom-2 right-2 text-[#7E858B] font-mono text-xs z-30 opacity-60">+</span>

      {/* Blueprint Grid Background in Viewport */}
      <div className="absolute inset-0 grid-graphite opacity-80 pointer-events-none" />

      {/* Top Left: DEMO MODE vs REAL CAMERA Clinical Tracking Identifier */}
      <div className="absolute top-3 left-3 z-30 flex flex-wrap items-center gap-2">
        {useRealCamera ? (
          <span className={`px-2.5 py-1 rounded-[3px] border font-mono text-[10px] font-bold tracking-wider uppercase flex items-center gap-1.5 shadow-sm ${
            detectorReady
              ? 'bg-emerald-950/80 border-emerald-500/80 text-emerald-300'
              : 'bg-blue-950/80 border-blue-500/80 text-blue-300'
          }`}>
            <span className={`w-2 h-2 rounded-full ${detectorReady ? 'bg-emerald-400 animate-pulse' : 'bg-blue-400'}`} />
            {detectorReady ? 'IN-BROWSER MEDIAPIPE ACTIVE' : 'INITIALIZING POSE ENGINE...'}
          </span>
        ) : (
          <span className="px-2.5 py-1 rounded-[3px] bg-amber-950/70 border border-amber-500/70 text-amber-300 font-mono text-[10px] font-bold tracking-wider uppercase flex items-center gap-1.5 shadow-sm">
            <span className="w-2 h-2 rounded-full bg-amber-400" />
            DEMO MODE (SYNTHETIC KINEMATICS)
          </span>
        )}

        <span className="hidden xl:flex px-2 py-1 rounded-[3px] bg-black/60 border border-white/10 text-[#7E858B] font-mono text-[10px] items-center gap-1">
          <Camera className="w-3 h-3 text-[#C6F432]" />
          {useRealCamera ? 'DEVICE WEBCAM (1280×720)' : 'MATHEMATICAL MODEL (30 FPS)'}
        </span>

        {isBackendConnected && (
          <span className="hidden 2xl:flex px-2 py-1 rounded-[3px] bg-[#C6F432]/10 border border-[#C6F432]/40 text-[#C6F432] font-mono text-[10px] font-semibold items-center gap-1">
            <span className="w-1.5 h-1.5 rounded-full bg-[#C6F432]" />
            FASTAPI SYNC
          </span>
        )}
      </div>

      {/* Top Right: Viewport Controls & Telemetry Stats */}
      <div className="absolute top-3 right-3 z-30 flex items-center gap-2">
        {/* Toggle Real Camera / Synthetic Stream */}
        <button
          onClick={() => {
            const next = !useRealCamera;
            setUseRealCamera(next);
            if (next) setShowSkeleton(true);
            onWebcamToggle?.(next);
          }}
          className={`px-2.5 py-1 rounded-[3px] border font-mono text-[10px] uppercase flex items-center gap-1.5 transition-colors ${
            useRealCamera
              ? 'bg-[#C6F432] text-black border-[#C6F432] font-bold'
              : 'bg-black/60 text-[#7E858B] border-white/10 hover:text-white'
          }`}
          title="Toggle between physical webcam and synthetic kinematic model"
        >
          <Camera className="w-3 h-3" />
          <span className="hidden sm:inline">{useRealCamera ? 'WEBCAM ON' : 'ENABLE WEBCAM'}</span>
        </button>

        {/* Flip Camera (for mobile) */}
        {useRealCamera && (
          <button
            onClick={() => setFacingMode((m) => (m === 'user' ? 'environment' : 'user'))}
            className="p-1 rounded-[3px] bg-black/60 border border-white/10 text-[#7E858B] hover:text-white"
            title="Switch front/rear lens"
          >
            <SwitchCamera className="w-3.5 h-3.5" />
          </button>
        )}

        {/* Toggle Skeleton Visibility */}
        <button
          onClick={() => setShowSkeleton(!showSkeleton)}
          className={`px-2 py-1 rounded-[3px] border font-mono text-[10px] uppercase flex items-center gap-1.5 transition-colors ${
            showSkeleton
              ? 'bg-[#C6F432]/20 border-[#C6F432] text-[#C6F432] font-semibold'
              : 'bg-[#FF6B5B]/20 border-[#FF6B5B] text-[#FF6B5B] font-bold'
          }`}
          title="Toggle skeleton rig"
        >
          {showSkeleton ? <Eye className="w-3.5 h-3.5" /> : <EyeOff className="w-3.5 h-3.5" />}
          <span className="hidden md:inline">{showSkeleton ? 'SKELETON ON' : 'SKELETON OFF'}</span>
        </button>
      </div>

      {/* Real Video Element (mirrored for patient intuition) */}
      <video
        ref={videoRef}
        autoPlay
        playsInline
        muted
        onLoadedMetadata={() => {
          if (videoRef.current) {
            setStreamResolution({
              width: videoRef.current.videoWidth,
              height: videoRef.current.videoHeight,
            });
          }
        }}
        className={`absolute inset-0 w-full h-full ${
          exerciseId === 'ankle_dorsiflexion' ? 'object-contain' : 'object-cover'
        } transform ${
          facingMode === 'user' ? '-scale-x-100' : ''
        } ${useRealCamera ? 'opacity-70' : 'hidden'}`}
      />

      {/* Dark Studio Patient Backdrop Silhouette when in synthetic kinematic mode */}
      {!useRealCamera && (
        <div className="relative w-full h-full flex items-center justify-center">
          <div className="w-[180px] h-[340px] rounded-[48px] bg-[#14181B]/80 border border-white/5 blur-[2px] opacity-40 pointer-events-none" />
        </div>
      )}

      {/* Paused Overlay Watermark */}
      {isPaused && (
        <div className="absolute inset-0 z-20 bg-black/70 backdrop-blur-[2px] flex items-center justify-center">
          <div className="px-4 py-2 rounded-[3px] border border-white/20 bg-[#14181B] text-white font-mono text-xs uppercase tracking-widest">
            SESSION PAUSED · PRESS RESUME TO CONTINUE
          </div>
        </div>
      )}

      {/* Camera permission alert notice if failed */}
      {cameraError && (
        <div className="absolute bottom-12 inset-x-4 z-30 mx-auto max-w-md p-2.5 bg-[#FF6B5B]/15 border border-[#FF6B5B] rounded-[3px] flex items-center justify-between text-[11px] font-mono text-[#FF6B5B] shadow-lg backdrop-blur-sm">
          <div className="flex items-center gap-2">
            <AlertTriangle className="w-4 h-4 shrink-0" />
            <span>{cameraError}</span>
          </div>
          <button
            onClick={() => setCameraError(null)}
            className="ml-2 px-1.5 py-0.5 rounded border border-[#FF6B5B]/40 hover:bg-[#FF6B5B]/20 text-[10px] font-bold uppercase transition-colors"
          >
            DISMISS
          </button>
        </div>
      )}

      {/* Framing & Pose Guidance Notice */}
      {useRealCamera && framingGuidance && (
        <div className="absolute top-14 inset-x-4 z-30 mx-auto max-w-md p-2 bg-[#14181B]/95 border border-[#C6F432]/60 rounded-[3px] flex items-center justify-center gap-2 text-[11px] font-mono text-[#C6F432] shadow-lg backdrop-blur-md animate-fade-in">
          <Info className="w-3.5 h-3.5 shrink-0 text-[#C6F432]" />
          <span>{framingGuidance}</span>
        </div>
      )}

      {/* High-Performance Canvas Overlay when Real Camera is active (0 React re-renders/frame) */}
      {useRealCamera && (
        <SkeletonCanvas
          ref={skeletonCanvasRef}
          width={dimensions.width}
          height={dimensions.height}
          videoWidth={streamResolution?.width ?? 1280}
          videoHeight={streamResolution?.height ?? 720}
          useContain={exerciseId === 'ankle_dorsiflexion'}
          isMirrored={facingMode === 'user'}
          filterParams={filterParams}
          onFilterParamsChange={handleFilterParamsChange}
          showDebugHud={true}
          isAnkleDiagnostic={exerciseId === 'ankle_dorsiflexion'}
          onRecalibrateAnkle={() => ankleCalibratorRef.current.reset()}
          isShoulderExercise={exerciseId === 'shoulder_raise'}
          shoulderStageConfig={shoulderStageConfig}
          onShoulderStageConfigChange={onShoulderStageConfigChange}
        />
      )}

      {/* Fallback SVG Skeleton Overlay only for Synthetic Demo Mode */}
      {!useRealCamera && showSkeleton && (
        <SkeletonOverlay
          landmarks={landmarks}
          width={dimensions.width}
          height={dimensions.height}
          activeJointId={activeJointId}
          proximalId={proximalId}
          distalId={distalId}
          currentAngle={currentAngle}
          targetAngle={targetAngle}
          tolerance={tolerance}
          direction={direction}
          isTargetReached={isTargetReached}
          deviationDetected={deviationDetected}
          showPlumbLine={true}
          isMirrored={false}
        />
      )}

      {/* Bottom Viewport Telemetry Bar */}
      <div className="absolute bottom-2 inset-x-3 z-30 flex items-center justify-between text-[10px] font-mono text-[#7E858B] bg-black/60 px-3 py-1.5 rounded-[3px] border border-white/5">
        <div className="flex items-center gap-3">
          <span className="flex items-center gap-1.5 text-[#C6F432]">
            <span className="w-1.5 h-1.5 rounded-full bg-[#C6F432] animate-ping" />
            33 LANDMARKS
          </span>
          {streamResolution && (
            <span className="hidden md:inline text-white">
              {streamResolution.width}×{streamResolution.height}
            </span>
          )}
          <span className="hidden sm:inline">
            CONFIDENCE: {useRealCamera ? `${Math.round(liveConfidence * 100)}%` : 'DEMO'}
          </span>
          <span className="hidden sm:inline">
            MODE:{' '}
            {useRealCamera
              ? exerciseId === 'elbow_flexion' || exerciseId === 'ankle_dorsiflexion'
                ? 'ONE EURO 2D'
                : 'ONE EURO 3D WORLD'
              : 'KINEMATIC MODEL'}
          </span>
          {useRealCamera && (
            <span className="hidden md:inline text-white">
              GATE: {liveQualityState.replace('MEASUREMENT_', '').replace('TRACKING_', '')}
            </span>
          )}
        </div>
        <div className="flex items-center gap-3">
          <span>LATENCY: {Math.round(backendLatencyMs)}ms</span>
          <span className="text-white">{backendFps.toFixed(1)} FPS</span>
        </div>
      </div>
    </div>
  );
};
