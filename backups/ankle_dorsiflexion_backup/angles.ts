/**
 * MMX 3D Metric Joint Angle Calculator & Exercise Repetition State Machine
 *
 * Implements vector kinematics in metric 3D space:
 * v1 = A - B, v2 = C - B
 * angle = atan2(|v1 x v2|, v1 . v2) in degrees
 *
 * Guaranteed stability at 0° and 180°, perspective-invariant.
 */

import type {
  LandmarkPoint,
  ExerciseDefinitionConfig,
  ExerciseSide,
  ShoulderStageConfig,
  ShoulderProgressionData,
} from './types.ts';

/**
 * Compute 3D joint angle at center point B between points A and C.
 * Uses 3D metric coordinates (meters from world landmarks).
 */
export function calculate3DJointAngle(
  pointA: LandmarkPoint,
  pointB: LandmarkPoint,
  pointC: LandmarkPoint
): number {
  const v1x = pointA.x - pointB.x;
  const v1y = pointA.y - pointB.y;
  const v1z = pointA.z - pointB.z;

  const v2x = pointC.x - pointB.x;
  const v2y = pointC.y - pointB.y;
  const v2z = pointC.z - pointB.z;

  const len1 = Math.hypot(v1x, v1y, v1z);
  const len2 = Math.hypot(v2x, v2y, v2z);

  // Guard against degenerate zero-length vectors
  if (len1 < 1e-6 || len2 < 1e-6) {
    return 0.0;
  }

  // Cross product components
  const cx = v1y * v2z - v1z * v2y;
  const cy = v1z * v2x - v1x * v2z;
  const cz = v1x * v2y - v1y * v2x;
  const crossNorm = Math.hypot(cx, cy, cz);

  // Dot product
  const dot = v1x * v2x + v1y * v2y + v1z * v2z;

  // atan2(|v1 x v2|, v1 . v2) is robust against numerical precision limits at 0 and 180 deg
  const angleRad = Math.atan2(crossNorm, dot);
  return (angleRad * 180.0) / Math.PI;
}

/**
 * Compute 2D unsigned angle in degrees between two 2D vectors using cross & dot product.
 */
export function calculate2DVectorAngle(
  v1x: number,
  v1y: number,
  v2x: number,
  v2y: number
): number {
  const len1 = Math.hypot(v1x, v1y);
  const len2 = Math.hypot(v2x, v2y);
  if (len1 < 1e-6 || len2 < 1e-6) return 0.0;
  const cross = Math.abs(v1x * v2y - v1y * v2x);
  const dot = v1x * v2x + v1y * v2y;
  return (Math.atan2(cross, dot) * 180.0) / Math.PI;
}

/**
 * Diagnostic-only neutral baseline calibrator using median over stable neutral frames.
 */
export class AnkleBaselineCalibrator {
  private samples: number[] = [];
  private baseline: number | null = null;
  private negativeExcursionFrames = 0;
  private readonly requiredFrames: number;

  constructor(requiredFrames = 25) {
    this.requiredFrames = requiredFrames;
  }

  reset(): void {
    this.samples = [];
    this.baseline = null;
    this.negativeExcursionFrames = 0;
  }

  update(angle: number, isReliable: boolean): {
    baseline: number | null;
    excursion: number | null;
    progress: number;
  } {
    if (this.baseline === null && isReliable && angle > 0) {
      this.samples.push(angle);
      if (this.samples.length >= this.requiredFrames) {
        const sorted = [...this.samples].sort((a, b) => a - b);
        const mid = Math.floor(sorted.length / 2);
        this.baseline =
          sorted.length % 2 === 0
            ? (sorted[mid - 1] + sorted[mid]) / 2
            : sorted[mid];
      }
    } else if (this.baseline !== null && isReliable && angle > this.baseline + 8 && angle <= 170) {
      // Auto-recover if initial calibration happened while foot was already slightly lifted
      this.negativeExcursionFrames += 1;
      if (this.negativeExcursionFrames >= 10) {
        this.baseline = angle;
        this.negativeExcursionFrames = 0;
      }
    } else {
      this.negativeExcursionFrames = 0;
    }

    const excursion =
      this.baseline !== null && isReliable
        ? Math.round((this.baseline - angle) * 10) / 10
        : null;

    return {
      baseline: this.baseline !== null ? Math.round(this.baseline * 10) / 10 : null,
      excursion,
      progress: Math.min(1, this.samples.length / this.requiredFrames),
    };
  }
}

