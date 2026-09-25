"""
MMX Neutral Pose Calibration

Stores the user's baseline joint measurements from
a neutral/reference pose.

The calibration layer does NOT determine clinical
accuracy. It establishes a personalized reference
for subsequent movement measurements.

Supports:
    - Single-frame calibration
    - Multi-frame calibration
    - Median-based robust calibration
"""

from statistics import median


class NeutralCalibration:
    """
    Stores neutral geometric angles for configured joints.

    A multi-frame calibration can be performed by collecting
    several valid measurements and using their median as the
    personalized neutral reference.
    """

    def __init__(self, required_frames=20):
        if required_frames < 1:
            raise ValueError(
                "required_frames must be >= 1"
            )

        self.required_frames = int(
            required_frames
        )

        # Final calibrated baseline.
        self.baseline = {}

        # Temporary measurements collected
        # during multi-frame calibration.
        self.samples = {}

    # ========================================================
    # RESET
    # ========================================================

    def reset(self):
        """
        Clear both the final calibration and
        any collected calibration samples.
        """

        self.baseline = {}
        self.samples = {}

    # ========================================================
    # START MULTI-FRAME CALIBRATION
    # ========================================================

    def start(self):
        """
        Start a new multi-frame calibration session.
        """

        self.samples = {}
        self.baseline = {}

    # ========================================================
    # ADD MEASUREMENT
    # ========================================================

    def add_measurement(
        self,
        joint_name,
        angle,
        valid=True
    ):
        """
        Add one valid joint measurement to the
        current calibration session.

        Parameters
        ----------
        joint_name : str
            Name of the joint.

        angle : float
            Measured joint angle.

        valid : bool
            Whether the measurement is valid.

        Returns
        -------
        bool
            True if the measurement was accepted.
        """

        if not valid:
            return False

        if angle is None:
            return False

        try:
            angle = float(angle)
        except (TypeError, ValueError):
            return False

        if joint_name not in self.samples:
            self.samples[joint_name] = []

        if (
            len(self.samples[joint_name])
            >= self.required_frames
        ):
            return False

        self.samples[joint_name].append(
            angle
        )

        return True

    # ========================================================
    # CHECK READINESS
    # ========================================================

    def is_ready(self, joint_name=None):
        """
        Check whether enough samples have been
        collected for calibration.

        If joint_name is supplied, check that joint only.
        """

        if joint_name is not None:
            return (
                len(
                    self.samples.get(
                        joint_name,
                        []
                    )
                )
                >= self.required_frames
            )

        if not self.samples:
            return False

        return all(
            len(values) >= self.required_frames
            for values in self.samples.values()
        )

    # ========================================================
    # FINISH MULTI-FRAME CALIBRATION
    # ========================================================

    def finish(self):
        """
        Calculate the final neutral angle using
        the median of the collected measurements.

        Median is used because it is more robust than
        a single measurement and less affected by
        occasional noisy pose detections.

        Returns
        -------
        dict
            Calibrated baseline angles.
        """

        self.baseline = {}

        for joint_name, values in self.samples.items():

            if not values:
                continue

            if len(values) < self.required_frames:
                continue

            self.baseline[joint_name] = float(
                median(values)
            )

        return self.baseline

    # ========================================================
    # SINGLE / LEGACY CALIBRATION
    # ========================================================

    def calibrate(
        self,
        measurements
    ):
        """
        Store valid joint measurements as the
        user's neutral reference.

        This method preserves the original MMX API.

        Expected format:

        {
            "left_knee": {
                "angle": 155.2,
                "valid": True
            },
            ...
        }

        For a single measurement, that measurement
        becomes the neutral angle directly.
        """

        self.baseline = {}

        for joint_name, measurement in (
            measurements.items()
        ):

            if not measurement.get(
                "valid",
                False
            ):
                continue

            angle = measurement.get(
                "angle"
            )

            if angle is None:
                continue

            try:
                angle = float(angle)
            except (TypeError, ValueError):
                continue

            self.baseline[
                joint_name
            ] = angle

        return self.baseline

    # ========================================================
    # CALIBRATED STATUS
    # ========================================================

    def is_calibrated(
        self,
        joint_name=None
    ):
        """
        Check whether calibration exists.

        If joint_name is supplied, check that
        specific joint.
        """

        if joint_name is None:
            return (
                len(self.baseline) > 0
            )

        return (
            joint_name
            in self.baseline
        )

    # ========================================================
    # GET NEUTRAL ANGLE
    # ========================================================

    def get_neutral_angle(
        self,
        joint_name
    ):
        """
        Return the stored neutral angle.
        """

        return self.baseline.get(
            joint_name
        )

    # ========================================================
    # DEVIATION
    # ========================================================

    def calculate_deviation(
        self,
        joint_name,
        current_angle
    ):
        """
        Calculate movement relative to
        the calibrated neutral position.

        Positive value:
            current angle is greater than neutral.

        Negative value:
            current angle is smaller than neutral.
        """

        if current_angle is None:
            return None

        neutral = (
            self.get_neutral_angle(
                joint_name
            )
        )

        if neutral is None:
            return None

        return float(
            current_angle - neutral
        )