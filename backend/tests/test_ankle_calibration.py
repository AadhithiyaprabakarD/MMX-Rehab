from backend.mmx_kinematics.ankle_calibration import (
    AnkleCalibration
)


def main():

    print("=" * 80)
    print("MMX ANKLE CALIBRATION TEST")
    print("=" * 80)

    # --------------------------------------------------------
    # CREATE CALIBRATOR
    # --------------------------------------------------------

    calibration = AnkleCalibration(
        required_frames=5
    )

    # --------------------------------------------------------
    # INITIAL STATE
    # --------------------------------------------------------

    status = calibration.status()

    assert status["calibrated"] is False
    assert status["collected_frames"] == 0
    assert status["progress"] == 0.0

    print("\nInitial state: PASSED")

    # --------------------------------------------------------
    # ADD NEUTRAL FRAMES
    # --------------------------------------------------------

    samples = [
        (110.0, 112.0),
        (111.0, 113.0),
        (112.0, 111.0),
        (110.5, 112.5),
        (111.5, 111.5),
    ]

    for left, right in samples:

        calibration.add_frame(
            left,
            right
        )

    # --------------------------------------------------------
    # VERIFY CALIBRATION
    # --------------------------------------------------------

    status = calibration.status()

    assert status["calibrated"] is True
    assert status["collected_frames"] == 5
    assert status["progress"] == 1.0

    expected_left = (
        110.0
        + 111.0
        + 112.0
        + 110.5
        + 111.5
    ) / 5

    expected_right = (
        112.0
        + 113.0
        + 111.0
        + 112.5
        + 111.5
    ) / 5

    assert abs(
        status["left_neutral"]
        - expected_left
    ) < 1e-9

    assert abs(
        status["right_neutral"]
        - expected_right
    ) < 1e-9

    print("Neutral calibration: PASSED")

    print(
        f"Left neutral  : "
        f"{status['left_neutral']:.2f}°"
    )

    print(
        f"Right neutral : "
        f"{status['right_neutral']:.2f}°"
    )

    # --------------------------------------------------------
    # RELATIVE ANGLE
    # --------------------------------------------------------

    left_current = 116.0
    right_current = 106.0

    relative = calibration.calculate_relative(
        left_current,
        right_current
    )

    expected_left_relative = (
        left_current
        - expected_left
    )

    expected_right_relative = (
        right_current
        - expected_right
    )

    assert abs(
        relative["left"]
        - expected_left_relative
    ) < 1e-9

    assert abs(
        relative["right"]
        - expected_right_relative
    ) < 1e-9

    print("Relative-angle calculation: PASSED")

    print(
        f"Left relative  : "
        f"{relative['left']:.2f}°"
    )

    print(
        f"Right relative : "
        f"{relative['right']:.2f}°"
    )

    # --------------------------------------------------------
    # RESET
    # --------------------------------------------------------

    calibration.reset()

    status = calibration.status()

    assert status["calibrated"] is False
    assert status["collected_frames"] == 0
    assert status["left_neutral"] is None
    assert status["right_neutral"] is None

    assert (
        calibration.left_relative_angle(115.0)
        is None
    )

    assert (
        calibration.right_relative_angle(105.0)
        is None
    )

    print("Reset behavior: PASSED")

    # --------------------------------------------------------
    # INVALID INPUT
    # --------------------------------------------------------

    calibration.add_frame(
        None,
        110.0
    )

    calibration.add_frame(
        110.0,
        None
    )

    assert (
        calibration.status()["collected_frames"]
        == 0
    )

    print("Invalid-input handling: PASSED")

    # --------------------------------------------------------
    # FINAL
    # --------------------------------------------------------

    print("\n" + "=" * 80)
    print("MMX ANKLE CALIBRATION TEST PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()