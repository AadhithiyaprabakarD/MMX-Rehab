/**
 * Phase 2 Unit Tests:
 * - OneEuroFilter3D single-frame outlier rejection & smooth normal recovery
 * - JointAngleFilter 0° deadband enforcement (hasDisplayed flag)
 */
import { describe, it } from 'vitest';
import { OneEuroFilter3D, JointAngleFilter } from '../oneEuroFilter';

function assert(condition: boolean, message: string) {
  if (!condition) {
    throw new Error(`FAIL: ${message}`);
  }
  console.log(`PASS: ${message}`);
}

export function runPhase2Tests() {
  console.log('\n=== RUNNING PHASE 2 FILTER INTEGRITY TESTS ===\n');

  // 1. OneEuroFilter3D rejects 1-frame spike and recovers smoothly without snapping/resetting
  {
    const f = new OneEuroFilter3D({ minCutoff: 1.0, beta: 0.05, dCutoff: 1.0 });
    const p1 = f.filter({ x: 0.5, y: 0.5, z: 0, visibility: 0.9 }, 1000, 0.25, 0.35);
    const p2 = f.filter({ x: 0.5, y: 0.5, z: 0, visibility: 0.9 }, 1033, 0.25, 0.35);
    assert(Math.abs(p2.x - 0.5) < 0.01, 'Baseline point stabilized at 0.5');

    // Single-frame jump spike (+0.5 > maxJump 0.25) -> held at p2
    const spike = f.filter({ x: 1.0, y: 0.5, z: 0, visibility: 0.9 }, 1066, 0.25, 0.35);
    assert(Math.abs(spike.x - p2.x) < 1e-6, 'Single-frame spike held at previous valid point');

    // Next frame returns to 0.52 (within maxJump) -> filters smoothly without snapping/resetting
    const recover = f.filter({ x: 0.52, y: 0.5, z: 0, visibility: 0.9 }, 1100, 0.25, 0.35);
    assert(recover.x > 0.5 && recover.x < 0.52, `Normal recovery filtered smoothly (got ${recover.x.toFixed(4)})`);
    void p1;
  }

  // 2. JointAngleFilter deadband holds when displayedAngle === 0
  {
    const jf = new JointAngleFilter(0.35);
    const r0 = jf.process(0.0, 1000);
    assert(r0.display === 0, 'Initial 0° is displayed');

    // 0.2° jitter around 0° must be suppressed by 0.35° deadband
    const r1 = jf.process(0.2, 1033);
    assert(r1.display === 0, `0.2° jitter around 0° suppressed by deadband (got ${r1.display})`);

    // Real 2.0° motion passes deadband
    const r2 = jf.process(2.0, 1066);
    assert(r2.display > 0, `Real 2.0° movement updates display beyond 0° (got ${r2.display})`);
  }

  console.log('\n>>> ALL PHASE 2 FILTER INTEGRITY TESTS PASSED! <<<\n');
}

describe('Phase 2 Filter Integrity', () => {
  it('rejects single-frame outliers and enforces 0-degree deadband correctly', () => {
    runPhase2Tests();
  });
});
