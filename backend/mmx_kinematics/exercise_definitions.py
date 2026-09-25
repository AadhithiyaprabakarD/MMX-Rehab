"""
MMX Exercise Definitions

Centralized exercise configuration for the MMX rehabilitation
backend.

The processing pipeline remains generic. Each exercise definition
only describes:
    - exercise name
    - body side
    - joint being analyzed
    - three landmarks used for the angle
    - start/target angles
    - movement direction
    - tolerance
    - confirmation frames
"""

from dataclasses import dataclass
from typing import Tuple


VALID_SIDES = ("left", "right")


@dataclass(frozen=True)
class ExerciseDefinition:
    name: str
    joint_name: str
    landmarks: Tuple[str, str, str]

    start_angle: float
    target_angle: float

    direction: str = "increasing"
    tolerance: float = 5.0
    confirmation_frames: int = 2

    side: str = "left"

    def __post_init__(self):

        if self.side not in VALID_SIDES:
            raise ValueError(
                "side must be 'left' or 'right'"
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

        if len(self.landmarks) != 3:
            raise ValueError(
                "landmarks must contain exactly 3 landmarks"
            )


# ============================================================
# LANDMARK HELPERS
# ============================================================

def _side_landmarks(
    side: str,
    proximal: str,
    joint: str,
    distal: str,
):
    """
    Build left/right landmark names automatically.
    """

    return (
        f"{side}_{proximal}",
        f"{side}_{joint}",
        f"{side}_{distal}",
    )


# ============================================================
# EXERCISE FACTORY
# ============================================================

def create_exercise(
    *,
    name,
    side,
    joint,
    proximal,
    distal,
    start_angle,
    target_angle,
    direction,
    tolerance=5.0,
    confirmation_frames=2,
):
    """
    Create an exercise definition for either body side.
    """

    return ExerciseDefinition(
        name=name,
        side=side,
        joint_name=f"{side}_{joint}",
        landmarks=_side_landmarks(
            side,
            proximal,
            joint,
            distal,
        ),
        start_angle=start_angle,
        target_angle=target_angle,
        direction=direction,
        tolerance=tolerance,
        confirmation_frames=confirmation_frames,
    )


# ============================================================
# KNEE FLEXION
# ============================================================

LEFT_KNEE_FLEXION = create_exercise(
    name="Knee Flexion",
    side="left",
    joint="knee",
    proximal="hip",
    distal="ankle",
    start_angle=15.0,
    target_angle=110.0,
    direction="increasing",
)

RIGHT_KNEE_FLEXION = create_exercise(
    name="Knee Flexion",
    side="right",
    joint="knee",
    proximal="hip",
    distal="ankle",
    start_angle=15.0,
    target_angle=110.0,
    direction="increasing",
)


# ============================================================
# ELBOW FLEXION
# ============================================================

LEFT_ELBOW_FLEXION = create_exercise(
    name="Elbow Flexion",
    side="left",
    joint="elbow",
    proximal="shoulder",
    distal="wrist",
    start_angle=20.0,
    target_angle=120.0,
    direction="increasing",
    tolerance=5.0,
    confirmation_frames=2,
)

RIGHT_ELBOW_FLEXION = create_exercise(
    name="Elbow Flexion",
    side="right",
    joint="elbow",
    proximal="shoulder",
    distal="wrist",
    start_angle=20.0,
    target_angle=120.0,
    direction="increasing",
    tolerance=5.0,
    confirmation_frames=2,
)


# ============================================================
# SHOULDER RAISE
# ============================================================

LEFT_SHOULDER_RAISE = create_exercise(
    name="Shoulder Raise",
    side="left",
    joint="shoulder",
    proximal="hip",
    distal="elbow",
    start_angle=20.0,
    target_angle=90.0,
    direction="increasing",
)

RIGHT_SHOULDER_RAISE = create_exercise(
    name="Shoulder Raise",
    side="right",
    joint="shoulder",
    proximal="hip",
    distal="elbow",
    start_angle=20.0,
    target_angle=90.0,
    direction="increasing",
)


# ============================================================
# HIP FLEXION
# ============================================================

LEFT_HIP_FLEXION = create_exercise(
    name="Hip Flexion",
    side="left",
    joint="hip",
    proximal="shoulder",
    distal="knee",
    start_angle=0,
    target_angle=90.0,
    direction="increasing",
)

RIGHT_HIP_FLEXION = create_exercise(
    name="Hip Flexion",
    side="right",
    joint="hip",
    proximal="shoulder",
    distal="knee",
    start_angle=0,
    target_angle=90.0,
    direction="increasing",
)


# ============================================================
# ANKLE MOVEMENT
# ============================================================

LEFT_ANKLE_MOVEMENT = create_exercise(
    name="Ankle Movement",
    side="left",
    joint="ankle",
    proximal="knee",
    distal="foot_index",
    start_angle=170.0,
    target_angle=120.0,
    direction="decreasing",
)

RIGHT_ANKLE_MOVEMENT = create_exercise(
    name="Ankle Movement",
    side="right",
    joint="ankle",
    proximal="knee",
    distal="foot_index",
    start_angle=170.0,
    target_angle=120.0,
    direction="decreasing",
)


# ============================================================
# SQUAT
# ============================================================

LEFT_SQUAT = create_exercise(
    name="Squat",
    side="left",
    joint="left_knee",
    proximal="left_hip",
    distal="left_ankle",
    start_angle=15.0,
    target_angle=90.0,
    direction="increasing",
    tolerance=5.0,
    confirmation_frames=2,
)

RIGHT_SQUAT = create_exercise(
    name="Squat",
    side="right",
    joint="right_knee",
    proximal="right_hip",
    distal="right_ankle",
    start_angle=15.0,
    target_angle=90.0,
    direction="increasing",
    tolerance=5.0,
    confirmation_frames=2,
)


# ============================================================
# REGISTRY
# ============================================================

EXERCISE_DEFINITIONS = {
    "left_knee_flexion": LEFT_KNEE_FLEXION,
    "right_knee_flexion": RIGHT_KNEE_FLEXION,

    "left_elbow_flexion": LEFT_ELBOW_FLEXION,
    "right_elbow_flexion": RIGHT_ELBOW_FLEXION,

    "left_shoulder_raise": LEFT_SHOULDER_RAISE,
    "right_shoulder_raise": RIGHT_SHOULDER_RAISE,

    "left_hip_flexion": LEFT_HIP_FLEXION,
    "right_hip_flexion": RIGHT_HIP_FLEXION,

    "left_ankle_movement": LEFT_ANKLE_MOVEMENT,
    "right_ankle_movement": RIGHT_ANKLE_MOVEMENT,

    "left_squat": LEFT_SQUAT,
    "right_squat": RIGHT_SQUAT,

    "knee_flexion": LEFT_KNEE_FLEXION,
    "elbow_flexion": LEFT_ELBOW_FLEXION,
    "shoulder_raise": LEFT_SHOULDER_RAISE,
    "hip_flexion": LEFT_HIP_FLEXION,
    "ankle_movement": LEFT_ANKLE_MOVEMENT,
    "squat": LEFT_SQUAT,
}


def get_exercise_definition(name: str):
    """
    Get an exercise definition by registry name.
    """

    key = name.strip().lower()

    try:
        return EXERCISE_DEFINITIONS[key]

    except KeyError:

        available = ", ".join(
            sorted(EXERCISE_DEFINITIONS)
        )

        raise ValueError(
            f"Unknown exercise '{name}'. "
            f"Available exercises: {available}"
        )


def list_exercises():
    """
    Return all registered exercise IDs.
    """

    return list(
        EXERCISE_DEFINITIONS.keys()
    )


def list_exercises_by_name():
    """
    Return unique exercise names.
    """

    return sorted(
        {
            definition.name
            for definition
            in EXERCISE_DEFINITIONS.values()
        }
    )