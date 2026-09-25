from backend.mmx_kinematics.confidence import (
    landmark_is_reliable,
    joint_confidence,
    joint_is_reliable,
    confidence_label
)

from backend.mmx_kinematics.landmarks import Landmark3D


def main():

    print("=" * 60)
    print("MMX CONFIDENCE VALIDATION")
    print("=" * 60)

    # High-confidence landmarks
    a = Landmark3D(
        0.0, 0.0, 0.0,
        visibility=0.95
    )

    b = Landmark3D(
        1.0, 0.0, 0.0,
        visibility=0.90
    )

    c = Landmark3D(
        2.0, 0.0, 0.0,
        visibility=0.85
    )

    confidence = joint_confidence(
        a, b, c
    )

    print(
        f"\nHigh-confidence joint:"
    )

    print(
        f"Confidence: {confidence:.2f}"
    )

    print(
        f"Label: {confidence_label(confidence)}"
    )

    print(
        f"Reliable: "
        f"{joint_is_reliable(a, b, c)}"
    )

    # Low-confidence landmark
    low = Landmark3D(
        1.0, 0.0, 0.0,
        visibility=0.35
    )

    confidence_low = joint_confidence(
        a, low, c
    )

    print(
        f"\nLow-confidence joint:"
    )

    print(
        f"Confidence: {confidence_low:.2f}"
    )

    print(
        f"Label: {confidence_label(confidence_low)}"
    )

    print(
        f"Reliable: "
        f"{joint_is_reliable(a, low, c)}"
    )

    print("\n" + "=" * 60)
    print("CONFIDENCE TEST COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    main()