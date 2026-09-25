from backend.mmx_kinematics.repetition_detector import (
    RepetitionDetector
)


def main():

    print("=" * 80)
    print("MMX REPETITION DETECTOR TEST")
    print("=" * 80)

    detector = RepetitionDetector(
        start_angle=175.0,
        target_angle=95.0,
        tolerance=5.0
    )

    # --------------------------------------------------------
    # SIMULATED EXERCISE
    #
    # Two complete repetitions
    # --------------------------------------------------------

    angles = [
        # REP 1
        175.0,
        160.0,
        140.0,
        120.0,
        100.0,
        95.0,
        110.0,
        130.0,
        150.0,
        170.0,
        175.0,

        # REP 2
        160.0,
        140.0,
        120.0,
        100.0,
        95.0,
        115.0,
        135.0,
        155.0,
        175.0
    ]

    print(
        "\nANGLE SEQUENCE"
    )

    print(
        "-" * 70
    )

    for angle in angles:

        status = detector.update(
            angle
        )

        print(
            f"Angle : {angle:7.2f}° | "
            f"State : "
            f"{status['state']:<7} | "
            f"Reps : "
            f"{status['repetitions']}"
        )

    # --------------------------------------------------------
    # FINAL RESULT
    # --------------------------------------------------------

    status = detector.get_status()

    print(
        "\n" + "=" * 80
    )

    print(
        "REPETITION SUMMARY"
    )

    print(
        "=" * 80
    )

    print(
        f"\nRepetitions detected : "
        f"{status['repetitions']}"
    )

    print(
        f"Minimum angle       : "
        f"{status['minimum_angle']:.2f}°"
    )

    print(
        f"Maximum angle       : "
        f"{status['maximum_angle']:.2f}°"
    )

    # --------------------------------------------------------
    # VALIDATION
    # --------------------------------------------------------

    assert (
        status["repetitions"]
        == 2
    )

    assert (
        status["minimum_angle"]
        == 95.0
    )

    assert (
        status["maximum_angle"]
        == 175.0
    )

    # --------------------------------------------------------
    # INVALID FRAME TEST
    # --------------------------------------------------------

    before = (
        detector.get_status()[
            "repetitions"
        ]
    )

    detector.update(None)

    after = (
        detector.get_status()[
            "repetitions"
        ]
    )

    assert before == after

    # --------------------------------------------------------
    # RESET TEST
    # --------------------------------------------------------

    detector.reset()

    assert (
        detector.get_status()[
            "repetitions"
        ]
        == 0
    )

    assert (
        detector.get_status()[
            "state"
        ]
        == "START"
    )

    # --------------------------------------------------------
    # COMPLETE
    # --------------------------------------------------------

    print(
        "\n" + "=" * 80
    )

    print(
        "ALL REPETITION DETECTOR TESTS PASSED"
    )

    print(
        "=" * 80
    )


if __name__ == "__main__":
    main()