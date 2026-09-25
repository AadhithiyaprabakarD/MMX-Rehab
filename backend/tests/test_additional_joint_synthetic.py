"""
MMX Additional Joint Synthetic Validation

Validates the generic geometric angle calculation for:

    - Hip
    - Shoulder
    - Ankle

Known synthetic poses are used so the expected geometric
angles are known exactly.

This test validates GEOMETRY only.

It does not establish clinical accuracy.
"""

import math

from backend.mmx_kinematics.joint_angles import (
    angle_between_vectors
)


def point(x, y, z=0.0):
    """
    Create a simple 3D point as a tuple.
    """
    return (
        float(x),
        float(y),
        float(z)
    )


def make_joint_pose(
    angle_degrees
):
    """
    Create three points A-B-C with a known angle at B.

    B = joint
    A = proximal segment
    C = distal segment

    The first segment points upward.
    The second segment is rotated by the requested angle.
    """

    angle = math.radians(
        angle_degrees
    )

    B = point(
        0,
        0,
        0
    )

    A = point(
        0,
        1,
        0
    )

    C = point(
        math.sin(angle),
        math.cos(angle),
        0
    )

    return A, B, C


def calculate_synthetic_angle(
    expected_angle
):

    A, B, C = make_joint_pose(
        expected_angle
    )

    vector_1 = (
        A[0] - B[0],
        A[1] - B[1],
        A[2] - B[2]
    )

    vector_2 = (
        C[0] - B[0],
        C[1] - B[1],
        C[2] - B[2]
    )

    return angle_between_vectors(
        vector_1,
        vector_2
    )


def validate_joint(
    joint_name,
    expected_angles
):

    print(
        f"\n{joint_name.upper()}"
    )

    print(
        "-" * 70
    )

    maximum_error = 0.0

    for expected in expected_angles:

        measured = (
            calculate_synthetic_angle(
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
            f"Expected : "
            f"{expected:6.1f}° | "
            f"Measured : "
            f"{measured:8.3f}° | "
            f"Error : "
            f"{error:.6f}°"
        )

        assert error < 1e-6

    return maximum_error


def main():

    print("=" * 80)
    print(
        "MMX ADDITIONAL JOINT SYNTHETIC VALIDATION"
    )
    print("=" * 80)

    print(
        "\nTesting geometric angle calculation "
        "using controlled synthetic poses."
    )

    print(
        "\nExpected values are known exactly."
    )

    # --------------------------------------------------------
    # HIP
    # --------------------------------------------------------

    hip_error = validate_joint(
        "Hip",
        [
            0.0,
            30.0,
            45.0,
            60.0,
            90.0,
            120.0,
            150.0,
            180.0
        ]
    )

    # --------------------------------------------------------
    # SHOULDER
    # --------------------------------------------------------

    shoulder_error = validate_joint(
        "Shoulder",
        [
            0.0,
            30.0,
            45.0,
            60.0,
            90.0,
            120.0,
            150.0,
            180.0
        ]
    )

    # --------------------------------------------------------
    # ANKLE
    # --------------------------------------------------------

    ankle_error = validate_joint(
        "Ankle",
        [
            0.0,
            30.0,
            45.0,
            60.0,
            90.0,
            120.0,
            150.0,
            180.0
        ]
    )

    # --------------------------------------------------------
    # SUMMARY
    # --------------------------------------------------------

    print(
        "\n" + "=" * 80
    )

    print(
        "SYNTHETIC VALIDATION SUMMARY"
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
        "ALL ADDITIONAL JOINT "
        "SYNTHETIC TESTS PASSED"
    )

    print(
        "=" * 80
    )


if __name__ == "__main__":
    main()