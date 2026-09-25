"""
MMX Measurement Quality

Validates incoming joint-angle measurements before they are
passed to downstream processing.

The checker performs:

    1. Missing-value validation
    2. Finite-value validation
    3. Anatomical angle-range validation
    4. Frame-to-frame continuity checking
    5. Stable-transition recovery
    6. Detection-gap / reacquisition protection

A sudden angle change is initially treated as suspicious.

If the new angle remains consistent for consecutive frames,
the checker accepts that the subject has moved to a new stable
position.

After a prolonged pose-detection gap, the checker enters
reacquisition mode. Measurements must remain stable before
normal downstream processing resumes.

This behavior is generic and applies to any joint/exercise.
"""

import math


class MeasurementQualityChecker:

    def __init__(
        self,
        min_angle=0.0,
        max_angle=180.0,
        max_angle_change=45.0,
        recovery_frames=2,
        recovery_tolerance=5.0,
        max_missing_frames=5,
    ):
        """
        Parameters
        ----------
        min_angle:
            Minimum valid joint angle.

        max_angle:
            Maximum valid joint angle.

        max_angle_change:
            Maximum normal frame-to-frame change.

        recovery_frames:
            Number of consecutive consistent measurements
            required to confirm a new stable angle.

        recovery_tolerance:
            Maximum difference allowed between candidate
            measurements during recovery.

        max_missing_frames:
            Number of consecutive missing measurements allowed
            before the checker enters reacquisition mode.
        """

        if min_angle >= max_angle:
            raise ValueError(
                "min_angle must be smaller than max_angle"
            )

        if max_angle_change <= 0:
            raise ValueError(
                "max_angle_change must be positive"
            )

        if recovery_frames < 1:
            raise ValueError(
                "recovery_frames must be >= 1"
            )

        if recovery_tolerance < 0:
            raise ValueError(
                "recovery_tolerance must be non-negative"
            )

        if max_missing_frames < 1:
            raise ValueError(
                "max_missing_frames must be >= 1"
            )

        self.min_angle = float(min_angle)
        self.max_angle = float(max_angle)
        self.max_angle_change = float(max_angle_change)
        self.recovery_frames = int(recovery_frames)
        self.recovery_tolerance = float(recovery_tolerance)
        self.max_missing_frames = int(max_missing_frames)

        self.previous_angle = None
        self.candidate_angle = None
        self.candidate_counter = 0

        # Number of consecutive missing measurements.
        self.missing_frame_count = 0

        # True after a prolonged detection gap until stable
        # measurements have been reacquired.
        self.reacquiring = False

    # ========================================================
    # RESET
    # ========================================================

    def reset(self):
        self.previous_angle = None
        self.candidate_angle = None
        self.candidate_counter = 0
        self.missing_frame_count = 0
        self.reacquiring = False

    # ========================================================
    # FINITE CHECK
    # ========================================================

    @staticmethod
    def _is_finite(value):
        try:
            return math.isfinite(float(value))
        except (TypeError, ValueError):
            return False

    # ========================================================
    # RANGE CHECK
    # ========================================================

    def _is_in_range(self, angle):
        return (
            self.min_angle
            <= angle
            <= self.max_angle
        )

    # ========================================================
    # RECOVERY RESET
    # ========================================================

    def _reset_candidate(self):
        self.candidate_angle = None
        self.candidate_counter = 0

    # ========================================================
    # RECOVERY UPDATE
    # ========================================================

    def _update_candidate(self, angle):

        if self.candidate_angle is None:
            self.candidate_angle = angle
            self.candidate_counter = 1
            return False

        difference = abs(
            angle - self.candidate_angle
        )

        if difference <= self.recovery_tolerance:
            self.candidate_counter += 1
        else:
            self.candidate_angle = angle
            self.candidate_counter = 1

        return (
            self.candidate_counter
            >= self.recovery_frames
        )

    # ========================================================
    # UPDATE
    # ========================================================

    def update(self, angle):

        # ----------------------------------------------------
        # Missing measurement
        # ----------------------------------------------------

        if angle is None:

            self.missing_frame_count += 1

            if (
                self.missing_frame_count
                >= self.max_missing_frames
            ):
                self.reacquiring = True
                self._reset_candidate()

            return {
                "valid": False,
                "angle": None,
                "reason": "missing_measurement",
                "change": None,
            }

        # ----------------------------------------------------
        # Numeric conversion
        # ----------------------------------------------------

        try:
            angle = float(angle)
        except (TypeError, ValueError):

            return {
                "valid": False,
                "angle": None,
                "reason": "non_numeric_measurement",
                "change": None,
            }

        # ----------------------------------------------------
        # Finite validation
        # ----------------------------------------------------

        if not self._is_finite(angle):

            return {
                "valid": False,
                "angle": None,
                "reason": "non_finite_measurement",
                "change": None,
            }

        # ----------------------------------------------------
        # Anatomical range
        # ----------------------------------------------------

        if not self._is_in_range(angle):

            return {
                "valid": False,
                "angle": angle,
                "reason": "angle_out_of_range",
                "change": None,
            }

        # ----------------------------------------------------
        # Prolonged-gap reacquisition
        #
        # Do NOT compare against the stale pre-gap angle.
        # Require consecutive stable measurements first.
        # ----------------------------------------------------

        if self.reacquiring:

            recovered = self._update_candidate(angle)

            if recovered:
                self.previous_angle = angle
                self.missing_frame_count = 0
                self.reacquiring = False
                self._reset_candidate()

                return {
                    "valid": True,
                    "angle": angle,
                    "reason": "stable_reacquisition",
                    "change": None,
                }

            return {
                "valid": False,
                "angle": angle,
                "reason": "reacquiring_after_gap",
                "change": None,
            }

        # ----------------------------------------------------
        # Measurement after a short gap
        #
        # Preserve previous behavior. The gap has not been
        # long enough to invalidate continuity.
        # ----------------------------------------------------

        self.missing_frame_count = 0

        # ----------------------------------------------------
        # First valid measurement
        # ----------------------------------------------------

        if self.previous_angle is None:

            self.previous_angle = angle
            self._reset_candidate()

            return {
                "valid": True,
                "angle": angle,
                "reason": None,
                "change": None,
            }

        # ----------------------------------------------------
        # Frame-to-frame change
        # ----------------------------------------------------

        change = abs(
            angle - self.previous_angle
        )

        # ----------------------------------------------------
        # Normal movement
        # ----------------------------------------------------

        if change <= self.max_angle_change:

            self.previous_angle = angle
            self._reset_candidate()

            return {
                "valid": True,
                "angle": angle,
                "reason": None,
                "change": change,
            }

        # ----------------------------------------------------
        # Suspicious jump
        # ----------------------------------------------------

        recovered = self._update_candidate(angle)

        if recovered:

            self.previous_angle = angle
            self._reset_candidate()

            return {
                "valid": True,
                "angle": angle,
                "reason": "stable_transition",
                "change": change,
            }

        # ----------------------------------------------------
        # Jump not yet confirmed
        # ----------------------------------------------------

        return {
            "valid": False,
            "angle": angle,
            "reason": "implausible_angle_change",
            "change": change,
        }

    # ========================================================
    # STATUS
    # ========================================================

    def get_status(self):

        return {
            "previous_angle": self.previous_angle,
            "candidate_angle": self.candidate_angle,
            "candidate_counter": self.candidate_counter,
            "min_angle": self.min_angle,
            "max_angle": self.max_angle,
            "max_angle_change": self.max_angle_change,
            "recovery_frames": self.recovery_frames,
            "recovery_tolerance": self.recovery_tolerance,
            "missing_frame_count": self.missing_frame_count,
            "max_missing_frames": self.max_missing_frames,
            "reacquiring": self.reacquiring,
        }
    