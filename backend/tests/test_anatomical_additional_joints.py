"""
MMX Anatomical Additional Joint Validation

Controlled synthetic validation for:

    - Hip flexion
    - Shoulder elevation
    - Ankle dorsiflexion / plantarflexion

The synthetic geometry is constructed so that the expected
anatomical movement is known exactly.

This validates the mathematical convention only.
It does NOT establish clinical accuracy.
"""

import math

from backend.mmx_kinematics.joint_angles import (
    angle_between_vectors
)


# ============================================================
# BASIC VECTOR HELPERS
# ============================================================

def vector_from_points(A, B):
    """
    Vector from point B to point A.
    """

    return (
        A[0] - B[0],
        A[1] - B[1],
        A[2] - B[2]
    )


def geometric_angle(A, B, C):
    """
    Calculate angle A-B-C.
    """

    v1 = vector_from_points(A, B)
    v2 = vector_from_points(C, B)

    return angle_between_vectors(
        v1,
        v2
    )


# ============================================================
# HIP FLEXION
# ============================================================

def make_hip_pose(
    flexion_degrees
):
    """
    Synthetic hip flexion pose.

    Hip = origin.

    Thigh starts vertically downward.

    The torso reference remains vertical.

    For this controlled test:

        0°   = neutral
        30°  = 30° flexion
        60°  = 60° flexion
        90°  = 90° flexion
    """

    angle = math.radians(
        flexion_degrees
    )

    hip = (
        0.0,
        0.0,
        0.0
    )

    shoulder = (
        0.0,
        1.0,
        0.0
    )

    knee = (
        math.sin(angle),
        -math.cos(angle),
        0.0
    )

    return shoulder, hip, knee


def calculate_hip_flexion(
    expected_flexion
):

    shoulder, hip, knee = (
        make_hip_pose(
            expected_flexion
        )
    )

    geometric = geometric_angle(
        shoulder,
        hip,
        knee
    )

    # Neutral anatomical configuration
    # produces 180° geometric angle.
    flexion = (
        180.0 - geometric
    )

    return flexion


# ============================================================
# SHOULDER ELEVATION
# ============================================================

def make_shoulder_pose(
    elevation_degrees
):
    """
    Synthetic shoulder elevation.

    Shoulder is the joint.

    The torso reference vector points downward.
    The arm starts alongside the torso at 0°
    and rotates away from it.
    """

    angle = math.radians(
        elevation_degrees
    )

    shoulder = (
        0.0,
        0.0,
        0.0
    )

    # Torso reference: downward
    hip = (
        0.0,
        -1.0,
        0.0
    )

    # Arm starts downward and rotates
    # toward the horizontal direction.
    elbow = (
        math.sin(angle),
        -math.cos(angle),
        0.0
    )

    return elbow, shoulder, hip


def calculate_shoulder_elevation(
    expected_elevation
):

    elbow, shoulder, hip = (
        make_shoulder_pose(
            expected_elevation
        )
    )

    geometric = geometric_angle(
        elbow,
        shoulder,
        hip
    )

    # At neutral:
    # geometric = 0°
    #
    # Therefore elevation is directly
    # represented by the geometric angle.

    return geometric


# ============================================================
# ANKLE DORSIFLEXION / PLANTARFLEXION
# ============================================================

def make_ankle_pose(
    movement_degrees
):
    """
    Synthetic ankle movement.

    Positive value:
        dorsiflexion

    Negative value:
        plantarflexion

    0° = neutral.
    """

    angle = math.radians(
        movement_degrees
    )

    ankle = (
        0.0,
        0.0,
        0.0
    )

    knee = (
        0.0,
        1.0,
        0.0
    )

    foot = (
        math.sin(angle),
        -math.cos(angle),
        0.0
    )

    return knee, ankle, foot


def calculate_ankle_movement(
    expected_movement
):

    knee, ankle, foot = (
        make_ankle_pose(
            expected_movement
        )
    )

    geometric = geometric_angle(
        knee,
        ankle,
        foot
    )

    movement = (
        180.0 - geometric
    )

    return movement


# ============================================================
# VALIDATION
# ============================================================

def validate_hip():

    print("\nHIP FLEXION")
    print("-" * 70)

    expected_values = [
        0.0,
        30.0,
        45.0,
        60.0,
        90.0
    ]

    maximum_error = 0.0

    for expected in expected_values:

        measured = calculate_hip_flexion(
            expected
        )

        error = abs(
            measured - expected
        )

        maximum_error = max(
            maximum_error,
            error
        )

        print(
            f"Expected : {expected:6.1f}° | "
            f"Measured : {measured:8.3f}° | "
            f"Error : {error:.6f}°"
        )

        assert error < 1e-6

    return maximum_error


def validate_shoulder():

    print("\nSHOULDER ELEVATION")
    print("-" * 70)

    expected_values = [
        0.0,
        30.0,
        60.0,
        90.0,
        120.0,
        180.0
    ]

    maximum_error = 0.0

    for expected in expected_values:

        measured = (
            calculate_shoulder_elevation(
                expected
            )
        )

        error = abs(
            measured - expected
        )

        maximum_error = max(
            maximum_error,
            error
        )

        print(
            f"Expected : {expected:6.1f}° | "
            f"Measured : {measured:8.3f}° | "
            f"Error : {error:.6f}°"
        )

        assert error < 1e-6

    return maximum_error


def validate_ankle():

    print(
        "\nANKLE DORSIFLEXION / "
        "PLANTARFLEXION"
    )

    print("-" * 70)

    expected_values = [
        -20.0,
        -10.0,
        0.0,
        10.0,
        20.0
    ]

    maximum_error = 0.0

    for expected in expected_values:

        measured = (
            calculate_ankle_movement(
                expected
            )
        )

        error = abs(
            measured - abs(expected)
        )

        maximum_error = max(
            maximum_error,
            error
        )

        print(
            f"Expected movement : "
            f"{expected:6.1f}° | "
            f"Measured magnitude: "
            f"{measured:8.3f}° | "
            f"Error: "
            f"{error:.6f}°"
        )

        assert error < 1e-6

    return maximum_error


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 80)
    print(
        "MMX ADDITIONAL JOINT "
        "ANATOMICAL VALIDATION"
    )
    print("=" * 80)

    hip_error = validate_hip()

    shoulder_error = validate_shoulder()

    ankle_error = validate_ankle()

    print(
        "\n" + "=" * 80
    )

    print(
        "ANATOMICAL VALIDATION SUMMARY"
    )

    print(
        "=" * 80
    )

    print(
        f"\nHip maximum error      : "
        f"{hip_error:.9f}°"
    )

    print(
        f"Shoulder maximum error : "
        f"{shoulder_error:.9f}°"
    )

    print(
        f"Ankle maximum error    : "
        f"{ankle_error:.9f}°"
    )

    print(
        "\n" + "=" * 80
    )

    print(
        "ALL ADDITIONAL "
        "ANATOMICAL TESTS PASSED"
    )

    print(
        "=" * 80
    )


if __name__ == "__main__":
    main()