"""
MMX Generic Exercise Measurement Validation

Validates the generic landmark -> angle measurement layer.

Pipeline:

    Exercise Definition
          ↓
    Landmark Mapping
          ↓
    Generic Measurement
          ↓
    Angle + Confidence + Validity

This test uses synthetic MediaPipe-style landmarks.
It does not require the MediaPipe model.
"""

from types import SimpleNamespace

from backend.mmx_kinematics.exercise_definitions import (
    get_exercise_definition,
)

from backend.mmx_kinematics.exercise_measurements import (
    calculate_exercise_measurement,
    calculate_multi_joint_measurements,
)

from backend.mmx_kinematics.multi_joint_exercise import (
    get_multi_joint_exercise,
)


# ============================================================
# MEDIAPIPE-STYLE LANDMARK
# ============================================================

def landmark(x, y, z=0.0, visibility=1.0):

    return SimpleNamespace(
        x=float(x),
        y=float(y),
        z=float(z),
        visibility=float(visibility),
    )


# ============================================================
# GENERIC LANDMARK SET
# ============================================================

def create_test_landmarks():

    landmarks = {}

    # --------------------------------------------------------
    # LEFT SIDE
    # --------------------------------------------------------

    landmarks["left_shoulder"] = landmark(
        0.0, 2.0
    )

    landmarks["left_elbow"] = landmark(
        0.0, 1.0
    )

    landmarks["left_wrist"] = landmark(
        0.0, 0.0
    )

    landmarks["left_hip"] = landmark(
        0.0, 0.0
    )

    landmarks["left_knee"] = landmark(
        1.0, 0.0
    )

    landmarks["left_ankle"] = landmark(
        2.0, 0.0
    )

    landmarks["left_foot_index"] = landmark(
        2.0, -1.0
    )

    # --------------------------------------------------------
    # RIGHT SIDE
    # --------------------------------------------------------

    landmarks["right_shoulder"] = landmark(
        4.0, 2.0
    )

    landmarks["right_elbow"] = landmark(
        4.0, 1.0
    )

    landmarks["right_wrist"] = landmark(
        4.0, 0.0
    )

    landmarks["right_hip"] = landmark(
        4.0, 0.0
    )

    landmarks["right_knee"] = landmark(
        5.0, 0.0
    )

    landmarks["right_ankle"] = landmark(
        6.0, 0.0
    )

    landmarks["right_foot_index"] = landmark(
        6.0, -1.0
    )

    return landmarks


# ============================================================
# SINGLE-JOINT TEST
# ============================================================

def test_single_joint_measurements():

    landmarks = create_test_landmarks()

    exercise_ids = [
        "left_knee_flexion",
        "right_knee_flexion",
        "left_elbow_flexion",
        "right_elbow_flexion",
        "left_shoulder_raise",
        "right_shoulder_raise",
        "left_hip_flexion",
        "right_hip_flexion",
        "left_ankle_movement",
        "right_ankle_movement",
    ]

    print("\n" + "=" * 80)
    print("SINGLE-JOINT MEASUREMENTS")
    print("=" * 80)

    passed = 0

    for exercise_id in exercise_ids:

        definition = get_exercise_definition(
            exercise_id
        )

        result = calculate_exercise_measurement(
            landmarks,
            definition,
        )

        print("\n" + "-" * 80)

        print(
            f"Exercise   : "
            f"{exercise_id}"
        )

        print(
            f"Landmarks  : "
            f"{definition.landmarks}"
        )

        print(
            f"Angle      : "
            f"{result['angle']}"
        )

        print(
            f"Confidence : "
            f"{result['confidence']:.3f}"
        )

        print(
            f"Valid      : "
            f"{result['valid']}"
        )

        print(
            f"Reason     : "
            f"{result['reason']}"
        )

        assert result["angle"] is not None, (
            f"No angle calculated for {exercise_id}"
        )

        assert result["valid"] is True, (
            f"Invalid measurement for {exercise_id}"
        )

        assert result["confidence"] >= 0.60

        passed += 1

        print("Measurement: PASSED")

    return passed


# ============================================================
# MULTI-JOINT TEST
# ============================================================

def test_multi_joint_measurements():

    landmarks = create_test_landmarks()

    exercise_ids = [
        "left_squat",
        "right_squat",
    ]

    print("\n" + "=" * 80)
    print("MULTI-JOINT MEASUREMENTS")
    print("=" * 80)

    passed = 0

    for exercise_id in exercise_ids:

        definition = get_multi_joint_exercise(
            exercise_id
        )

        results = calculate_multi_joint_measurements(
            landmarks,
            definition,
        )

        print("\n" + "-" * 80)

        print(
            f"Exercise: "
            f"{exercise_id}"
        )

        print(
            f"Measurements: "
            f"{len(results)}"
        )

        assert len(results) == 4

        for name, result in results.items():

            print(
                f"\n{name}"
            )

            print(
                f"  angle      : "
                f"{result['angle']}"
            )

            print(
                f"  confidence : "
                f"{result['confidence']:.3f}"
            )

            print(
                f"  valid      : "
                f"{result['valid']}"
            )

            print(
                f"  reason     : "
                f"{result['reason']}"
            )

            assert result["angle"] is not None

            assert result["valid"] is True

            assert result["confidence"] >= 0.60

        passed += 1

        print(
            "\nMulti-joint measurement: PASSED"
        )

    return passed


# ============================================================
# MISSING LANDMARK TEST
# ============================================================

def test_missing_landmark():

    landmarks = create_test_landmarks()

    definition = get_exercise_definition(
        "left_elbow_flexion"
    )

    landmarks["left_wrist"] = None

    result = calculate_exercise_measurement(
        landmarks,
        definition,
    )

    print("\n" + "=" * 80)
    print("MISSING LANDMARK HANDLING")
    print("=" * 80)

    print(
        f"\nAngle  : "
        f"{result['angle']}"
    )

    print(
        f"Valid  : "
        f"{result['valid']}"
    )

    print(
        f"Reason : "
        f"{result['reason']}"
    )

    assert result["angle"] is None

    assert result["valid"] is False

    assert result["reason"] == "missing_landmark"

    print(
        "\nMissing landmark handling: PASSED"
    )


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 80)
    print("MMX GENERIC EXERCISE MEASUREMENT TEST")
    print("=" * 80)

    single_passed = test_single_joint_measurements()

    multi_passed = test_multi_joint_measurements()

    test_missing_landmark()

    print("\n" + "=" * 80)
    print("VALIDATION SUMMARY")
    print("=" * 80)

    print(
        f"\nSingle-joint exercises passed : "
        f"{single_passed}/10"
    )

    print(
        f"Multi-joint exercises passed  : "
        f"{multi_passed}/2"
    )

    assert single_passed == 10

    assert multi_passed == 2

    print("\n" + "-" * 80)
    print("GENERIC MEASUREMENT PIPELINE")
    print("-" * 80)

    print(
        "\nLandmark mapping        : PASSED"
    )

    print(
        "3D angle calculation    : PASSED"
    )

    print(
        "Confidence calculation  : PASSED"
    )

    print(
        "Validity handling       : PASSED"
    )

    print(
        "Missing landmark handling: PASSED"
    )

    print(
        "Multi-joint measurements: PASSED"
    )

    print("\n" + "=" * 80)
    print(
        "MMX GENERIC EXERCISE "
        "MEASUREMENT TEST PASSED"
    )
    print("=" * 80)


if __name__ == "__main__":
    main()