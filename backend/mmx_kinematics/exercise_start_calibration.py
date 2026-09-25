"""
MMX Exercise Start Calibration

Determines the session-specific START reference angle for a
single exercise attempt.

This is deliberately distinct from NeutralCalibration:

    NeutralCalibration:
        "What is the user's neutral joint position?"
        (posture-level baseline, not exercise-specific)

    ExerciseStartCalibration:
        "What joint angle does THIS exercise actually begin
         from, for THIS session?"

This component:

    - collects quality-checked angle samples
    - requires a configurable number of samples
    - verifies the collected samples are sufficiently stable
    - calculates a representative START angle (median)
    - exposes calibration progress/status
    - exposes the finalized start angle
    - supports reset()

This component intentionally does NOT:

    - modify ExerciseConfig
    - contain any repetition-detection logic
    - know about joints, exercises, or EMA/ROM/quality internals

It is scoped to a single runtime calibration session for a
single joint/exercise pairing. The caller (ExerciseAnalyzer,
in a later step) is responsible for feeding it already
quality-checked samples and for applying the finalized result
wherever it is needed.
"""

from statistics import median


class ExerciseStartCalibration:
    """
    Session-scoped calibration of the exercise-specific START
    reference angle.

    Samples are collected into a sliding window of size
    `required_samples`. Once the window is full, it is checked
    for stability (max - min spread <= stability_tolerance).
    If stable, the median of the window becomes the finalized
    start angle. If not stable, the oldest sample is dropped
    and collection continues, so a stable window is found once
    the underlying signal settles.
    """

    STATUS_COLLECTING = "COLLECTING"
    STATUS_FINALIZED = "FINALIZED"

    def __init__(
        self,
        required_samples=15,
        stability_tolerance=3.0,
    ):
        if required_samples < 1:
            raise ValueError(
                "required_samples must be >= 1"
            )

        if stability_tolerance < 0:
            raise ValueError(
                "stability_tolerance must be non-negative"
            )

        self.required_samples = int(
            required_samples
        )

        self.stability_tolerance = float(
            stability_tolerance
        )

        self.reset()

    # ========================================================
    # RESET
    # ========================================================

    def reset(self):
        """
        Clear all collected samples and any finalized result.
        """

        # Sliding window of accepted samples.
        self.samples = []

        self.start_angle = None
        self.finalized = False

    # ========================================================
    # ADD SAMPLE
    # ========================================================

    def add_sample(self, angle, valid=True):
        """
        Add one quality-checked measurement to the sliding
        window.

        Parameters
        ----------
        angle : float
            Measured joint angle. Should already have passed
            upstream measurement-quality validation.

        valid : bool
            Whether the caller considers this measurement
            valid. Invalid measurements are ignored.

        Returns
        -------
        bool
            True if the sample was accepted into the window.
        """

        if self.finalized:
            return False

        if not valid:
            return False

        if angle is None:
            return False

        try:
            angle = float(angle)
        except (TypeError, ValueError):
            return False

        self.samples.append(angle)

        if len(self.samples) > self.required_samples:
            # Slide the window forward.
            self.samples.pop(0)

        if len(self.samples) == self.required_samples:
            self._try_finalize()

        return True

    # ========================================================
    # STABILITY
    # ========================================================

    def _is_stable(self):
        """
        Check whether the current window is sufficiently
        stable to be treated as a representative START angle.
        """

        if len(self.samples) < self.required_samples:
            return False

        spread = max(self.samples) - min(self.samples)

        return spread <= self.stability_tolerance

    def is_stable(self):
        """
        Public stability check on the current window.
        """

        return self._is_stable()

    # ========================================================
    # FINALIZE
    # ========================================================

    def _try_finalize(self):
        """
        Attempt to finalize calibration from the current
        window, if it is stable.
        """

        if self._is_stable():
            self.start_angle = float(
                median(self.samples)
            )
            self.finalized = True

    # ========================================================
    # STATUS
    # ========================================================

    def is_ready(self):
        """
        Whether the sliding window is full (has enough
        samples to evaluate stability). Does NOT imply the
        window is stable or that calibration is finalized.
        """

        return len(self.samples) >= self.required_samples

    def is_finalized(self):
        """
        Whether a representative START angle has been
        determined.
        """

        return self.finalized

    def get_start_angle(self):
        """
        Return the finalized START angle, or None if
        calibration has not yet completed.
        """

        return self.start_angle

    def get_progress(self):
        """
        Return a snapshot of calibration progress, suitable
        for UI/XR display.
        """

        current_spread = None

        if self.samples:
            current_spread = (
                max(self.samples)
                - min(self.samples)
            )

        return {
            "status": (
                self.STATUS_FINALIZED
                if self.finalized
                else self.STATUS_COLLECTING
            ),
            "collected": len(self.samples),
            "required": self.required_samples,
            "window_full": self.is_ready(),
            "stable": (
                self._is_stable()
                if self.is_ready()
                else False
            ),
            "finalized": self.finalized,
            "current_spread": current_spread,
            "stability_tolerance": (
                self.stability_tolerance
            ),
            "start_angle": self.start_angle,
        }

    def __repr__(self):
        return (
            "ExerciseStartCalibration("
            f"required_samples={self.required_samples}, "
            f"stability_tolerance="
            f"{self.stability_tolerance}, "
            f"finalized={self.finalized}, "
            f"start_angle={self.start_angle}"
            ")"
        )
