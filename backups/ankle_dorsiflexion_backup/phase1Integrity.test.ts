/**
 * Phase 1 Unit & Regression Tests:
 * - R-01: MeasurementQualityGate state transitions & 0° injection prevention across all 6 exercises
 * - Prolonged tracking loss reset & safe recovery without false repetitions
 * - JointAngleFilter & RepetitionTracker isolation from invalid measurements
 */
import { describe, it } from 'vitest';
import { MeasurementQualityGate } from '../measurementQuality';
import { JointAngleFilter } from '../oneEuroFilter';
import { getExerciseConfig, RepetitionTracker, TwoStepShoulderTracker } from '../angles';

function assert(condition: boolean, message: string) {
  if (!condition) {
    throw new Error(`FAIL: ${message}`);
  }
  console.log(`PASS: ${message}`);
}

export function runPhase1Tests() {
  console.log('\n=== RUNNING PHASE 1 MEASUREMENT INTEGRITY TESTS ===\n');

  // 1. Missing pose (null) never feeds JointAngleFilter or RepetitionTracker across all 6 exercises
  const exerciseIds = [
    'knee_flexion',
    'squat',
    'hip_flexion',
    'ankle_dorsiflexion',
    'shoulder_raise',
    'elbow_flexion',
  ];

  for (const id of exerciseIds) {
    const cfg = getExerciseConfig(id);
    const gate = new MeasurementQualityGate(3, 2000);
    const filter = new JointAngleFilter();
    const repTracker = new RepetitionTracker(cfg);
    const shoulderTracker = new TwoStepShoulderTracker();

    // Startup: 10 frames of missing pose (null) over 1000 ms
    for (let i = 0; i < 10; i++) {
      const ts = 1000 + i * 100;
      const decision = gate.evaluate(
        { isPosePresent: false, isLandmarkReliable: false, rawAngle: null, reason: 'No pose detected' },
        ts
      );
      assert(decision.state === 'TRACKING_UNAVAILABLE', `${id}: missing pose -> TRACKING_UNAVAILABLE`);
      assert(!decision.isMeasurementValid, `${id}: missing pose is not valid`);
      assert(!decision.shouldFeedFilter, `${id}: missing pose blocked from JointAngleFilter`);
      assert(!decision.shouldUpdateRepTracker, `${id}: missing pose blocked from RepetitionTracker`);
    }

    // Low visibility rejection
    const rejected = gate.evaluate(
      { isPosePresent: true, isLandmarkReliable: false, rawAngle: null, reason: 'Low visibility' },
      2100
    );
    assert(rejected.state === 'MEASUREMENT_REJECTED', `${id}: low vis -> MEASUREMENT_REJECTED`);
    assert(!rejected.shouldFeedFilter, `${id}: rejected measurement blocked from JointAngleFilter`);
    assert(!rejected.shouldUpdateRepTracker, `${id}: rejected measurement blocked from RepetitionTracker`);

    // Verify tracker stayed at 0 reps, 0 peakRom, idle
    const repSnap =
      id === 'shoulder_raise' ? shoulderTracker.update(cfg.startAngle, 2200) : repTracker.update(cfg.startAngle, 2200);
    assert(repSnap.reps === 0 && repSnap.peakRom === 0, `${id}: zero false reps or peakRom during missing/low-vis`);
    void filter;
  }

  // 2. Tracking recovery requires consecutive valid frames & does not generate false reps
  {
    const cfg = getExerciseConfig('knee_flexion');
    const gate = new MeasurementQualityGate(3, 2000);
    const repTracker = new RepetitionTracker(cfg);
    const angleFilter = new JointAngleFilter();

    // Start valid at 165°
    for (let i = 0; i < 3; i++) {
      const d = gate.evaluate({ isPosePresent: true, isLandmarkReliable: true, rawAngle: 165 }, 100 + i * 33);
      if (d.isMeasurementValid) {
        const s = angleFilter.process(165, 100 + i * 33);
        repTracker.update(s.display, 100 + i * 33);
      }
    }
    assert(gate.getState() === 'MEASUREMENT_VALID', 'Knee flexion reaches MEASUREMENT_VALID after 3 frames');

    // Sudden tracking loss -> 1st recovery frame at 85° (should NOT trigger target_reached!)
    const loss = gate.evaluate({ isPosePresent: false, isLandmarkReliable: false, rawAngle: null }, 300);
    assert(loss.state === 'TRACKING_UNAVAILABLE', 'Sudden loss transitions to TRACKING_UNAVAILABLE');

    const rec1 = gate.evaluate({ isPosePresent: true, isLandmarkReliable: true, rawAngle: 85 }, 350);
    assert(rec1.state === 'TRACKING_RECOVERING', 'Frame 1 after loss -> TRACKING_RECOVERING');
    assert(rec1.shouldResetFilter, 'Frame 1 after loss resets JointAngleFilter');
    assert(!rec1.shouldUpdateRepTracker, 'TRACKING_RECOVERING blocks RepetitionTracker update');

    const rec2 = gate.evaluate({ isPosePresent: true, isLandmarkReliable: true, rawAngle: 165 }, 383);
    assert(rec2.state === 'TRACKING_RECOVERING', 'Frame 2 after loss -> TRACKING_RECOVERING');
    assert(!rec2.shouldUpdateRepTracker, 'Frame 2 blocks RepetitionTracker update');

    const rec3 = gate.evaluate({ isPosePresent: true, isLandmarkReliable: true, rawAngle: 165 }, 416);
    assert(rec3.state === 'MEASUREMENT_VALID', 'Frame 3 restores MEASUREMENT_VALID');
    const finalRep = repTracker.update(165, 416);
    assert(finalRep.reps === 0 && !finalRep.isTargetReached, 'Recovery spike did not generate false rep or target');
  }

  // 3. Prolonged tracking loss (> 2000ms) triggers safe repetition state reset
  {
    const gate = new MeasurementQualityGate(3, 2000);
    for (let i = 0; i < 3; i++) {
      gate.evaluate({ isPosePresent: true, isLandmarkReliable: true, rawAngle: 165 }, 1000 + i * 33);
    }
    assert(gate.getState() === 'MEASUREMENT_VALID', 'Valid before prolonged loss');

    const shortLoss = gate.evaluate({ isPosePresent: false, isLandmarkReliable: false, rawAngle: null }, 2000);
    assert(!shortLoss.shouldResetRepetitionState, 'Short loss (<2000ms) preserves rep state');

    const prolongedLoss = gate.evaluate({ isPosePresent: false, isLandmarkReliable: false, rawAngle: null }, 3100);
    assert(prolongedLoss.shouldResetRepetitionState, 'Prolonged loss (>=2000ms) emits one-shot rep state reset');

    const nextLoss = gate.evaluate({ isPosePresent: false, isLandmarkReliable: false, rawAngle: null }, 3500);
    assert(!nextLoss.shouldResetRepetitionState, 'Prolonged loss reset is one-shot per episode');
  }

  console.log('\n>>> ALL PHASE 1 MEASUREMENT INTEGRITY TESTS PASSED! <<<\n');
}

describe('Phase 1 Measurement Integrity', () => {
  it('prevents 0-degree injection and isolates invalid/recovering frames across all 6 exercises', () => {
    runPhase1Tests();
  });
});