/**
 * Baseline-relative ankle dorsiflexion repetition tracker.
 * Uses excursion (neutralBaseline - currentAngle) so patients with varying
 * seated neutral baselines (e.g., 105°–163°) are tracked consistently.
 */
export class AnkleExcursionRepTracker {
  private reps = 0;
  private state: 'idle' | 'inflection' | 'target_reached' = 'idle';
  private stateEnteredTime = 0;
  private peakExcursion = 0;
  private readonly enterExcursionDeg: number;
  private readonly exitExcursionDeg: number;
  private readonly minPhaseDurationMs: number;

  constructor(enterExcursionDeg = 10, exitExcursionDeg = 3, minPhaseDurationMs = 150) {
    this.enterExcursionDeg = enterExcursionDeg;
    this.exitExcursionDeg = exitExcursionDeg;
    this.minPhaseDurationMs = minPhaseDurationMs;
  }

  reset(): void {
    this.reps = 0;
    this.state = 'idle';
    this.stateEnteredTime = 0;
    this.peakExcursion = 0;
  }

  update(
    excursion: number | null,
    timestampMs: number
  ): {
    reps: number;
    rom: number;
    peakRom: number;
    state: 'idle' | 'inflection' | 'target_reached';
    isTargetReached: boolean;
  } {
    if (excursion === null || !Number.isFinite(excursion)) {
      return {
        reps: this.reps,
        rom: 0,
        peakRom: Math.round(this.peakExcursion * 10) / 10,
        state: this.state,
        isTargetReached: this.state === 'target_reached',
      };
    }

    const positiveExcursion = Math.max(0, excursion);
    if (positiveExcursion > this.peakExcursion) {
      this.peakExcursion = positiveExcursion;
    }

    const timeInState = this.stateEnteredTime === 0 ? 0 : timestampMs - this.stateEnteredTime;

    if (this.state === 'idle') {
      if (positiveExcursion > this.exitExcursionDeg) {
        this.state = 'inflection';
        this.stateEnteredTime = timestampMs;
      }
    } else if (this.state === 'inflection') {
      if (positiveExcursion >= this.enterExcursionDeg && timeInState >= this.minPhaseDurationMs) {
        this.state = 'target_reached';
        this.stateEnteredTime = timestampMs;
      } else if (positiveExcursion <= this.exitExcursionDeg && timeInState >= this.minPhaseDurationMs) {
        this.state = 'idle';
        this.stateEnteredTime = timestampMs;
      }
    } else if (this.state === 'target_reached') {
      if (positiveExcursion <= this.exitExcursionDeg && timeInState >= this.minPhaseDurationMs) {
        this.reps += 1;
        this.state = 'idle';
        this.stateEnteredTime = timestampMs;
      }
    }

    return {
      reps: this.reps,
      rom: Math.round(positiveExcursion * 10) / 10,
      peakRom: Math.round(this.peakExcursion * 10) / 10,
      state: this.state,
      isTargetReached: this.state === 'target_reached',
    };
  }
}

/**
 * MediaPipe BlazePose landmark indices reference
 */
export const POSE_LANDMARK_IDS = {
  NOSE: 0,
  LEFT_EYE_INNER: 1,
  LEFT_EYE: 2,
  LEFT_EYE_OUTER: 3,
  RIGHT_EYE_INNER: 4,
  RIGHT_EYE: 5,
  RIGHT_EYE_OUTER: 6,
  LEFT_EAR: 7,
  RIGHT_EAR: 8,
  MOUTH_LEFT: 9,
  MOUTH_RIGHT: 10,
  LEFT_SHOULDER: 11,
  RIGHT_SHOULDER: 12,
  LEFT_ELBOW: 13,
  RIGHT_ELBOW: 14,
  LEFT_WRIST: 15,
  RIGHT_WRIST: 16,
  LEFT_PINKY: 17,
  RIGHT_PINKY: 18,
  LEFT_INDEX: 19,
  RIGHT_INDEX: 20,
  LEFT_THUMB: 21,
  RIGHT_THUMB: 22,
  LEFT_HIP: 23,
  RIGHT_HIP: 24,
  LEFT_KNEE: 25,
  RIGHT_KNEE: 26,
  LEFT_ANKLE: 27,
  RIGHT_ANKLE: 28,
  LEFT_HEEL: 29,
  RIGHT_HEEL: 30,
  LEFT_FOOT_INDEX: 31,
  RIGHT_FOOT_INDEX: 32,
} as const;

