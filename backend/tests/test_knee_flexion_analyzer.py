from backend.mmx_kinematics.exercise_analyzer import (
    ExerciseAnalyzer
)


def main():

    print("=" * 80)
    print("MMX KNEE FLEXION ANALYZER TEST")
    print("=" * 80)

    # ========================================================
    # CREATE KNEE FLEXION ANALYZER
    # ========================================================

    analyzer = ExerciseAnalyzer(
        joint_name="left_knee",

        # Straight/neutral knee
        start_angle=0.0,

        # Desired knee flexion
        target_angle=80.0,

        ema_alpha=1.0,
        tolerance=5.0,
        confirmation_frames=2,

        # Knee flexion increases from neutral
        direction="increasing"
    )

    # ========================================================
    # CALIBRATION
    # ========================================================

    print("\nTEST 1: NEUTRAL CALIBRATION")
    print("-" * 70)

    calibrated = analyzer.calibrate(0.0)

    print(
        f"Calibrated: {calibrated}"
    )

    assert calibrated is True

    # ========================================================
    # KNEE FLEXION MOVEMENT
    # ========================================================

    print("\nTEST 2: KNEE FLEXION REPETITION")
    print("-" * 70)

    angles = [
        # Start
        0.0,
        0.0,

        # Flexion
        20.0,
        40.0,
        60.0,

        # Target confirmation
        78.0,
        80.0,

        # Return
        70.0,
        50.0,
        30.0,
        10.0,

        # Start confirmation
        2.0,
        0.0
    ]

    for angle in angles:

        result = analyzer.update(angle)

        print(
            f"Angle: {angle:7.2f}° | "
            f"ROM: {result['rom']:7.2f}° | "
            f"Reps: {result['repetitions']} | "
            f"State: {result['state']}"
        )

    final = analyzer.get_status()

    print("\n" + "=" * 80)
    print("KNEE FLEXION SUMMARY")
    print("=" * 80)

    print(
        f"\nNeutral angle : "
        f"{final['neutral_angle']:.2f}°"
    )

    print(
        f"ROM           : "
        f"{final['rom']:.2f}°"
    )

    print(
        f"Repetitions   : "
        f"{final['repetitions']}"
    )

    print(
        f"State         : "
        f"{final['state']}"
    )

    print(
        f"Direction     : "
        f"{final['direction']}"
    )

    # ========================================================
    # VALIDATION
    # ========================================================

    assert final["repetitions"] == 1

    assert final["rom"] == 80.0

    assert final["state"] == "START"

    assert final["direction"] == "increasing"

    print("\nKnee flexion repetition: PASSED")

    # ========================================================
    # TEST 3: RESET
    # ========================================================

    print("\nTEST 3: RESET")
    print("-" * 70)

    analyzer.reset()

    reset_status = analyzer.get_status()

    print(reset_status)

    assert reset_status["repetitions"] == 0

    assert reset_status["rom"] == 0.0

    assert reset_status["neutral_angle"] is None

    assert reset_status["state"] == "START"

    print("Reset: PASSED")

    # ========================================================
    # COMPLETE
    # ========================================================

    print("\n" + "=" * 80)
    print(
        "ALL KNEE FLEXION ANALYZER TESTS PASSED"
    )
    print("=" * 80)


if __name__ == "__main__":
    main()