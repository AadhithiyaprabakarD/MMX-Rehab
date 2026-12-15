/**
 * MMX Client-Side Real-Time Kinematics & Pose Pipeline Types
 */

export interface LandmarkPoint {
  x: number; // Normalized 0..1 for image landmarks, or meters for world landmarks
  y: number;
  z: number;
  visibility: number; // 0..1 confidence score
  presence?: number;
}

export interface PoseFrameResult {
  imageLandmarks: LandmarkPoint[]; // 33 2D normalized image keypoints
  worldLandmarks: LandmarkPoint[]; // 33 3D metric world keypoints (meters)
  timestamp: number; // performance.now() timestamp
}

export type ExerciseSide = 'left' | 'right' | 'bilateral';

export interface ExerciseDefinitionConfig {
  id: string;
  name: string;
  jointTriplet: [number, number, number]; // [Proximal A, Center B, Distal C]
  worldTriplet: [number, number, number];
  side: ExerciseSide;
  targetAngle: number;
  startAngle: number;
  direction: 'increasing' | 'decreasing';
  tolerance: number;
  enterThreshold: number; // Hysteresis threshold to enter target state
  exitThreshold: number;  // Hysteresis threshold to exit / complete rep
  minPhaseDurationMs: number;
  trackedLandmarks: number[]; // Landmark indices to highlight prominently
}

export interface AnkleDiagnosticData {
  angleA: number;             // Primary: Knee->Ankle vs Ankle->FootIndex (filtered)
  rawAngleA: number;          // Primary: Knee->Ankle vs Ankle->FootIndex (raw)
  angleB: number;             // Comparison: Knee->Ankle vs Heel->FootIndex
  rawAngleB: number;          // Comparison: Knee->Ankle vs Heel->FootIndex (raw)
  neutralBaseline: number | null;
  excursion: number | null;   // neutralBaseline - angleA (positive = dorsiflexion)
  calibrationProgress: number; // 0..1
  visKnee: number;
  visAnkle: number;
  visHeel: number;
  visToe: number;
  minConfidence: number;
  isReliable: boolean;
  trackingStatus: 'RELIABLE' | 'EDGE_CLIP' | 'ID_SWAP_HELD' | 'LOW_CONF';
}

export interface ShoulderStageConfig {
  step1Min: number;     // Default 87°
  step1Max: number;     // Default 90°
  step1RepsGoal: number; // Default 3
  step2Min: number;     // Default 170°
  step2Max: number;     // Default 180°
  step2RepsGoal: number; // Default 3
}

export interface ShoulderProgressionData {
  activeStep: 1 | 2;
  step1Reps: number;
  step1RepsGoal: number;
  step2Reps: number;
  step2RepsGoal: number;
  step1Completed: boolean;
  step2Completed: boolean;
  stepTargetReached: boolean;
  instruction: string;
  targetRangeLabel: string;
  config: ShoulderStageConfig;
}

export type MeasurementValidityState =
  | 'TRACKING_UNAVAILABLE'
  | 'TRACKING_RECOVERING'
  | 'MEASUREMENT_VALID'
  | 'MEASUREMENT_REJECTED';

export interface PosePipelineTelemetry {
  cameraFps: number;
  inferenceMs: number;
  filterAngleMs: number;
  totalLatencyMs: number;
  currentAngle: number;
  rawAngle: number;
  repCount: number;
  currentRom: number;
  peakRom: number;
  state: 'idle' | 'inflection' | 'target_reached';
  isTargetReached: boolean;
  deviationDetected: boolean;
  deviationMessage?: string;
  formQuality?: number;
  activeConfidence: number;
  isPosePresent: boolean;
  measurementState: MeasurementValidityState;
  isMeasurementValid: boolean;
  isAngleStale: boolean;
  invalidReason?: string;
  repetitionResetDueToLoss?: boolean;
  ankleDiagnostic?: AnkleDiagnosticData;
  shoulderProgression?: ShoulderProgressionData;
}

export interface OneEuroParams {
  minCutoff: number; // Hz: minimum cutoff frequency (smoothing when stationary)
  beta: number;      // velocity coefficient (responsiveness when moving)
  dCutoff: number;   // Hz: cutoff frequency for derivative
}
