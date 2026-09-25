"""
MMX Exercise Configuration

Defines the configuration required to analyze a rehabilitation
exercise.

The configuration layer keeps exercise-specific parameters
separate from the measurement and analysis logic.
"""


class ExerciseConfig:
    """
    Configuration for one rehabilitation exercise.
    """

    VALID_DIRECTIONS = {
        "increasing",
        "decreasing",
    }

    def __init__(
        self,
        name,
        joint_name,
        start_angle,
        target_angle,
        direction="increasing",
        tolerance=5.0,
        confirmation_frames=2,
    ):
        if not name:
            raise ValueError(
                "Exercise name must not be empty"
            )

        if not joint_name:
            raise ValueError(
                "Joint name must not be empty"
            )

        if direction not in self.VALID_DIRECTIONS:
            raise ValueError(
                f"Invalid direction: {direction}"
            )

        if tolerance < 0:
            raise ValueError(
                "tolerance must be non-negative"
            )

        if confirmation_frames < 1:
            raise ValueError(
                "confirmation_frames must be >= 1"
            )

        self.name = str(name)
        self.joint_name = str(joint_name)

        self.start_angle = float(start_angle)
        self.target_angle = float(target_angle)

        self.direction = direction

        self.tolerance = float(tolerance)
        self.confirmation_frames = int(
            confirmation_frames
        )

    def get_start_threshold(self):
        """
        Return the boundary of the START zone.
        """

        if self.direction == "increasing":
            return (
                self.start_angle
                + self.tolerance
            )

        return (
            self.start_angle
            - self.tolerance
        )

    def get_target_threshold(self):
        """
        Return the boundary of the TARGET zone.
        """

        if self.direction == "increasing":
            return (
                self.target_angle
                - self.tolerance
            )

        return (
            self.target_angle
            + self.tolerance
        )

    def to_dict(self):
        """
        Convert configuration into a dictionary.
        """

        return {
            "name": self.name,
            "joint_name": self.joint_name,
            "start_angle": self.start_angle,
            "target_angle": self.target_angle,
            "direction": self.direction,
            "tolerance": self.tolerance,
            "confirmation_frames": (
                self.confirmation_frames
            ),
            "start_threshold": (
                self.get_start_threshold()
            ),
            "target_threshold": (
                self.get_target_threshold()
            ),
        }

    def __repr__(self):
        return (
            "ExerciseConfig("
            f"name={self.name!r}, "
            f"joint_name={self.joint_name!r}, "
            f"start_angle={self.start_angle}, "
            f"target_angle={self.target_angle}, "
            f"direction={self.direction!r}, "
            f"tolerance={self.tolerance}, "
            f"confirmation_frames="
            f"{self.confirmation_frames}"
            ")"
        )