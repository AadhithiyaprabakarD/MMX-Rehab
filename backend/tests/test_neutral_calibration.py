from backend.mmx_kinematics.neutral_calibration import (
    NeutralCalibration
)


def main():

    print("=" * 80)
    print("MMX NEUTRAL CALIBRATION TEST")
    print("=" * 80)

    # --------------------------------------------------------
    # SIMULATED NEUTRAL MEASUREMENTS
    # --------------------------------------------------------

    neutral_measurements = {

        "left_knee": {
            "angle": 175.0,
            "valid": True
        },

        "right_knee": {
            "angle": 176.0,
            "valid": True
        },

        "left_hip": {
            "angle": 174.0,
            "valid": True
        },

        "right_hip": {
            "angle": 177.0,
            "valid": True
        },

        "left_shoulder": {
            "angle": 12.0,
            "valid": True
        },

        "right_shoulder": {
            "angle": 15.0,
            "valid": True
        },

        "left_ankle": {
            "angle": 108.0,
            "valid": True
        },

        "right_ankle": {
            "angle": 107.0,
            "valid": True
        },

        "left_elbow": {
            "angle": 178.0,
            "valid": True
        },

        "right_elbow": {
            "angle": 179.0,
            "valid": True
        }
    }

    calibration = (
        NeutralCalibration()
    )

    # --------------------------------------------------------
    # CALIBRATE
    # --------------------------------------------------------

    baseline = calibration.calibrate(
        neutral_measurements
    )

    print(
        "\nCALIBRATED JOINTS"
    )

    print(
        "-" * 70
    )

    for joint, angle in (
        baseline.items()
    ):

        print(
            f"{joint:<20} "
            f"neutral = {angle:.2f}°"
        )

    # --------------------------------------------------------
    # VALIDATION
    # --------------------------------------------------------

    assert (
        calibration.is_calibrated()
    )

    assert (
        calibration.is_calibrated(
            "left_knee"
        )
    )

    assert (
        calibration.get_neutral_angle(
            "left_knee"
        )
        == 175.0
    )

    # --------------------------------------------------------
    # MOVEMENT TEST
    # --------------------------------------------------------

    current_knee_angle = 145.0

    deviation = (
        calibration.calculate_deviation(
            "left_knee",
            current_knee_angle
        )
    )

    print(
        "\nMOVEMENT TEST"
    )

    print(
        "-" * 70
    )

    print(
        f"Left knee neutral : "
        f"175.00°"
    )

    print(
        f"Current angle     : "
        f"{current_knee_angle:.2f}°"
    )

    print(
        f"Deviation         : "
        f"{deviation:.2f}°"
    )

    assert (
        deviation == -30.0
    )

    # --------------------------------------------------------
    # INVALID JOINT
    # --------------------------------------------------------

    invalid_measurements = {

        "left_knee": {
            "angle": None,
            "valid": False
        },

        "right_knee": {
            "angle": 176.0,
            "valid": True
        }
    }

    calibration.reset()

    calibration.calibrate(
        invalid_measurements
    )

    assert not (
        calibration.is_calibrated(
            "left_knee"
        )
    )

    assert (
        calibration.is_calibrated(
            "right_knee"
        )
    )

    # --------------------------------------------------------
    # COMPLETE
    # --------------------------------------------------------

    print(
        "\n" + "=" * 80
    )

    print(
        "ALL NEUTRAL CALIBRATION TESTS PASSED"
    )

    print(
        "=" * 80
    )


if __name__ == "__main__":
    main()