/**
 * 6 Core Rehabilitation Exercise Definitions
 */
export const EXERCISE_CONFIGS: Record<string, ExerciseDefinitionConfig> = {
  shoulder_raise: {
    id: 'shoulder_raise',
    name: 'Right Shoulder Abduction',
    jointTriplet: [24, 12, 14], // Right Hip -> Right Shoulder -> Right Elbow
    worldTriplet: [24, 12, 14],
    side: 'right',
    startAngle: 20,
    targetAngle: 90,
    direction: 'increasing',
    tolerance: 10,
    enterThreshold: 85, // Enter target when >= 85°
    exitThreshold: 35,  // Complete rep when returning below 35°
    minPhaseDurationMs: 250,
    trackedLandmarks: [12, 14, 16, 24],
  },
  elbow_flexion: {
    id: 'elbow_flexion',
    name: 'Right Elbow Flexion',
    jointTriplet: [12, 14, 16], // Right Shoulder -> Right Elbow -> Right Wrist
    worldTriplet: [12, 14, 16],
    side: 'right',
    startAngle: 165,
    targetAngle: 60,
    direction: 'decreasing',
    tolerance: 10,
    enterThreshold: 70, // Enter target when <= 70° (110°+ flexion)
    exitThreshold: 140, // Complete rep when returning above 140°
    minPhaseDurationMs: 250,
    trackedLandmarks: [12, 14, 16],
  },
  knee_flexion: {
    id: 'knee_flexion',
    name: 'Right Knee Flexion',
    jointTriplet: [24, 26, 28], // Right Hip -> Right Knee -> Right Ankle
    worldTriplet: [24, 26, 28],
    side: 'right',
    startAngle: 170,
    targetAngle: 90,
    direction: 'decreasing',
    tolerance: 10,
    enterThreshold: 100,
    exitThreshold: 155,
    minPhaseDurationMs: 250,
    trackedLandmarks: [24, 26, 28, 32],
  },
  squat: {
    id: 'squat',
    name: 'Bilateral Squat',
    jointTriplet: [24, 26, 28],
    worldTriplet: [24, 26, 28],
    side: 'bilateral',
    startAngle: 170,
    targetAngle: 90,
    direction: 'decreasing',
    tolerance: 10,
    enterThreshold: 100,
    exitThreshold: 155,
    minPhaseDurationMs: 300,
    trackedLandmarks: [23, 24, 25, 26, 27, 28],
  },
  hip_flexion: {
    id: 'hip_flexion',
    name: 'Right Hip Flexion',
    jointTriplet: [12, 24, 26], // Right Shoulder -> Right Hip -> Right Knee
    worldTriplet: [12, 24, 26],
    side: 'right',
    startAngle: 170,
    targetAngle: 90,
    direction: 'decreasing',
    tolerance: 10,
    enterThreshold: 100,
    exitThreshold: 155,
    minPhaseDurationMs: 250,
    trackedLandmarks: [12, 24, 26],
  },
  ankle_dorsiflexion: {
    id: 'ankle_dorsiflexion',
    name: 'Right Ankle Dorsiflexion',
    jointTriplet: [26, 28, 32], // Right Knee -> Right Ankle -> Right Foot Index
    worldTriplet: [26, 28, 32],
    side: 'right',
    startAngle: 105,
    targetAngle: 80,
    direction: 'decreasing',
    tolerance: 8,
    enterThreshold: 85,
    exitThreshold: 98,
    minPhaseDurationMs: 250,
    trackedLandmarks: [26, 28, 30, 32],
  },
};

const SIDE_TRIPLETS: Record<string, { left: [number, number, number]; right: [number, number, number] }> = {
  shoulder_raise: { left: [23, 11, 13], right: [24, 12, 14] },
  elbow_flexion: { left: [11, 13, 15], right: [12, 14, 16] },
  knee_flexion: { left: [23, 25, 27], right: [24, 26, 28] },
  squat: { left: [23, 25, 27], right: [24, 26, 28] },
  hip_flexion: { left: [11, 23, 25], right: [12, 24, 26] },
  ankle_dorsiflexion: { left: [25, 27, 31], right: [26, 28, 32] },
};

/**
 * Return exercise config resolved for the requested side (left, right, or bilateral).
 */
