from backend.mmx_kinematics.ankle_calibration import (
    AnkleCalibration
)


def main():

    print("=" * 80)
    print("MMX ANKLE MOVEMENT CLASSIFICATION TEST")
    print("=" * 80)

    calibration = AnkleCalibration(
        required_frames=3,
        neutral_threshold=3.0
    )

    # --------------------------------------------------------
    # CALIBRATE
    # --------------------------------------------------------

    calibration.add_frame(
        111.0,
        112.0
    )

    calibration.add_frame(
        111.0,
        112.0
    )

    calibration.add_frame(
        111.0,
        112.0
    )

    assert calibration.calibrated is True

    print()
    print("Calibration: PASSED")

    # --------------------------------------------------------
    # DORSIFLEXION
    # --------------------------------------------------------

    result = calibration.calculate_movement(
        121.0,
        122.0
    )

    print()
    print("Dorsiflexion test:")

    print(
        f"Left relative  : "
        f"{result['left']['relative_angle']:.2f}°"
    )

    print(
        f"Left movement  : "
        f"{result['left']['movement']}"
    )

    print(
        f"Right relative : "
        f"{result['right']['relative_angle']:.2f}°"
    )

    print(
        f"Right movement : "
        f"{result['right']['movement']}"
    )

    assert (
        result["left"]["movement"]
        == "dorsiflexion"
    )

    assert (
        result["right"]["movement"]
        == "dorsiflexion"
    )

    print(
        "Dorsiflexion classification: PASSED"
    )

    # --------------------------------------------------------
    # NEUTRAL
    # --------------------------------------------------------

    result = calibration.calculate_movement(
        113.0,
        114.0
    )

    print()
    print("Neutral test:")

    print(
        f"Left relative  : "
        f"{result['left']['relative_angle']:.2f}°"
    )

    print(
        f"Left movement  : "
        f"{result['left']['movement']}"
    )

    assert (
        result["left"]["movement"]
        == "neutral"
    )

    assert (
        result["right"]["movement"]
        == "neutral"
    )

    print(
        "Neutral classification: PASSED"
    )

    # --------------------------------------------------------
    # PLANTARFLEXION
    # --------------------------------------------------------

    result = calibration.calculate_movement(
        101.0,
        102.0
    )

    print()
    print("Plantarflexion test:")

    print(
        f"Left relative  : "
        f"{result['left']['relative_angle']:.2f}°"
    )

    print(
        f"Left movement  : "
        f"{result['left']['movement']}"
    )

    print(
        f"Right relative : "
        f"{result['right']['relative_angle']:.2f}°"
    )

    print(
        f"Right movement : "
        f"{result['right']['movement']}"
    )

    assert (
        result["left"]["movement"]
        == "plantarflexion"
    )

    assert (
        result["right"]["movement"]
        == "plantarflexion"
    )

    print(
        "Plantarflexion classification: PASSED"
    )

    # --------------------------------------------------------
    # DEAD BAND
    # --------------------------------------------------------

    print()
    print("Neutral deadband:")

    assert (
        calibration.classify_relative_angle(3.0)
        == "neutral"
    )

    assert (
        calibration.classify_relative_angle(-3.0)
        == "neutral"
    )

    assert (
        calibration.classify_relative_angle(3.1)
        == "dorsiflexion"
    )

    assert (
        calibration.classify_relative_angle(-3.1)
        == "plantarflexion"
    )

    print(
        "Deadband classification: PASSED"
    )

    print()
    print("=" * 80)
    print("MMX ANKLE MOVEMENT CLASSIFICATION TEST PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()