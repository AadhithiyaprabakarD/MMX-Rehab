from backend.mmx_kinematics.robust_repetition_detector import (
    RobustRepetitionDetector
)


def run_sequence(detector, angles):
    results = []

    for angle in angles:
        results.append(
            detector.update(angle)
        )

    return results


def print_sequence(title, angles, results):
    print("\n" + title)
    print("-" * 70)

    for angle, result in zip(angles, results):
        print(
            f"Angle: {angle:7.2f}° | "
            f"State: {result['state']:6s} | "
            f"Reps: {result['repetitions']}"
        )


def main():

    print("=" * 80)
    print("MMX BIDIRECTIONAL REPETITION DETECTOR TEST")
    print("=" * 80)

    # ========================================================
    # TEST 1: DECREASING ANGLE
    # ========================================================

    print("\nTEST 1: DECREASING ANGLE")
    print("-" * 70)

    detector = RobustRepetitionDetector(
        start_angle=175.0,
        target_angle=95.0,
        tolerance=5.0,
        confirmation_frames=2,
        direction = "decreasing"
    )

    decreasing_angles = [
        175.0,
        160.0,
        140.0,
        120.0,
        100.0,
        95.0,
        110.0,
        130.0,
        150.0,
        174.0,
        175.0,
        175.0
    ]

    results = run_sequence(
        detector,
        decreasing_angles
    )

    print_sequence(
        "Decreasing movement",
        decreasing_angles,
        results
    )

    final = detector.get_status()

    print(
        f"\nDetected repetitions: "
        f"{final['repetitions']}"
    )

    assert final["repetitions"] == 1

    print("Decreasing-angle repetition: PASSED")

    # ========================================================
    # TEST 2: INCREASING ANGLE
    # ========================================================

    print("\nTEST 2: INCREASING ANGLE")
    print("-" * 70)

    detector = RobustRepetitionDetector(
        start_angle=0.0,
        target_angle=80.0,
        tolerance=5.0,
        confirmation_frames=2,
        direction="increasing"
    )

    increasing_angles = [
        0.0,
        10.0,
        30.0,
        50.0,
        75.0,
        80.0,
        70.0,
        50.0,
        30.0,
        10.0,
        0.0,
        0.0
    ]

    results = run_sequence(
        detector,
        increasing_angles
    )

    print_sequence(
        "Increasing movement",
        increasing_angles,
        results
    )

    final = detector.get_status()

    print(
        f"\nDetected repetitions: "
        f"{final['repetitions']}"
    )

    assert final["repetitions"] == 1

    print("Increasing-angle repetition: PASSED")

    # ========================================================
    # TEST 3: MULTIPLE INCREASING REPETITIONS
    # ========================================================

    print("\nTEST 3: MULTIPLE INCREASING REPETITIONS")
    print("-" * 70)

    detector = RobustRepetitionDetector(
        start_angle=0.0,
        target_angle=80.0,
        tolerance=5.0,
        confirmation_frames=2,
        direction="increasing"
    )

    multiple_reps = [
        # REP 1
        0.0,
        20.0,
        40.0,
        60.0,
        78.0,
        80.0,
        70.0,
        40.0,
        20.0,
        2.0,
        0.0,
        0.0,
    
        # REP 2
        20.0,
        40.0,
        60.0,
        78.0,
        80.0,
        70.0,
        40.0,
        20.0,
        2.0,
        0.0,
        0.0
    ]

    results = run_sequence(
        detector,
        multiple_reps
    )

    print_sequence(
        "Multiple increasing repetitions",
        multiple_reps,
        results
    )

    final = detector.get_status()

    print(
        f"\nDetected repetitions: "
        f"{final['repetitions']}"
    )

    assert final["repetitions"] == 2

    print(
        "Multiple increasing repetitions: PASSED"
    )

    # ========================================================
    # TEST 4: NOISE
    # ========================================================

    print("\nTEST 4: INCREASING MOVEMENT WITH NOISE")
    print("-" * 70)

    detector = RobustRepetitionDetector(
        start_angle=0.0,
        target_angle=80.0,
        tolerance=5.0,
        confirmation_frames=2,
        direction="increasing"
    )

    noisy_angles = [
        0.0,
        2.0,
        1.0,
        4.0,
        3.0,
        20.0,
        40.0,
        60.0,
        78.0,
        81.0,
        79.0,
        70.0,
        50.0,
        30.0,
        5.0,
        2.0,
        0.0,
        1.0
    ]

    results = run_sequence(
        detector,
        noisy_angles
    )

    print_sequence(
        "Noisy increasing movement",
        noisy_angles,
        results
    )

    final = detector.get_status()

    print(
        f"\nDetected repetitions: "
        f"{final['repetitions']}"
    )

    assert final["repetitions"] == 1

    print(
        "Noise-resistant increasing repetition: PASSED"
    )

    # ========================================================
    # TEST 5: SINGLE TARGET FRAME
    # ========================================================

    print("\nTEST 5: SINGLE TARGET FRAME")
    print("-" * 70)

    detector = RobustRepetitionDetector(
        start_angle=0.0,
        target_angle=80.0,
        tolerance=5.0,
        confirmation_frames=2,
        direction="increasing"
    )

    single_target = [
        0.0,
        30.0,
        60.0,
        81.0,
        60.0,
        30.0,
        0.0,
        0.0
    ]

    results = run_sequence(
        detector,
        single_target
    )

    print_sequence(
        "Single noisy target frame",
        single_target,
        results
    )

    final = detector.get_status()

    print(
        f"\nDetected repetitions: "
        f"{final['repetitions']}"
    )

    assert final["repetitions"] == 0

    print(
        "Single-target-frame protection: PASSED"
    )

    # ========================================================
    # TEST 6: RESET
    # ========================================================

    print("\nTEST 6: RESET")
    print("-" * 70)

    detector.reset()

    reset_status = detector.get_status()

    print(reset_status)

    assert reset_status["state"] == "START"
    assert reset_status["repetitions"] == 0
    assert reset_status["minimum_angle"] is None
    assert reset_status["maximum_angle"] is None
    assert reset_status["last_angle"] is None
    assert reset_status["target_reached"] is False

    print("Reset behavior: PASSED")

    # ========================================================
    # COMPLETE
    # ========================================================

    print("\n" + "=" * 80)
    print(
        "ALL BIDIRECTIONAL REPETITION TESTS PASSED"
    )
    print("=" * 80)


if __name__ == "__main__":
    main()