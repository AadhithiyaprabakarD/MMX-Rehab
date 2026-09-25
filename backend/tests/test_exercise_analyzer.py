from backend.mmx_kinematics.exercise_analyzer import (
    ExerciseAnalyzer
)


def main():

    print("=" * 80)
    print("MMX EXERCISE ANALYZER TEST")
    print("=" * 80)

    analyzer = ExerciseAnalyzer(
        joint_name="left_knee",
        start_angle=175.0,
        target_angle=95.0,
        ema_alpha=1.0,
        tolerance=5.0,
        confirmation_frames=2,
        direction="decreasing"
    )

    # ========================================================
    # CALIBRATION
    # ========================================================

    print(
        "\nNEUTRAL CALIBRATION"
    )

    print(
        "-" * 70
    )

    calibrated = analyzer.calibrate(
        175.0
    )

    print(
        f"Calibrated : {calibrated}"
    )

    assert calibrated is True

    # ========================================================
    # SIMULATED EXERCISE
    # ========================================================

    angles = [

        # Repetition 1
        175.0,
        160.0,
        140.0,
        120.0,
        99.0,
        98.0,
        110.0,
        130.0,
        150.0,
        174.0,
        175.0,

        # Repetition 2
        160.0,
        140.0,
        120.0,
        99.0,
        98.0,
        115.0,
        135.0,
        155.0,
        174.0,
        175.0
    ]

    print(
        "\nEXERCISE STREAM"
    )

    print(
        "-" * 70
    )

    for angle in angles:

        result = analyzer.update(
            angle
        )

        print(
            f"Raw: {result['raw_angle']:7.2f}° | "
            f"Filtered: {result['filtered_angle']:7.2f}° | "
            f"ROM: {result['rom']:7.2f}° | "
            f"Reps: {result['repetitions']} | "
            f"State: {result['state']}"
        )

    # ========================================================
    # FINAL RESULT
    # ========================================================

    final = analyzer.get_status()

    print(
        "\n" + "=" * 80
    )

    print(
        "FINAL EXERCISE RESULT"
    )

    print(
        "=" * 80
    )

    print(
        f"\nJoint          : "
        f"{final['joint']}"
    )

    print(
        f"Neutral angle  : "
        f"{final['neutral_angle']:.2f}°"
    )

    print(
        f"ROM            : "
        f"{final['rom']:.2f}°"
    )

    print(
        f"Repetitions    : "
        f"{final['repetitions']}"
    )

    print(
        f"State          : "
        f"{final['state']}"
    )

    # ========================================================
    # VALIDATION
    # ========================================================

    assert (
        final["repetitions"]
        == 2
    )

    assert (
        final["rom"]
        == 77.0
    )

    # ========================================================
    # RESET
    # ========================================================

    analyzer.reset()

    reset_status = (
        analyzer.get_status()
    )

    assert (
        reset_status["repetitions"]
        == 0
    )

    assert (
        reset_status["rom"]
        == 0.0
    )

    assert (
        reset_status["neutral_angle"]
        is None
    )

    # ========================================================
    # COMPLETE
    # ========================================================

    print(
        "\n" + "=" * 80
    )

    print(
        "ALL EXERCISE ANALYZER TESTS PASSED"
    )

    print(
        "=" * 80
    )


if __name__ == "__main__":
    main()