from backend.mmx_kinematics.landmarks import Landmark3D

from backend.mmx_kinematics.joint_angles import (
    calculate_knee_angle_with_confidence
)


def main():

    print("=" * 70)
    print("MMX ANGLE + CONFIDENCE TEST")
    print("=" * 70)

    # =========================================
    # GOOD LANDMARKS
    # =========================================

    hip = Landmark3D(
        0.0,
        1.0,
        0.0,
        visibility=0.95
    )

    knee = Landmark3D(
        0.0,
        0.0,
        0.0,
        visibility=0.90
    )

    ankle = Landmark3D(
        1.0,
        0.0,
        0.0,
        visibility=0.85
    )

    result = calculate_knee_angle_with_confidence(
        hip,
        knee,
        ankle
    )

    print("\nGOOD LANDMARKS")

    print(
        f"Angle: {result['angle']}"
    )

    print(
        f"Confidence: "
        f"{result['confidence']:.2f}"
    )

    print(
        f"Valid: {result['valid']}"
    )

    # =========================================
    # BAD LANDMARK
    # =========================================

    bad_knee = Landmark3D(
        0.0,
        0.0,
        0.0,
        visibility=0.30
    )

    result_bad = (
        calculate_knee_angle_with_confidence(
            hip,
            bad_knee,
            ankle
        )
    )

    print("\nBAD KNEE LANDMARK")

    print(
        f"Angle: {result_bad['angle']}"
    )

    print(
        f"Confidence: "
        f"{result_bad['confidence']:.2f}"
    )

    print(
        f"Valid: {result_bad['valid']}"
    )

    print("\n" + "=" * 70)
    print("CONFIDENCE TEST COMPLETED")
    print("=" * 70)


if __name__ == "__main__":
    main()