export function getExerciseConfig(exerciseId: string, side?: ExerciseSide): ExerciseDefinitionConfig {
  const base = EXERCISE_CONFIGS[exerciseId] || EXERCISE_CONFIGS.shoulder_raise;
  const resolvedSide: ExerciseSide = side ?? base.side;
  const sideMap = SIDE_TRIPLETS[base.id];
  if (!sideMap) return base;

  if (resolvedSide === 'left') {
    const triplet = sideMap.left;
    const extra =
      base.id === 'ankle_dorsiflexion'
        ? [29]
        : base.id === 'shoulder_raise'
        ? [15]
        : base.id === 'hip_flexion'
        ? [27]
        : [];
    return {
      ...base,
      side: 'left',
      name: base.name.replace(/^(Right|Left|Bilateral)\s+/i, 'Left '),
      jointTriplet: triplet,
      worldTriplet: triplet,
      trackedLandmarks: [...triplet, ...extra],
    };
  }

  if (resolvedSide === 'right') {
    const triplet = sideMap.right;
    const extra =
      base.id === 'ankle_dorsiflexion'
        ? [30]
        : base.id === 'shoulder_raise'
        ? [16]
        : base.id === 'hip_flexion'
        ? [28]
        : [];
    return {
      ...base,
      side: 'right',
      name: base.name.replace(/^(Right|Left|Bilateral)\s+/i, 'Right '),
      jointTriplet: triplet,
      worldTriplet: triplet,
      trackedLandmarks: [...triplet, ...extra],
    };
  }

  // Bilateral: track both left and right chains
  return {
    ...base,
    side: 'bilateral',
    jointTriplet: sideMap.right,
    worldTriplet: sideMap.right,
    trackedLandmarks: Array.from(new Set([...sideMap.left, ...sideMap.right])),
  };
}

/**
 * State machine for robust repetition counting and peak ROM tracking with hysteresis
 */
export class RepetitionTracker {
  private config: ExerciseDefinitionConfig;
  private state: 'idle' | 'inflection' | 'target_reached' = 'idle';
  private repCount = 0;
  private peakRom = 0;
  private stateEnteredTime = 0;
  private currentExerciseRom = 0;

  constructor(config: ExerciseDefinitionConfig) {
    this.config = config;
  }

  setConfig(config: ExerciseDefinitionConfig): void {
    this.config = config;
    this.reset();
  }

  reset(): void {
    this.state = 'idle';
    this.repCount = 0;
    this.peakRom = 0;
    this.currentExerciseRom = 0;
    this.stateEnteredTime = performance.now();
  }

  update(angle: number, timestampMs: number): {
    reps: number;
    rom: number;
    peakRom: number;
    state: 'idle' | 'inflection' | 'target_reached';
    isTargetReached: boolean;
  } {
    const { direction, targetAngle, startAngle, enterThreshold, exitThreshold, minPhaseDurationMs } = this.config;
    const timeInState = timestampMs - this.stateEnteredTime;

    // Calculate current ROM displacement from start position
    const rom = Math.abs(angle - startAngle);
    this.currentExerciseRom = Math.max(this.currentExerciseRom, rom);

    let isTargetReached = false;

    if (direction === 'increasing') {
      // Reaching peak angle
      isTargetReached = angle >= (targetAngle - this.config.tolerance);

      if (this.state === 'idle') {
        if (angle >= enterThreshold && timeInState >= minPhaseDurationMs) {
          this.state = 'target_reached';
          this.stateEnteredTime = timestampMs;
          this.peakRom = Math.max(this.peakRom, rom);
        }
      } else if (this.state === 'target_reached') {
        if (angle <= exitThreshold && timeInState >= minPhaseDurationMs) {
          // Completed repetition
          this.repCount += 1;
          this.state = 'idle';
          this.stateEnteredTime = timestampMs;
        }
      }
    } else {
      // Decreasing angle
      isTargetReached = angle <= (targetAngle + this.config.tolerance);

      if (this.state === 'idle') {
        if (angle <= enterThreshold && timeInState >= minPhaseDurationMs) {
          this.state = 'target_reached';
          this.stateEnteredTime = timestampMs;
          this.peakRom = Math.max(this.peakRom, rom);
        }
      } else if (this.state === 'target_reached') {
        if (angle >= exitThreshold && timeInState >= minPhaseDurationMs) {
          // Completed repetition
          this.repCount += 1;
          this.state = 'idle';
          this.stateEnteredTime = timestampMs;
        }
      }
    }

    return {
      reps: this.repCount,
      rom: Math.round(this.currentExerciseRom * 10) / 10,
      peakRom: Math.round(this.peakRom * 10) / 10,
      state: this.state,
      isTargetReached,
    };
  }
}

