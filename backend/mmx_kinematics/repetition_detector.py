"""
MMX Repetition Detector

Detects repetitions from a sequence of joint angles.

The detector uses two thresholds:

    start_angle
        Angle representing the starting/extended position.

    target_angle
        Angle representing the exercise's target/deep position.

A repetition is counted only after the joint reaches the
target zone and then returns to the starting zone.

This prevents counting every frame as a repetition.
"""


class RepetitionDetector:

    def __init__(
        self,
        start_angle,
        target_angle,
        tolerance=5.0
    ):
        if tolerance < 0:
            raise ValueError(
                "tolerance must be non-negative"
            )

        self.start_angle = float(
            start_angle
        )

        self.target_angle = float(
            target_angle
        )

        self.tolerance = float(
            tolerance
        )

        self.reset()

    def reset(self):
        """
        Reset repetition state.
        """

        self.state = "START"

        self.repetitions = 0

        self.minimum_angle = None
        self.maximum_angle = None

        self.target_reached = False

        self.last_angle = None

    def update(self, angle):
        """
        Process one joint-angle measurement.

        Returns a dictionary describing the current state.
        """

        if angle is None:

            return self.get_status()

        angle = float(angle)

        self.last_angle = angle

        # ----------------------------------------------------
        # TRACK RANGE
        # ----------------------------------------------------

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

        # ----------------------------------------------------
        # KNEE-FLEXION STYLE MOVEMENT
        #
        # Start = larger angle
        # Target = smaller angle
        # ----------------------------------------------------

        start_zone = (
            angle >=
            self.start_angle -
            self.tolerance
        )

        target_zone = (
            angle <=
            self.target_angle +
            self.tolerance
        )

        # ----------------------------------------------------
        # STATE MACHINE
        # ----------------------------------------------------

        if self.state == "START":

            if target_zone:

                self.target_reached = True

                self.state = "TARGET"

        elif self.state == "TARGET":

            if start_zone:

                if self.target_reached:

                    self.repetitions += 1

                self.target_reached = False

                self.state = "START"

        # ----------------------------------------------------
        # RETURN STATUS
        # ----------------------------------------------------

        return self.get_status()

    def get_status(self):
        """
        Return current repetition information.
        """

        return {
            "state": self.state,
            "repetitions": self.repetitions,
            "target_reached": self.target_reached,
            "last_angle": self.last_angle,
            "minimum_angle": self.minimum_angle,
            "maximum_angle": self.maximum_angle
        }