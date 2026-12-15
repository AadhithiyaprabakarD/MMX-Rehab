/**
 * MMX Phase 6: Real-Time Exercise Biofeedback & Compensation Detector
 *
 * Analyzes filtered MediaPipe landmarks and joint angle velocity to detect
 * common compensatory movement patterns and compute an algorithmic form-quality score.
 */

import type { LandmarkPoint, ExerciseDefinitionConfig } from './types.ts';

export interface BiofeedbackResult {
  deviationDetected: boolean;
  deviationMessage?: string;
  formQuality: number; // 0..100 algorithmic smoothness & alignment score
}

export class ExerciseBiofeedbackAnalyzer {
  private qualityScore = 98;
  private prevAngle: number | null = null;
  private prevTimestamp: number | null = null;

  reset(): void {
    this.qualityScore = 98;
    this.prevAngle = null;
    this.prevTimestamp = null;
  }

  analyze(
    imageLandmarks: LandmarkPoint[],
    config: ExerciseDefinitionConfig,
    currentAngle: number,
    timestampMs: number
  ): BiofeedbackResult {
    let deviationDetected = false;
    let deviationMessage: string | undefined;

    const lShoulder = imageLandmarks[11];
    const rShoulder = imageLandmarks[12];
    const lElbow = imageLandmarks[13];
    const rElbow = imageLandmarks[14];
    const lHip = imageLandmarks[23];
    const rHip = imageLandmarks[24];
    const lKnee = imageLandmarks[25];
    const rKnee = imageLandmarks[26];
    const lAnkle = imageLandmarks[27];
    const rAnkle = imageLandmarks[28];

    const shoulderWidth =
      lShoulder && rShoulder && (lShoulder.visibility ?? 0) >= 0.4 && (rShoulder.visibility ?? 0) >= 0.4
        ? Math.max(0.08, Math.hypot(rShoulder.x - lShoulder.x, rShoulder.y - lShoulder.y))
        : 0.25;

    // 1. Exercise-specific compensation checks
    if (config.id === 'shoulder_raise') {
      if (lShoulder && rShoulder && (lShoulder.visibility ?? 0) >= 0.45 && (rShoulder.visibility ?? 0) >= 0.45) {
        const yDiff =
          config.side === 'left'
            ? rShoulder.y - lShoulder.y
            : lShoulder.y - rShoulder.y;
        // Above 105° (Step 2 overhead elevation), natural scapulohumeral upward rotation
        // elevates the active shoulder slightly; use a biomechanically appropriate threshold.
        const isOverheadPhase = currentAngle > 105;
        const shrugThreshold = isOverheadPhase
          ? Math.max(0.065, shoulderWidth * 0.30)
          : Math.max(0.04, shoulderWidth * 0.18);

        if (yDiff > shrugThreshold) {
          deviationDetected = true;
          deviationMessage = 'SCAPULAR SHRUG: Relax trapezius; do not hike your shoulder';
        }
        // Check lateral torso lean using shoulder-line tilt or shoulder-mid vs hip-mid offset
        if (!deviationDetected) {
          const shoulderTilt = Math.abs(lShoulder.y - rShoulder.y);
          const hipMidAvailable = lHip && rHip && (lHip.visibility ?? 0) >= 0.40 && (rHip.visibility ?? 0) >= 0.40;
          const trunkLeanX = hipMidAvailable
            ? Math.abs((lShoulder.x + rShoulder.x) / 2 - (lHip.x + rHip.x) / 2)
            : 0;
          const tiltThreshold = isOverheadPhase
            ? Math.max(0.065, shoulderWidth * 0.30)
            : Math.max(0.045, shoulderWidth * 0.22);
          const leanXThreshold = Math.max(0.075, shoulderWidth * 0.35);

          if (shoulderTilt > tiltThreshold || trunkLeanX > leanXThreshold) {
            deviationDetected = true;
            deviationMessage = 'TORSO LEAN: Keep your trunk upright; avoid leaning sideways';
          }
        }
      }
    } else if (config.id === 'elbow_flexion') {
      const shoulder = config.side === 'left' ? lShoulder : rShoulder;
      const elbow = config.side === 'left' ? lElbow : rElbow;
      if (shoulder && elbow && (shoulder.visibility ?? 0) >= 0.45 && (elbow.visibility ?? 0) >= 0.45) {
        // Scale-invariant humeral drift check: measure upper-arm tilt from vertical
        // so close-to-camera or angled views do not falsely trigger drift.
        const dx = Math.abs(elbow.x - shoulder.x);
        const dy = elbow.y - shoulder.y;
        const upperArmLen = Math.hypot(dx, dy);
        if (upperArmLen > 0.05) {
          const upperArmTiltDeg = (Math.atan2(dx, Math.max(1e-4, dy)) * 180) / Math.PI;
          if (dy <= 0 || upperArmTiltDeg > 32) {
            deviationDetected = true;
            deviationMessage = 'HUMERAL DRIFT: Keep your upper arm pinned close to your side';
          }
        }
      }
    } else if (config.id === 'squat') {
      if (
        lKnee && rKnee && lAnkle && rAnkle &&
        (lKnee.visibility ?? 0) >= 0.4 && (rKnee.visibility ?? 0) >= 0.4 &&
        (lAnkle.visibility ?? 0) >= 0.4 && (rAnkle.visibility ?? 0) >= 0.4
      ) {
        const kneeSpan = Math.abs(lKnee.x - rKnee.x);
        const ankleSpan = Math.abs(lAnkle.x - rAnkle.x);
        // Medial knee collapse (valgus) when squatting
        if (ankleSpan > 0.06 && kneeSpan < ankleSpan * 0.72) {
          deviationDetected = true;
          deviationMessage = 'KNEE VALGUS: Push knees outward in line with your toes';
        }
      }
    } else if (config.id === 'hip_flexion') {
      const shoulder = config.side === 'left' ? lShoulder : rShoulder;
      const hip = config.side === 'left' ? lHip : rHip;
      if (shoulder && hip && (shoulder.visibility ?? 0) >= 0.4 && (hip.visibility ?? 0) >= 0.4) {
        if (Math.abs(shoulder.x - hip.x) > Math.max(0.12, shoulderWidth * 0.55)) {
          deviationDetected = true;
          deviationMessage = 'TRUNK LEAN: Keep your spine upright without leaning back';
        }
      }
    }

    // 2. Smoothness & angular velocity form quality
    let isJerky = false;
    if (this.prevAngle !== null && this.prevTimestamp !== null) {
      const dtSec = Math.max(0.03, (timestampMs - this.prevTimestamp) / 1000);
      const angularSpeedDegPerSec = Math.abs(currentAngle - this.prevAngle) / dtSec;
      // Controlled rehab pace is typically < 180 deg/s
      if (angularSpeedDegPerSec > 260) {
        isJerky = true;
        if (!deviationDetected) {
          deviationDetected = true;
          deviationMessage = 'PACE TOO FAST: Slow down and control the movement';
        }
      }
    }
    this.prevAngle = currentAngle;
    this.prevTimestamp = timestampMs;

    if (deviationDetected || isJerky) {
      this.qualityScore = Math.max(65, this.qualityScore - 1.5);
    } else {
      this.qualityScore = Math.min(99, this.qualityScore + 0.4);
    }

    return {
      deviationDetected,
      deviationMessage,
      formQuality: Math.round(this.qualityScore),
    };
  }
}