export const DEFAULT_SHOULDER_STAGE_CONFIG: ShoulderStageConfig = {
  step1Min: 87,
  step1Max: 90,
  step1RepsGoal: 3,
  step2Min: 170,
  step2Max: 180,
  step2RepsGoal: 3,
};

/**
 * Two-Step Progressive Shoulder Raise Tracker:
 * Step 1: Shoulder Height (87°–90°) -> return to start (<= 35°)
 * Step 2: Full Vertical Elevation (170°–180°) -> return to start (<= 35°)
 * Enforces completing Step 1 before progressing to Step 2 and returning to start between reps.
 */
export class TwoStepShoulderTracker {
  private config: ShoulderStageConfig;
  private activeStep: 1 | 2 = 1;
  private step1Reps = 0;
  private step2Reps = 0;
  private phase: 'idle' | 'target_reached' = 'idle';
  private phaseEnteredTime = 0;
  private maxRom = 0;
  private peakRom = 0;
  private readonly exitThreshold = 35;
  private readonly minPhaseDurationMs = 250;

  constructor(config: ShoulderStageConfig = DEFAULT_SHOULDER_STAGE_CONFIG) {
    this.config = { ...config };
  }

  setConfig(config: ShoulderStageConfig): void {
    this.config = { ...config };
  }

  getConfig(): ShoulderStageConfig {
    return { ...this.config };
  }

  reset(): void {
    this.activeStep = 1;
    this.step1Reps = 0;
    this.step2Reps = 0;
    this.phase = 'idle';
    this.phaseEnteredTime = performance.now();
    this.maxRom = 0;
    this.peakRom = 0;
  }

  update(angle: number, timestampMs: number): {
    reps: number;
    rom: number;
    peakRom: number;
    state: 'idle' | 'inflection' | 'target_reached';
    isTargetReached: boolean;
    progression: ShoulderProgressionData;
  } {
    const timeInPhase = timestampMs - this.phaseEnteredTime;
    const rom = Math.max(0, angle - 20);
    this.maxRom = Math.max(this.maxRom, rom);

    const enterThreshold = this.activeStep === 1 ? this.config.step1Min : this.config.step2Min;
    const stepTargetReached =
      this.activeStep === 1
        ? angle >= this.config.step1Min
        : angle >= this.config.step2Min;

    if (this.phase === 'idle') {
      if (angle >= enterThreshold && timeInPhase >= this.minPhaseDurationMs) {
        this.phase = 'target_reached';
        this.phaseEnteredTime = timestampMs;
        this.peakRom = Math.max(this.peakRom, rom);
      }
    } else if (this.phase === 'target_reached') {
      if (angle <= this.exitThreshold && timeInPhase >= this.minPhaseDurationMs) {
        if (this.activeStep === 1) {
          this.step1Reps += 1;
          if (this.step1Reps >= this.config.step1RepsGoal) {
            this.activeStep = 2;
          }
        } else {
          this.step2Reps += 1;
        }
        this.phase = 'idle';
        this.phaseEnteredTime = timestampMs;
      }
    }

    const step1Completed = this.step1Reps >= this.config.step1RepsGoal;
    const step2Completed = this.step2Reps >= this.config.step2RepsGoal;

    const instruction =
      this.activeStep === 1
        ? 'Raise the arm forward until it is parallel to the floor.'
        : 'Continue raising the arm until it is vertically overhead.';

    const targetRangeLabel =
      this.activeStep === 1
        ? `${this.config.step1Min}°–${this.config.step1Max}°`
        : `${this.config.step2Min}°–${this.config.step2Max}°`;

    return {
      reps: this.step1Reps + this.step2Reps,
      rom: Math.round(this.maxRom * 10) / 10,
      peakRom: Math.round(this.peakRom * 10) / 10,
      state: this.phase,
      isTargetReached: stepTargetReached,
      progression: {
        activeStep: this.activeStep,
        step1Reps: this.step1Reps,
        step1RepsGoal: this.config.step1RepsGoal,
        step2Reps: this.step2Reps,
        step2RepsGoal: this.config.step2RepsGoal,
        step1Completed,
        step2Completed,
        stepTargetReached,
        instruction,
        targetRangeLabel,
        config: { ...this.config },
      },
    };
  }
}
