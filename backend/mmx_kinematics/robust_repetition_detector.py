"""
MMX Robust Bidirectional Repetition Detector

Detects complete exercise repetitions using:

    START -> TARGET -> RETURN -> START

Supports:

    increasing:
        low angle -> high angle -> low angle

    decreasing:
        high angle -> low angle -> high angle

The detector receives an already measured and preferably
filtered joint angle.

The detector does NOT calculate the joint angle.
"""


class RobustRepetitionDetector:

    VALID_DIRECTIONS = {
        "increasing",
        "decreasing",
    }

    VALID_STATES = {
        "START",
        "MOVING",
        "TARGET_REACHED",
        "RETURNING",
    }

    VALID_PHASES = {
        "WAIT_START",
        "MOVING_TO_TARGET",
        "TARGET_HOLD",
        "RETURNING_TO_START",
    }

    def __init__(
        self,
        start_angle,
        target_angle,
        tolerance=5.0,
        confirmation_frames=2,
        direction="increasing",
    ):
        if tolerance < 0:
            raise ValueError(
                "tolerance must be non-negative"
            )

        if confirmation_frames < 1:
            raise ValueError(
                "confirmation_frames must be >= 1"
            )

        if direction not in self.VALID_DIRECTIONS:
            raise ValueError(
                f"Invalid direction: {direction}"
            )

        self.start_angle = float(start_angle)
        self.target_angle = float(target_angle)
        self.tolerance = float(tolerance)
        self.confirmation_frames = int(
            confirmation_frames
        )
        self.direction = direction

        if direction == "increasing":
            if self.target_angle <= self.start_angle:
                raise ValueError(
                    "For increasing exercise, "
                    "target_angle must be greater than start_angle"
                )
        else:
            if self.target_angle >= self.start_angle:
                raise ValueError(
                    "For decreasing exercise, "
                    "target_angle must be smaller than start_angle"
                )

        self.reset()

    # =========================================================
    # RESET
    # =========================================================

    def reset(self):
        """
        Reset the complete repetition detector.
        """

        # Public state preserved for compatibility.
        self.state = "START"

        # Internal movement phase.
        self.phase = "WAIT_START"

        self.repetitions = 0

        self.minimum_angle = None
        self.maximum_angle = None
        self.last_angle = None

        self.target_counter = 0
        self.start_counter = 0

        self.target_reached = False
        self.return_phase_started = False

        # Used to verify that the movement is actually
        # travelling toward the target.
        self.previous_angle = None

    # =========================================================
    # RUNTIME START REFERENCE (additive)
    # =========================================================

    def set_start_angle(self, start_angle):
        """
        Update the runtime START reference angle.

        This is an additive method to support session-specific
        START calibration (see ExerciseStartCalibration). It
        does NOT alter the state machine's transition logic in
        `update()`.

        Only permitted while the detector has not yet begun
        tracking a repetition (phase == WAIT_START), so an
        in-progress repetition can never have its reference
        angle changed underneath it. This mirrors the same
        start/target ordering check performed in __init__.
        """

        if self.phase != "WAIT_START":
            raise RuntimeError(
                "start_angle can only be updated while the "
                "detector is in WAIT_START phase"
            )

        start_angle = float(start_angle)

        if self.direction == "increasing":
            if self.target_angle <= start_angle:
                raise ValueError(
                    "For increasing exercise, target_angle "
                    "must be greater than start_angle"
                )
        else:
            if self.target_angle >= start_angle:
                raise ValueError(
                    "For decreasing exercise, target_angle "
                    "must be smaller than start_angle"
                )

        self.start_angle = start_angle

    # =========================================================
    # ZONE DEFINITIONS
    # =========================================================

    def _is_start_zone(self, angle):
        """
        Determine whether the angle is inside the START zone.
        """

        if self.direction == "increasing":
            return (
                angle
                <= self.start_angle + self.tolerance
            )

        return (
            angle
            >= self.start_angle - self.tolerance
        )

    def _is_target_zone(self, angle):
        """
        Determine whether the angle is inside the TARGET zone.
        """

        if self.direction == "increasing":
            return (
                angle
                >= self.target_angle - self.tolerance
            )

        return (
            angle
            <= self.target_angle + self.tolerance
        )

    # =========================================================
    # MOVEMENT DIRECTION
    # =========================================================

    def _moving_toward_target(self, angle):
        """
        Check whether the current movement is generally
        progressing toward the target.

        A single frame is not required to move perfectly
        monotonically because real pose measurements contain
        noise.
        """

        if self.previous_angle is None:
            return True

        if self.direction == "increasing":
            return angle >= self.previous_angle

        return angle <= self.previous_angle

    # =========================================================
    # RANGE TRACKING
    # =========================================================

    def _update_range(self, angle):
        """
        Track observed minimum and maximum angle.
        """

        if self.minimum_angle is None:
            self.minimum_angle = angle
        else:
            self.minimum_angle = min(
                self.minimum_angle,
                angle
            )

        if self.maximum_angle is None:
            self.maximum_angle = angle
        else:
            self.maximum_angle = max(
                self.maximum_angle,
                angle
            )

    # =========================================================
    # UPDATE
    # =========================================================

    def update(self, angle):
        """
        Process one measured joint angle.

        Complete repetition:

            START
              ↓
            TARGET
              ↓
            START

        Returns the current detector status.
        """

        if angle is None:
            return self.get_status()

        try:
            angle = float(angle)
        except (TypeError, ValueError):
            return self.get_status()

        # Reject impossible numeric values.
        if not (-360.0 <= angle <= 360.0):
            return self.get_status()

        self.last_angle = angle

        self._update_range(angle)

        start_zone = self._is_start_zone(angle)
        target_zone = self._is_target_zone(angle)
        moving_toward_target = (
            self._moving_toward_target(angle)
        )

        # =====================================================
        # PHASE 1: WAIT FOR START
        # =====================================================

        if self.phase == "WAIT_START":

            self.state = "START"

            self.target_counter = 0

            # We first require the user to actually reach
            # the START region.
            #
            # Arming is deliberately a single-frame check.
            # confirmation_frames guards the two transitions
            # where a false positive would corrupt the count
            # (reaching TARGET, and completing the RETURN).
            # Requiring it here only causes the first
            # repetition to be dropped when the user begins
            # moving immediately after entering START.
            if start_zone:

                self.phase = "MOVING_TO_TARGET"
                self.start_counter = 0
                self.target_counter = 0

            else:
                self.start_counter = 0

        # =====================================================
        # PHASE 2: MOVING TO TARGET
        # =====================================================

        elif self.phase == "MOVING_TO_TARGET":

            # Still resting in START until the user actually
            # leaves the START zone.
            self.state = (
                "START"
                if start_zone
                else "MOVING"
            )

            self.start_counter = 0

            # Target reached.
            if target_zone:

                self.target_counter += 1

            else:

                self.target_counter = 0

            # Require consecutive target frames.
            if (
                self.target_counter
                >= self.confirmation_frames
            ):

                self.phase = "TARGET_HOLD"

                self.state = "TARGET_REACHED"

                self.target_reached = True

                self.return_phase_started = False

                self.target_counter = 0
                self.start_counter = 0

            # If the user moves back toward START before
            # reaching TARGET, remain in this phase.
            elif not moving_toward_target:

                # Do not reset completely. Real movement can
                # contain small frame-to-frame reversals.
                self.target_counter = 0

        # =====================================================
        # PHASE 3: TARGET HOLD
        # =====================================================

        elif self.phase == "TARGET_HOLD":

            self.state = "TARGET_REACHED"

            self.target_counter = 0

            # Once target has been reached, any movement
            # away from target begins the return phase.
            if self.direction == "increasing":

                if angle < (
                    self.target_angle
                    - self.tolerance
                ):
                    self.phase = "RETURNING_TO_START"
                    self.return_phase_started = True

            else:

                if angle > (
                    self.target_angle
                    + self.tolerance
                ):
                    self.phase = "RETURNING_TO_START"
                    self.return_phase_started = True

            # If the user remains in target zone, remain here.
            # This prevents duplicate repetitions.

        # =====================================================
        # PHASE 4: RETURNING TO START
        # =====================================================

        elif self.phase == "RETURNING_TO_START":

            self.state = "RETURNING"

            self.target_counter = 0

            # Wait for confirmed return to START.
            if start_zone:

                self.start_counter += 1

            else:

                self.start_counter = 0

            # Complete repetition.
            if (
                self.start_counter
                >= self.confirmation_frames
            ):

                self.repetitions += 1

                self.phase = "MOVING_TO_TARGET"

                self.state = "START"

                self.target_reached = False
                self.return_phase_started = False

                self.start_counter = 0
                self.target_counter = 0

        self.previous_angle = angle

        return self.get_status()

    # =========================================================
    # STATUS
    # =========================================================

    def get_status(self):
        """
        Return the current detector status.
        """

        if self.direction == "increasing":

            start_threshold = (
                self.start_angle
                + self.tolerance
            )

            target_threshold = (
                self.target_angle
                - self.tolerance
            )

        else:

            start_threshold = (
                self.start_angle
                - self.tolerance
            )

            target_threshold = (
                self.target_angle
                + self.tolerance
            )

        return {
            # Existing public state.
            "state": self.state,

            # More detailed internal phase.
            "phase": self.phase,

            "repetitions": self.repetitions,

            "target_reached": (
                self.target_reached
            ),

            "return_phase_started": (
                self.return_phase_started
            ),

            "last_angle": self.last_angle,

            "minimum_angle": (
                self.minimum_angle
            ),

            "maximum_angle": (
                self.maximum_angle
            ),

            "direction": self.direction,

            "start_angle": (
                self.start_angle
            ),

            "target_angle": (
                self.target_angle
            ),

            "start_threshold": (
                start_threshold
            ),

            "target_threshold": (
                target_threshold
            ),
        }


