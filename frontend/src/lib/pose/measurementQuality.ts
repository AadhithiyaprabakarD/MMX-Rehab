import type { MeasurementValidityState } from './types';

export interface MeasurementQualityInput {
  isPosePresent: boolean;
  isLandmarkReliable: boolean;
  rawAngle: number | null;
  reason?: string;
}

export interface MeasurementQualityDecision {
  state: MeasurementValidityState;
  isMeasurementValid: boolean;
  shouldFeedFilter: boolean;
  shouldResetFilter: boolean;
  shouldUpdateRepTracker: boolean;
  shouldResetRepetitionState: boolean;
  invalidReason?: string;
}

/**
 * Explicit Measurement-Quality State Machine (R-01).
 *
 * Prevents missing, occluded, or recovering pose frames from injecting 0° or
 * stale angles into JointAngleFilter, RepetitionTracker, or Peak ROM.
 */
export class MeasurementQualityGate {
  private state: MeasurementValidityState = 'TRACKING_UNAVAILABLE';
  private consecutiveValidFrames = 0;
  private lastValidTimeMs: number | null = null;
  private lossResetEmitted = false;
  private readonly recoveryFramesRequired: number;
  private readonly prolongedLossMs: number;

  constructor(recoveryFramesRequired = 3, prolongedLossMs = 2000) {
    this.recoveryFramesRequired = Math.max(1, recoveryFramesRequired);
    this.prolongedLossMs = Math.max(250, prolongedLossMs);
  }

  reset(): void {
    this.state = 'TRACKING_UNAVAILABLE';
    this.consecutiveValidFrames = 0;
    this.lastValidTimeMs = null;
    this.lossResetEmitted = false;
  }

  getState(): MeasurementValidityState {
    return this.state;
  }

  evaluate(input: MeasurementQualityInput, timestampMs: number): MeasurementQualityDecision {
    if (!input.isPosePresent) {
      this.consecutiveValidFrames = 0;
      this.state = 'TRACKING_UNAVAILABLE';
      const shouldResetRepetitionState = this.checkProlongedLoss(timestampMs);
      return {
        state: this.state,
        isMeasurementValid: false,
        shouldFeedFilter: false,
        shouldResetFilter: false,
        shouldUpdateRepTracker: false,
        shouldResetRepetitionState,
        invalidReason: input.reason || 'No pose detected',
      };
    }

    if (!input.isLandmarkReliable || input.rawAngle === null || !Number.isFinite(input.rawAngle)) {
      this.consecutiveValidFrames = 0;
      this.state = 'MEASUREMENT_REJECTED';
      const shouldResetRepetitionState = this.checkProlongedLoss(timestampMs);
      return {
        state: this.state,
        isMeasurementValid: false,
        shouldFeedFilter: false,
        shouldResetFilter: false,
        shouldUpdateRepTracker: false,
        shouldResetRepetitionState,
        invalidReason: input.reason || 'Landmark confidence below threshold',
      };
    }

    // Valid raw landmark measurement arrived
    const wasInvalidOrUnavailable =
      this.state === 'TRACKING_UNAVAILABLE' || this.state === 'MEASUREMENT_REJECTED';

    this.consecutiveValidFrames += 1;
    const shouldResetFilter = wasInvalidOrUnavailable && this.consecutiveValidFrames === 1;

    if (this.state !== 'MEASUREMENT_VALID' && this.consecutiveValidFrames < this.recoveryFramesRequired) {
      this.state = 'TRACKING_RECOVERING';
      return {
        state: this.state,
        isMeasurementValid: false,
        shouldFeedFilter: true,
        shouldResetFilter,
        shouldUpdateRepTracker: false,
        shouldResetRepetitionState: false,
        invalidReason: `Stabilizing tracking (${this.consecutiveValidFrames}/${this.recoveryFramesRequired})`,
      };
    }

    this.state = 'MEASUREMENT_VALID';
    this.lastValidTimeMs = timestampMs;
    this.lossResetEmitted = false;

    return {
      state: 'MEASUREMENT_VALID',
      isMeasurementValid: true,
      shouldFeedFilter: true,
      shouldResetFilter,
      shouldUpdateRepTracker: true,
      shouldResetRepetitionState: false,
    };
  }

  private checkProlongedLoss(timestampMs: number): boolean {
    if (
      this.lastValidTimeMs !== null &&
      !this.lossResetEmitted &&
      timestampMs - this.lastValidTimeMs >= this.prolongedLossMs
    ) {
      this.lossResetEmitted = true;
      return true;
    }
    return false;
  }
}
