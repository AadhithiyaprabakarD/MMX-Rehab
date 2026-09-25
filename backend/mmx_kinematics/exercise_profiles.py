"""
MMX Exercise Profiles

Predefined configurations for rehabilitation exercises.

These profiles contain exercise-specific parameters only.
Measurement, filtering, ROM, and repetition logic remain
inside their respective components.
"""

from backend.mmx_kinematics.exercise_config import ExerciseConfig


def knee_flexion_3d(
    neutral_angle=40.57,
):
    """
    3D knee exercise profile for the current validation video.

    Movement:
        START -> TARGET -> START

    The target is deliberately set to 110 degrees because
    the validation trajectory reaches approximately 118.6 degrees.
    """

    return ExerciseConfig(
        name="3D Knee Flexion",
        joint_name="left_knee",
        start_angle=neutral_angle,
        target_angle=110.0,
        direction="increasing",
        tolerance=5.0,
        confirmation_frames=2,
    )


def knee_extension_3d(
    neutral_angle=110.0,
):
    """
    Example 3D knee extension profile.

    Movement:
        START -> TARGET -> START

    This profile is provided for future use and is not part
    of the current validation test.
    """

    return ExerciseConfig(
        name="3D Knee Extension",
        joint_name="left_knee",
        start_angle=neutral_angle,
        target_angle=40.0,
        direction="decreasing",
        tolerance=5.0,
        confirmation_frames=2,
    )