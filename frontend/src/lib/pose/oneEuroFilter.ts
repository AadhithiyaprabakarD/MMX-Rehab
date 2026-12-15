/**
 * One Euro Filter for 3D Keypoints & Joint Angles
 * Reference: Casiez, Roussel, Vogel (CHI 2012)
 *
 * Characteristics:
 * - Heavy low-pass filtering at low speeds (kills high-frequency camera jitter)
 * - Minimal filtering at high speeds (zero-lag dynamic responsiveness)
 */

import type { LandmarkPoint, OneEuroParams } from './types.ts';

/** Single-dimension exponential smoothing low-pass filter */
class LowPassFilter {
  private y: number | null = null;
  private s: number | null = null;

  reset(): void {
    this.y = null;
    this.s = null;
  }

  filter(value: number, alpha: number): number {
    if (this.y === null) {
      this.s = value;
      this.y = value;
      return value;
    }
    this.s = alpha * value + (1.0 - alpha) * this.s!;
    this.y = this.s;
    return this.y;
  }

  hasLast(): boolean {
    return this.y !== null;
  }

  last(): number {
    return this.y ?? 0;
  }
}

/** 1D One Euro Filter with dynamic timestamp-based dt */
export class OneEuroFilter1D {
  private xFilter = new LowPassFilter();
  private dxFilter = new LowPassFilter();
  private lastTime: number | null = null;

  public minCutoff: number;
  public beta: number;
  public dCutoff: number;

  constructor(minCutoff = 1.0, beta = 0.05, dCutoff = 1.0) {
    this.minCutoff = minCutoff;
    this.beta = beta;
    this.dCutoff = dCutoff;
  }

  reset(): void {
    this.xFilter.reset();
    this.dxFilter.reset();
    this.lastTime = null;
  }

  private alpha(cutoff: number, dt: number): number {
    const tau = 1.0 / (2.0 * Math.PI * cutoff);
    return 1.0 / (1.0 + tau / dt);
  }

  filter(value: number, timestampMs: number): number {
    if (this.lastTime === null) {
      this.lastTime = timestampMs;
      return this.xFilter.filter(value, 1.0);
    }

    const dt = Math.max(0.001, (timestampMs - this.lastTime) / 1000.0);
    this.lastTime = timestampMs;

    // Filter the derivative (speed estimation)
    const prevX = this.xFilter.hasLast() ? this.xFilter.last() : value;
    const dx = (value - prevX) / dt;
    const edx = this.dxFilter.filter(dx, this.alpha(this.dCutoff, dt));

    // Dynamic cutoff based on speed
    const cutoff = this.minCutoff + this.beta * Math.abs(edx);
    return this.xFilter.filter(value, this.alpha(cutoff, dt));
  }
}

/** 3D Keypoint One Euro Filter (x, y, z filtered independently with synchronized dt) */
export class OneEuroFilter3D {
  private x = new OneEuroFilter1D(1.2, 8.0, 1.0);
  private y = new OneEuroFilter1D(1.2, 8.0, 1.0);
  private z = new OneEuroFilter1D(1.2, 8.0, 1.0);
  private lastGoodPoint: LandmarkPoint | null = null;
  private lastVisibleTime: number = 0;
  private consecutiveOutliers: number = 0;

  constructor(params?: Partial<OneEuroParams>) {
    this.setParams(params?.minCutoff ?? 1.2, params?.beta ?? 8.0, params?.dCutoff ?? 1.0);
  }

  setParams(minCutoff: number, beta: number, dCutoff: number): void {
    this.x.minCutoff = minCutoff;
    this.x.beta = beta;
    this.x.dCutoff = dCutoff;

    this.y.minCutoff = minCutoff;
    this.y.beta = beta;
    this.y.dCutoff = dCutoff;

    this.z.minCutoff = minCutoff;
    this.z.beta = beta;
    this.z.dCutoff = dCutoff;
  }

  reset(): void {
    this.x.reset();
    this.y.reset();
    this.z.reset();
    this.lastGoodPoint = null;
    this.lastVisibleTime = 0;
    this.consecutiveOutliers = 0;
  }

