"""
Integration test for:

MMXProcessor
    ↓
ExerciseSession
    ↓
ExerciseAnalyzer
"""

from backend.mmx_kinematics.processor import MMXProcessor
from backend.mmx_kinematics.exercise_analyzer import ExerciseAnalyzer
from backend.mmx_kinematics.exercise_definitions import (
    create_exercise,
)
from backend.mmx_kinematics.exercise_session import (
    ExerciseSession,
)


def make_joint(angle):
    """
    Create a synthetic MMXProcessor-style
    joint measurement.
    """

    return {
        "angle": float(angle),
        "raw_angle": float(angle),
        "method": "3d",
        "confidence": 1.0,
        "valid": True,
        "filtered": True,
    }


def main():

    print("=" * 80)
    print("MMX EXERCISE SESSION INTEGRATION TEST")
    print("=" * 80)

    # ========================================================
    # CREATE PROCESSOR
    # ========================================================

    processor = MMXProcessor(
        measurement_mode="3d",
        alpha=0.1,
    )

    print("\nProcessor: CREATED")

    # ========================================================
    # CREATE ELBOW EXERCISE
    # ========================================================

    definition = create_exercise(
        name="Elbow Flexion",
        side="left",
        joint="elbow",
        proximal="shoulder",
        distal="wrist",
        start_angle=160.0,
        target_angle=60.0,
        direction="decreasing",
    )

    analyzer = (
        ExerciseAnalyzer.from_definition(
            definition
        )
    )

    session = ExerciseSession(
        analyzer
    )

    print(
        "Exercise:",
        definition.name
    )

    print(
        "Joint:",
        definition.joint_name
    )

    # ========================================================
    # SYNTHETIC MMX RESULT
    # ========================================================

    mmx_result = {
        "valid": True,
        "reason": None,
        "measurement_mode": "3d",
        "ankle_calibration": {},
        "joints": {
            "left_elbow": make_joint(140.0),
        },
    }

    # ========================================================
    # PROCESS
    # ========================================================

    result = session.update(
        mmx_result
    )

    print("\nSession output:")
    print(result)

    # ========================================================
    # VALIDATION
    # ========================================================

    assert result["mmx_valid"] is True

    assert result["joint"] == "left_elbow"

    assert result["exercise"] == "Elbow Flexion"

    assert result["raw_angle"] == 140.0

    assert result["filtered_angle"] == 140.0

    print("\nMMX → ExerciseSession: PASSED")

    # ========================================================
    # SECOND FRAME
    # ========================================================

    mmx_result["joints"]["left_elbow"] = (
        make_joint(120.0)
    )

    result = session.update(
        mmx_result
    )

    print("\nSecond frame:")
    print(result)

    assert result["mmx_valid"] is True

    assert result["raw_angle"] == 120.0

    # EMA alpha = 0.1:
    #
    # filtered =
    #     0.1 * 120
    #     + 0.9 * 140
    #
    #     = 138

    assert abs(
        result["filtered_angle"] - 138.0
    ) < 1e-6

    print(
        "\nMMX filtered angle → ExerciseAnalyzer: PASSED"
    )

    # ========================================================
    # INVALID JOINT
    # ========================================================

    mmx_result["joints"]["left_elbow"] = {
        "angle": None,
        "raw_angle": None,
        "method": None,
        "confidence": 0.0,
        "valid": False,
        "filtered": False,
    }

    result = session.update(
        mmx_result
    )

    print("\nInvalid frame:")
    print(result)

    assert result["mmx_valid"] is True

    print(
        "\nInvalid measurement handling: PASSED"
    )

    # ========================================================
    # INVALID MMX FRAME
    # ========================================================

    invalid_result = {
        "valid": False,
        "reason": "No landmarks detected",
        "joints": {},
    }

    result = session.update(
        invalid_result
    )

    print("\nInvalid MMX frame:")
    print(result)

    assert result["valid"] is False

    assert (
        result["reason"]
        == "No landmarks detected"
    )

    print(
        "\nInvalid MMX frame handling: PASSED"
    )

    # ========================================================
    # FINAL
    # ========================================================

    print("\n" + "=" * 80)
    print("MMX EXERCISE SESSION INTEGRATION TEST PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()