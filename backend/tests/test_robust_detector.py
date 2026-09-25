from backend.mmx_kinematics.robust_repetition_detector import (
    RobustRepetitionDetector
)


def main():

    print("=" * 80)
    print("MMX ROBUST REPETITION DETECTOR TEST")
    print("=" * 80)

    detector = RobustRepetitionDetector(
        start_angle=175.0,
        target_angle=95.0,
        tolerance=5.0,
        confirmation_frames=2
    )

    # --------------------------------------------------------
    # TEST 1
    # CAMERA NOISE AROUND START
    # --------------------------------------------------------

    print(
        "\nTEST 1: START POSITION NOISE"
    )

    print("-" * 70)

    noisy_start = [
        175.0,
        173.0,
        176.0,
        172.0,
        174.0,
        171.0
    ]

    for angle in noisy_start:

        status = detector.update(
            angle
        )

        print(
            f"Angle : {angle:7.2f}° | "
            f"State : {status['state']:<7} | "
            f"Reps : {status['repetitions']}"
        )

    assert (
        detector.repetitions
        == 0
    )

    # --------------------------------------------------------
    # TEST 2
    # COMPLETE REPETITION
    # --------------------------------------------------------

    print(
        "\nTEST 2: COMPLETE REPETITION"
    )

    print("-" * 70)

    movement = [
        160.0,
        140.0,
        110.0,

        # Two target confirmations
        99.0,
        98.0,

        110.0,
        130.0,
        160.0,

        # Two start confirmations
        174.0,
        175.0
    ]

    for angle in movement:

        status = detector.update(
            angle
        )

        print(
            f"Angle : {angle:7.2f}° | "
            f"State : {status['state']:<7} | "
            f"Reps : {status['repetitions']}"
        )

    assert (
        detector.repetitions
        == 1
    )

    # --------------------------------------------------------
    # TEST 3
    # INSUFFICIENT TARGET FRAMES
    # --------------------------------------------------------

    print(
        "\nTEST 3: SINGLE NOISY TARGET FRAME"
    )

    print("-" * 70)

    detector.reset()

    sequence = [
        175.0,
        120.0,
        99.0,
        120.0,
        175.0
    ]

    for angle in sequence:

        status = detector.update(
            angle
        )

        print(
            f"Angle : {angle:7.2f}° | "
            f"State : {status['state']:<7} | "
            f"Reps : {status['repetitions']}"
        )

    # Only one target frame was present.
    assert (
        detector.repetitions
        == 0
    )

    # --------------------------------------------------------
    # TEST 4
    # RESET
    # --------------------------------------------------------

    detector.reset()

    assert (
        detector.repetitions
        == 0
    )

    assert (
        detector.state
        == "START"
    )

    # --------------------------------------------------------
    # COMPLETE
    # --------------------------------------------------------

    print(
        "\n" + "=" * 80
    )

    print(
        "ALL ROBUST REPETITION TESTS PASSED"
    )

    print(
        "=" * 80
    )


if __name__ == "__main__":
    main()