  filter(point: LandmarkPoint, timestampMs: number, maxJump = 0.65, minVisibility = 0.45): LandmarkPoint {
    const isVisible = (point.visibility ?? 1.0) >= minVisibility;

    // Outlier rejection & visibility hold (up to 150 ms)
    if (!isVisible) {
      if (this.lastGoodPoint && timestampMs - this.lastVisibleTime <= 150) {
        // Hold last known position during transient occlusions to prevent jumping
        return {
          ...this.lastGoodPoint,
          visibility: Math.max(0, this.lastGoodPoint.visibility - ((timestampMs - this.lastVisibleTime) / 150) * 0.4),
        };
      }
      return point;
    }

    // Outlier jump check: reject single-frame teleportation spikes, snap immediately on frame 2 if jump persists
    if (this.lastGoodPoint) {
      const dist = Math.hypot(point.x - this.lastGoodPoint.x, point.y - this.lastGoodPoint.y);
      if (dist > maxJump) {
        if (this.consecutiveOutliers < 1) {
          this.consecutiveOutliers += 1;
          return this.lastGoodPoint;
        }
        // Real movement persisted — reset filter state so it snaps cleanly without lag
        this.x.reset();
        this.y.reset();
        this.z.reset();
      }
    }
    this.consecutiveOutliers = 0;

    const fx = this.x.filter(point.x, timestampMs);
    const fy = this.y.filter(point.y, timestampMs);
    const fz = this.z.filter(point.z, timestampMs);

    const filtered: LandmarkPoint = {
      x: fx,
      y: fy,
      z: fz,
      visibility: point.visibility,
      presence: point.presence,
    };

    this.lastGoodPoint = filtered;
    this.lastVisibleTime = timestampMs;
    return filtered;
  }
}

/** Stream filter for all 33 MediaPipe Landmarks */
export class LandmarkStreamFilter {
  private filters: OneEuroFilter3D[] = [];
  private params: OneEuroParams = { minCutoff: 1.2, beta: 8.0, dCutoff: 1.0 };

  constructor(params?: Partial<OneEuroParams>) {
    if (params) {
      this.params = { ...this.params, ...params };
    }
    for (let i = 0; i < 33; i++) {
      this.filters.push(new OneEuroFilter3D(this.params));
    }
  }

  updateParams(params: Partial<OneEuroParams>): void {
    this.params = { ...this.params, ...params };
    this.filters.forEach((f) => f.setParams(this.params.minCutoff, this.params.beta, this.params.dCutoff));
  }

  getParams(): OneEuroParams {
    return { ...this.params };
  }

  reset(): void {
    this.filters.forEach((f) => f.reset());
  }

  filterLandmarks(landmarks: LandmarkPoint[], timestampMs: number, maxJump = 0.65, minVisibility = 0.45): LandmarkPoint[] {
    return landmarks.map((lm, idx) => {
      const f = this.filters[idx];
      return f ? f.filter(lm, timestampMs, maxJump, minVisibility) : lm;
    });
  }
}

/** Lightweight One Euro filter for final joint angle with display deadband */
export class JointAngleFilter {
  private filter = new OneEuroFilter1D(2.5, 0.08, 1.0);
  private displayedAngle: number = 0;
  private hasDisplayed: boolean = false;
  private deadbandDeg: number = 0.35; // Prevents digit flicker when stationary without hiding 2-3° real motion

  constructor(deadband = 0.35) {
    this.deadbandDeg = deadband;
  }

  reset(): void {
    this.filter.reset();
    this.displayedAngle = 0;
    this.hasDisplayed = false;
  }

  process(rawAngle: number, timestampMs: number): { filtered: number; display: number } {
    const filtered = this.filter.filter(rawAngle, timestampMs);

    // Apply display deadband (using hasDisplayed so 0° never bypasses deadband)
    if (!this.hasDisplayed || Math.abs(filtered - this.displayedAngle) >= this.deadbandDeg) {
      this.displayedAngle = Math.round(filtered * 10) / 10;
      this.hasDisplayed = true;
    }

    return {
      filtered: Math.round(filtered * 10) / 10,
      display: this.displayedAngle,
    };
  }
}
