"""
MMX Multi-Joint Exercise Definitions

Provides configuration for exercises that require multiple
joint measurements.

The existing ExerciseAnalyzer remains responsible for
single-joint exercises.

This module adds a lightweight layer for exercises such as:

    - Squat
    - Lunge
    - Sit-to-Stand

No MediaPipe processing is performed here.
"""

from dataclasses import dataclass
from typing import Tuple


@dataclass(frozen=True)
class JointMeasurement:
    """
    Describes one joint measurement used by an exercise.
    """

    name: str
    landmarks: Tuple[str, str, str]


@dataclass(frozen=True)
class MultiJointExerciseDefinition:
    """
    Configuration for a multi-joint exercise.
    """

    name: str
    measurements: Tuple[JointMeasurement, ...]

    primary_joint: str

    start_angle: float
    target_angle: float

    direction: str = "decreasing"
    tolerance: float = 5.0
    confirmation_frames: int = 2

    def __post_init__(self):

        if not self.name:
            raise ValueError(
                "Exercise name must not be empty"
            )

        if not self.measurements:
            raise ValueError(
                "At least one joint measurement is required"
            )

        if not any(
            measurement.name == self.primary_joint
            for measurement in self.measurements
        ):
            raise ValueError(
                "primary_joint must match one of the "
                "measurement names"
            )

        if self.direction not in (
            "increasing",
            "decreasing",
        ):
            raise ValueError(
                "direction must be 'increasing' "
                "or 'decreasing'"
            )

        if not 0 <= self.start_angle <= 180:
            raise ValueError(
                "start_angle must be between 0 and 180"
            )

        if not 0 <= self.target_angle <= 180:
            raise ValueError(
                "target_angle must be between 0 and 180"
            )

        if self.tolerance < 0:
            raise ValueError(
                "tolerance must be non-negative"
            )

        if self.confirmation_frames < 1:
            raise ValueError(
                "confirmation_frames must be >= 1"
            )


# ============================================================
# SQUAT
# ============================================================

LEFT_SQUAT = MultiJointExerciseDefinition(
    name="Squat",

    measurements=(
        JointMeasurement(
            name="left_knee",
            landmarks=(
                "left_hip",
                "left_knee",
                "left_ankle",
            ),
        ),

        JointMeasurement(
            name="right_knee",
            landmarks=(
                "right_hip",
                "right_knee",
                "right_ankle",
            ),
        ),

        JointMeasurement(
            name="left_hip",
            landmarks=(
                "left_shoulder",
                "left_hip",
                "left_knee",
            ),
        ),

        JointMeasurement(
            name="right_hip",
            landmarks=(
                "right_shoulder",
                "right_hip",
                "right_knee",
            ),
        ),
    ),

    primary_joint="left_knee",

    start_angle=15.0,
    target_angle=90.0,

    direction="increasing",
    tolerance=5.0,
    confirmation_frames=2,
)


RIGHT_SQUAT = MultiJointExerciseDefinition(
    name="Squat",

    measurements=(
        JointMeasurement(
            name="left_knee",
            landmarks=(
                "left_hip",
                "left_knee",
                "left_ankle",
            ),
        ),

        JointMeasurement(
            name="right_knee",
            landmarks=(
                "right_hip",
                "right_knee",
                "right_ankle",
            ),
        ),

        JointMeasurement(
            name="left_hip",
            landmarks=(
                "left_shoulder",
                "left_hip",
                "left_knee",
            ),
        ),

        JointMeasurement(
            name="right_hip",
            landmarks=(
                "right_shoulder",
                "right_hip",
                "right_knee",
            ),
        ),
    ),

    primary_joint="right_knee",

    start_angle=15.0,
    target_angle=90.0,

    direction="increasing",
    tolerance=5.0,
    confirmation_frames=2,
)


# ============================================================
# REGISTRY
# ============================================================

MULTI_JOINT_EXERCISES = {
    "left_squat": LEFT_SQUAT,
    "right_squat": RIGHT_SQUAT,
}


def get_multi_joint_exercise(name: str):
    """
    Return a multi-joint exercise definition.
    """

    key = name.strip().lower()

    try:
        return MULTI_JOINT_EXERCISES[key]

    except KeyError:

        available = ", ".join(
            sorted(MULTI_JOINT_EXERCISES)
        )

        raise ValueError(
            f"Unknown multi-joint exercise '{name}'. "
            f"Available exercises: {available}"
        )


def list_multi_joint_exercises():
    """
    Return registered multi-joint exercise IDs.
    """

    return list(
        MULTI_JOINT_EXERCISES.keys()
    )