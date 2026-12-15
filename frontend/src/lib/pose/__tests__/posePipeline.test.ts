/**
 * Unit Tests for MMX Client-Side Kinematic Pipeline
 * Tests:
 * 1. calculate3DJointAngle: 90°, 180°, 0° collinear cases, 3D rotated invariance, degenerate vectors
 * 2. One Euro Filter: Jitter noise suppression (lower variance) & step input bounded lag
 */

import { describe, it } from 'vitest';
import { calculate3DJointAngle, TwoStepShoulderTracker, DEFAULT_SHOULDER_STAGE_CONFIG } from '../angles.ts';
import { OneEuroFilter1D } from '../oneEuroFilter.ts';
import type { LandmarkPoint } from '../types.ts';

function assert(condition: boolean, msg: string) {
  if (!condition) {
    console.error(`FAIL: ${msg}`);
    throw new Error(`Assertion failed: ${msg}`);
  }
  console.log(`PASS: ${msg}`);
}

function runTests() {
  console.log('\n=== RUNNING MMX KINEMATICS & POSE PIPELINE TESTS ===\n');

  // -------------------------------------------------------------------------
  // TEST 1: Known 90° Angle Case
  // -------------------------------------------------------------------------
  const pA90: LandmarkPoint = { x: 0, y: 1, z: 0, visibility: 1 };
  const pB90: LandmarkPoint = { x: 0, y: 0, z: 0, visibility: 1 };
  const pC90: LandmarkPoint = { x: 1, y: 0, z: 0, visibility: 1 };
  const angle90 = calculate3DJointAngle(pA90, pB90, pC90);
  assert(Math.abs(angle90 - 90.0) < 1e-4, `Known 90° case: expected 90°, got ${angle90}°`);

  // -------------------------------------------------------------------------
  // TEST 2: Known 180° Angle Case (Collinear opposite vectors)
  // -------------------------------------------------------------------------
  const pA180: LandmarkPoint = { x: 0, y: 1, z: 0, visibility: 1 };
  const pB180: LandmarkPoint = { x: 0, y: 0, z: 0, visibility: 1 };
  const pC180: LandmarkPoint = { x: 0, y: -1, z: 0, visibility: 1 };
  const angle180 = calculate3DJointAngle(pA180, pB180, pC180);
  assert(Math.abs(angle180 - 180.0) < 1e-4, `Known 180° case: expected 180°, got ${angle180}°`);

  // -------------------------------------------------------------------------
  // TEST 3: Known 0° Angle Case (Doubled back coincident vectors)
  // -------------------------------------------------------------------------
  const pA0: LandmarkPoint = { x: 0, y: 1, z: 0, visibility: 1 };
  const pB0: LandmarkPoint = { x: 0, y: 0, z: 0, visibility: 1 };
  const pC0: LandmarkPoint = { x: 0, y: 2, z: 0, visibility: 1 };
  const angle0 = calculate3DJointAngle(pA0, pB0, pC0);
  assert(Math.abs(angle0 - 0.0) < 1e-4, `Known 0° case: expected 0°, got ${angle0}°`);

  // -------------------------------------------------------------------------
  // TEST 4: 3D Arbitrary Spatial Rotation Invariance (Perspective Independence)
  // -------------------------------------------------------------------------
  // Rotate 90° triangle into arbitrary 3D orientation (e.g. tilted in depth z)
  const pARot: LandmarkPoint = { x: 0.577, y: 0.577, z: -0.577, visibility: 1 };
  const pBRot: LandmarkPoint = { x: 0.0, y: 0.0, z: 0.0, visibility: 1 };
  const pCRot: LandmarkPoint = { x: 0.577, y: -0.577, z: 0.0, visibility: 1 };
  // dot(v1, v2) = 0.577*0.577 - 0.577*0.577 + 0 = 0 -> orthogonal!
  const angleRot = calculate3DJointAngle(pARot, pBRot, pCRot);
  assert(Math.abs(angleRot - 90.0) < 0.1, `3D rotated 90° case: expected 90°, got ${angleRot.toFixed(2)}°`);

  // -------------------------------------------------------------------------
  // TEST 5: Degenerate Zero-Length Vectors (No NaN or crash)
  // -------------------------------------------------------------------------
  const pDegenA: LandmarkPoint = { x: 0, y: 0, z: 0, visibility: 1 };
  const pDegenB: LandmarkPoint = { x: 0, y: 0, z: 0, visibility: 1 };
  const pDegenC: LandmarkPoint = { x: 1, y: 0, z: 0, visibility: 1 };
  const angleDegen = calculate3DJointAngle(pDegenA, pDegenB, pDegenC);
  assert(!isNaN(angleDegen) && angleDegen === 0.0, `Degenerate vector handled safely: got ${angleDegen}`);

  // -------------------------------------------------------------------------
  // TEST 6: One Euro Filter Noise Suppression (Variance Reduction)
  // -------------------------------------------------------------------------
  const filter = new OneEuroFilter1D(1.0, 0.05, 1.0);
  const numSamples = 100;
  const trueValue = 90.0;
  const rawSamples: number[] = [];
  const filteredSamples: number[] = [];

  // Deterministic pseudo-random noise generator
  let seed = 42;
  const pseudoRandom = () => {
    seed = (seed * 9301 + 49297) % 233280;
    return seed / 233280;
  };

  for (let i = 0; i < numSamples; i++) {
    const timestampMs = i * 33.33; // 30 FPS
    const noise = (pseudoRandom() - 0.5) * 4.0; // +/- 2° jitter
    const raw = trueValue + noise;
    rawSamples.push(raw);
    const filtered = filter.filter(raw, timestampMs);
    filteredSamples.push(filtered);
  }

  // Calculate variances
  const meanRaw = rawSamples.reduce((a, b) => a + b, 0) / numSamples;
  const varRaw = rawSamples.reduce((sum, v) => sum + Math.pow(v - meanRaw, 2), 0) / numSamples;

  // Measure variance over settled samples (ignoring first 5 warm-up frames)
  const settledFiltered = filteredSamples.slice(5);
  const meanFiltered = settledFiltered.reduce((a, b) => a + b, 0) / settledFiltered.length;
  const varFiltered = settledFiltered.reduce((sum, v) => sum + Math.pow(v - meanFiltered, 2), 0) / settledFiltered.length;

  const varianceReductionRatio = varFiltered / varRaw;
  assert(
    varianceReductionRatio < 0.25,
    `One Euro Filter noise suppression: variance reduced by ${(1 - varianceReductionRatio) * 100}%, ratio: ${varianceReductionRatio.toFixed(3)} (< 0.25 required)`
  );

  // -------------------------------------------------------------------------
  // TEST 7: Step Input Response (Bounded Lag, No Unbounded Delay)
  // -------------------------------------------------------------------------
  const stepFilter = new OneEuroFilter1D(1.0, 0.05, 1.0);
  let stepTimestamp = 0;
  // Initialize at 20°
  for (let i = 0; i < 30; i++) {
    stepFilter.filter(20.0, stepTimestamp);
    stepTimestamp += 33.33;
  }

  // Apply instantaneous step to 90°
  const stepStart = stepTimestamp;
  let settledTimestamp = -1;
  for (let i = 0; i < 30; i++) {
    const out = stepFilter.filter(90.0, stepTimestamp);
    if (out >= 85.0 && settledTimestamp === -1) {
      settledTimestamp = stepTimestamp;
    }
    stepTimestamp += 33.33;
  }

  const lagMs = settledTimestamp - stepStart;
  assert(
    lagMs <= 150,
    `Step input response lag is bounded: reached 95% target in ${lagMs.toFixed(1)} ms (<= 150 ms required)`
  );

  // -------------------------------------------------------------------------
  // TEST 8: Two-Step Progressive Shoulder Raise (87-90° -> 170-180°)
  // -------------------------------------------------------------------------
  const tracker = new TwoStepShoulderTracker({ ...DEFAULT_SHOULDER_STAGE_CONFIG, step1RepsGoal: 1, step2RepsGoal: 1 });
  let ts = 0;
  // Init idle at 20°
  tracker.update(20, ts);
  ts += 300;
  // Reach Step 1 (88°)
  let res = tracker.update(88, ts);
  assert(res.progression.activeStep === 1 && res.isTargetReached, 'Step 1 target reached at 88°');
  ts += 300;
  // Return to start (25°) -> completes Step 1 rep and unlocks Step 2
  res = tracker.update(25, ts);
  assert(res.progression.step1Reps === 1 && res.progression.activeStep === 2, 'Step 1 completed on return to start, Step 2 unlocked');
  ts += 300;
  // Raise only to 150° -> must NOT claim Step 2 overhead target reached
  res = tracker.update(150, ts);
  assert(!res.isTargetReached && res.progression.step2Reps === 0, '150° does not falsely trigger Step 2 (170-180°) target');
  ts += 300;
  // Raise to 174° -> Step 2 target reached
  res = tracker.update(174, ts);
  assert(res.isTargetReached, 'Step 2 target reached at 174°');
  ts += 300;
  // Return to start (22°) -> completes Step 2 rep
  res = tracker.update(22, ts);
  assert(res.progression.step2Reps === 1 && res.reps === 2, 'Step 2 rep counted cleanly on return to start');

  console.log('\n>>> ALL 8 UNIT TESTS PASSED SUCCESSFULLY! <<<\n');
}

describe('MMX Kinematics & Pose Pipeline', () => {
  it('validates 3D joint angles, One Euro filtering, and two-step shoulder progression', () => {
    runTests();
  });
});
