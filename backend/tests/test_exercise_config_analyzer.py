from backend.mmx_kinematics.exercise_config import (
    ExerciseConfig,
)

from backend.mmx_kinematics.exercise_analyzer import (
    ExerciseAnalyzer,
)


def main():

    print("=" * 80)
    print("MMX EXERCISE CONFIG + ANALYZER INTEGRATION TEST")
    print("=" * 80)

    # ========================================================
    # CONFIGURATION
    # ========================================================

    config = ExerciseConfig(
        name="Knee Flexion",
        joint_name="left_knee",
        start_angle=175.0,
        target_angle=95.0,
        direction="decreasing",
        tolerance=5.0,
        confirmation_frames=2,
    )

    print("\nEXERCISE CONFIGURATION")
    print("-" * 70)

    print(
        f"Exercise           : "
        f"{config.name}"
    )

    print(
        f"Joint              : "
        f"{config.joint_name}"
    )

    print(
        f"Start angle        : "
        f"{config.start_angle:.2f}°"
    )

    print(
        f"Target angle       : "
        f"{config.target_angle:.2f}°"
    )

    print(
        f"Direction          : "
        f"{config.direction}"
    )

    print(
        f"Tolerance          : "
        f"{config.tolerance:.2f}°"
    )

    print(
        f"Confirmation       : "
        f"{config.confirmation_frames}"
    )

    # ========================================================
    # ANALYZER
    # ========================================================

    analyzer = ExerciseAnalyzer(
        config=config,
        ema_alpha=1.0,
    )

    print("\nANALYZER CONFIGURATION")
    print("-" * 70)

    analyzer_config = (
        analyzer.get_config()
    )

    print(analyzer_config)

    assert (
        analyzer.joint_name
        == "left_knee"
    )

    assert (
        analyzer.start_angle
        == 175.0
    )

    assert (
        analyzer.target_angle
        == 95.0
    )

    assert (
        analyzer.direction
        == "decreasing"
    )

    # ========================================================
    # CALIBRATION
    # ========================================================

    print("\nCALIBRATION")
    print("-" * 70)

    calibrated = analyzer.calibrate(
        175.0
    )

    print(
        f"Calibrated : {calibrated}"
    )

    assert calibrated is True

    # ========================================================
    # ONE COMPLETE REPETITION
    # ========================================================

    print("\nEXERCISE STREAM")
    print("-" * 70)

    angles = [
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
    ]

    for angle in angles:

        result = analyzer.update(
            angle
        )

        print(
            f"Angle: "
            f"{angle:7.2f}° | "
            f"Filtered: "
            f"{result['filtered_angle']:7.2f}° | "
            f"ROM: "
            f"{result['rom']:7.2f}° | "
            f"Reps: "
            f"{result['repetitions']} | "
            f"State: "
            f"{result['state']}"
        )

    # ========================================================
    # FINAL RESULT
    # ========================================================

    final = analyzer.get_status()

    print("\n" + "=" * 80)
    print("FINAL RESULT")
    print("=" * 80)

    print(
        f"\nExercise      : "
        f"{final['exercise']}"
    )

    print(
        f"Joint         : "
        f"{final['joint']}"
    )

    print(
        f"Neutral angle : "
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

    # ========================================================
    # VALIDATION
    # ========================================================

    assert (
        final["repetitions"]
        == 1
    )

    assert (
        final["rom"]
        == 77.0
    )

    assert (
        final["state"]
        == "START"
    )

    # ========================================================
    # RESET
    # ========================================================

    print("\nRESET")
    print("-" * 70)

    analyzer.reset()

    reset_status = (
        analyzer.get_status()
    )

    print(reset_status)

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

    # Configuration must survive reset.

    assert (
        analyzer.config.name
        == "Knee Flexion"
    )

    assert (
        analyzer.joint_name
        == "left_knee"
    )

    print("Reset behavior: PASSED")

    # ========================================================
    # COMPLETE
    # ========================================================

    print("\n" + "=" * 80)
    print(
        "EXERCISE CONFIG + ANALYZER "
        "INTEGRATION TEST PASSED"
    )
    print("=" * 80)


if __name__ == "__main__":
    main()