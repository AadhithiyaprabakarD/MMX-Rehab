from backend.mmx_kinematics.ankle_calibration import (
    AnkleCalibration
)


def main():

    print("=" * 80)
    print("MMX ANKLE DIRECTION / SIGN TEST")
    print("=" * 80)

    calibration = AnkleCalibration(
        required_frames=5
    )

    # --------------------------------------------------------
    # CALIBRATED NEUTRAL
    # --------------------------------------------------------

    neutral_left = 111.0
    neutral_right = 112.0

    for _ in range(5):

        calibration.add_frame(
            neutral_left,
            neutral_right
        )

    assert calibration.calibrated is True

    print("\nNeutral position:")
    print(f"Left  : {neutral_left:.2f}°")
    print(f"Right : {neutral_right:.2f}°")

    # --------------------------------------------------------
    # TEST MOVEMENT IN ONE DIRECTION
    # --------------------------------------------------------

    left_test_1 = 121.0
    right_test_1 = 122.0

    result_1 = calibration.calculate_relative(
        left_test_1,
        right_test_1
    )

    print("\nMovement test 1:")
    print(
        f"Left raw      : {left_test_1:.2f}°"
    )
    print(
        f"Left relative : "
        f"{result_1['left']:.2f}°"
    )

    print(
        f"Right raw      : {right_test_1:.2f}°"
    )
    print(
        f"Right relative : "
        f"{result_1['right']:.2f}°"
    )

    assert result_1["left"] == 10.0
    assert result_1["right"] == 10.0

    print(
        "Positive-direction calculation: PASSED"
    )

    # --------------------------------------------------------
    # TEST OPPOSITE DIRECTION
    # --------------------------------------------------------

    left_test_2 = 101.0
    right_test_2 = 102.0

    result_2 = calibration.calculate_relative(
        left_test_2,
        right_test_2
    )

    print("\nMovement test 2:")
    print(
        f"Left raw      : {left_test_2:.2f}°"
    )
    print(
        f"Left relative : "
        f"{result_2['left']:.2f}°"
    )

    print(
        f"Right raw      : {right_test_2:.2f}°"
    )
    print(
        f"Right relative : "
        f"{result_2['right']:.2f}°"
    )

    assert result_2["left"] == -10.0
    assert result_2["right"] == -10.0

    print(
        "Negative-direction calculation: PASSED"
    )

    # --------------------------------------------------------
    # IMPORTANT
    # --------------------------------------------------------

    print("\n" + "-" * 80)
    print(
        "IMPORTANT:"
    )
    print(
        "Positive/negative has been mathematically verified."
    )
    print(
        "It has NOT yet been labeled as dorsiflexion"
        " or plantarflexion."
    )
    print("-" * 80)

    print("\n" + "=" * 80)
    print("MMX ANKLE SIGN TEST PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()