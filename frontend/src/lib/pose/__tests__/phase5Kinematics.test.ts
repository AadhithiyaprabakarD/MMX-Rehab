/**
 * Phase 5 Unit Tests:
 * - Baseline-relative AnkleExcursionRepTracker across varying neutral angles (110°, 155°)
 * - ExerciseBiofeedbackAnalyzer single-leg knee_flexion vs bilateral squat valgus guard
 */
import { describe, it } from 'vitest';
import { AnkleBaselineCalibrator, AnkleExcursionRepTracker, getExerciseConfig } from '../angles';
import { ExerciseBiofeedbackAnalyzer } from '../biofeedback';
import type { LandmarkPoint } from '../types';

function assert(condition: boolean, message: string) {
  if (!condition) {
    throw new Error(`FAIL: ${message}`);
  }
  console.log(`PASS: ${message}`);
}

export function runPhase5Tests() {
  console.log('\n=== RUNNING PHASE 5 KINEMATICS & BIOFEEDBACK TESTS ===\n');

  // 1. Ankle baseline calibration + excursion rep tracking works for both 110° and 155° neutral baselines
  for (const neutralDeg of [110, 155]) {
    const cal = new AnkleBaselineCalibrator(5);
    const tracker = new AnkleExcursionRepTracker(12, 4, 250);

    // Uncalibrated frames must not trigger reps
    for (let i = 0; i < 4; i++) {
      const c = cal.update(neutralDeg, true);
      const r = tracker.update(c.excursion, 1000 + i * 100);
      assert(c.baseline === null && r.reps === 0, `Neutral ${neutralDeg}°: uncalibrated frame ${i + 1} stays idle`);
    }

    // 5th frame completes median calibration
    const ready = cal.update(neutralDeg, true);
    assert(ready.baseline === neutralDeg, `Neutral ${neutralDeg}°: baseline calibrated`);

    // Dorsiflex by 15° (angle = neutral - 15) over >= 250 ms
    const flex1 = cal.update(neutralDeg - 8, true);
    tracker.update(flex1.excursion, 2000);
    const flex2 = cal.update(neutralDeg - 15, true);
    const t2 = tracker.update(flex2.excursion, 2300);
    assert(t2.isTargetReached, `Neutral ${neutralDeg}°: 15° excursion reaches target`);
    assert(t2.peakRom >= 15, `Neutral ${neutralDeg}°: peak excursion recorded (${t2.peakRom}°)`);

    // Return to neutral (excursion <= 4°) over >= 250 ms -> counts 1 rep
    const ret1 = cal.update(neutralDeg - 2, true);
    tracker.update(ret1.excursion, 2350);
    const ret2 = cal.update(neutralDeg, true);
    const t3 = tracker.update(ret2.excursion, 2650);
    assert(t3.reps === 1, `Neutral ${neutralDeg}°: return to neutral counts 1 rep`);
  }

  // 2. Biofeedback: single-leg knee_flexion does not false-trigger KNEE VALGUS, while squat does
  {
    const landmarks: LandmarkPoint[] = Array.from({ length: 33 }, () => ({
      x: 0.5,
      y: 0.5,
      z: 0,
      visibility: 0.9,
    }));
    // Set knees close together (0.04 apart) and ankles wide (0.20 apart)
    landmarks[25] = { x: 0.48, y: 0.7, z: 0, visibility: 0.9 };
    landmarks[26] = { x: 0.52, y: 0.7, z: 0, visibility: 0.9 };
    landmarks[27] = { x: 0.40, y: 0.9, z: 0, visibility: 0.9 };
    landmarks[28] = { x: 0.60, y: 0.9, z: 0, visibility: 0.9 };

    const analyzer = new ExerciseBiofeedbackAnalyzer();
    const kneeCfg = getExerciseConfig('knee_flexion', 'right');
    const kneeFeedback = analyzer.analyze(landmarks, kneeCfg, 95, 1000);
    assert(!kneeFeedback.deviationDetected, 'Single-leg knee_flexion does not trigger bilateral KNEE VALGUS');

    const squatCfg = getExerciseConfig('squat', 'bilateral');
    const squatFeedback = analyzer.analyze(landmarks, squatCfg, 95, 1200);
    assert(
      squatFeedback.deviationDetected && Boolean(squatFeedback.deviationMessage?.includes('KNEE VALGUS')),
      'Bilateral squat detects KNEE VALGUS when kneeSpan < 0.72 * ankleSpan'
    );

    const elbowAnalyzer = new ExerciseBiofeedbackAnalyzer();
    const elbowCfg = getExerciseConfig('elbow_flexion', 'right');
    const makeNeutralLandmarks = (): LandmarkPoint[] =>
      Array.from({ length: 33 }, () => ({ x: 0.5, y: 0.5, z: 0, visibility: 0.9 }));
    const closeElbowLandmarks = makeNeutralLandmarks();
    closeElbowLandmarks[11] = { x: 0.65, y: 0.25, z: 0, visibility: 0.99 };
    closeElbowLandmarks[12] = { x: 0.35, y: 0.25, z: 0, visibility: 0.99 };
    // Close to camera: upperArmLen ~0.415, dx=0.11 (~15° from vertical)
    closeElbowLandmarks[14] = { x: 0.24, y: 0.65, z: 0, visibility: 0.99 };
    const closeElbowRes = elbowAnalyzer.analyze(closeElbowLandmarks, elbowCfg, 90, 1000);
    assert(
      !closeElbowRes.deviationDetected && closeElbowRes.formQuality >= 98,
      'Close-to-camera elbow flexion with ~15° upper-arm tilt keeps high form quality'
    );

    const swingLandmarks = makeNeutralLandmarks();
    swingLandmarks[11] = { x: 0.65, y: 0.25, z: 0, visibility: 0.99 };
    swingLandmarks[12] = { x: 0.35, y: 0.25, z: 0, visibility: 0.99 };
    // Swung outward 45°: dx=0.25, dy=0.25
    swingLandmarks[14] = { x: 0.10, y: 0.50, z: 0, visibility: 0.99 };
    const swingRes = elbowAnalyzer.analyze(swingLandmarks, elbowCfg, 90, 1033);
    assert(
      swingRes.deviationDetected && Boolean(swingRes.deviationMessage?.includes('HUMERAL DRIFT')),
      'Excessive elbow swing (>32°) triggers HUMERAL DRIFT'
    );
  }

  console.log('\n>>> ALL PHASE 5 KINEMATICS & BIOFEEDBACK TESTS PASSED! <<<\n');
}

describe('Phase 5 Kinematics & Biofeedback', () => {
  it('calibrates baseline-relative ankle excursion and guards bilateral knee valgus checks', () => {
    runPhase5Tests();
  });
});
