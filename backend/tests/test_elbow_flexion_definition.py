"""
MMX Elbow Flexion Definition Test

Verifies that the centralized Elbow Flexion definition
can create and drive the existing ExerciseAnalyzer.

This test does NOT use MediaPipe or a camera.
"""

from backend.mmx_kinematics.exercise_analyzer import (
    ExerciseAnalyzer,
)

from backend.mmx_kinematics.exercise_definitions import (
    get_exercise_definition,
)


def main():
    print("=" * 80)
    print("MMX ELBOW FLEXION DEFINITION TEST")
    print("=" * 80)

    # --------------------------------------------------------
    # Load exercise definition
    # --------------------------------------------------------

    definition = get_exercise_definition(
        "elbow_flexion"
    )

    print("\nExercise definition:")
    print(definition)

    # --------------------------------------------------------
    # Create analyzer from definition
    # --------------------------------------------------------

    analyzer = ExerciseAnalyzer.from_definition(
        definition
    )

    print("\nAnalyzer configuration:")
    print(analyzer.get_config())

    # --------------------------------------------------------
    # Verify configuration
    # --------------------------------------------------------

    assert analyzer.joint_name == "left_elbow"
    assert analyzer.start_angle == 20.0
    assert analyzer.target_angle == 120.0
    assert analyzer.direction == "increasing"
    assert analyzer.tolerance == 5.0
    assert analyzer.confirmation_frames == 2

    assert analyzer.config.name == "Elbow Flexion"

    print("\nConfiguration: PASSED")

    # --------------------------------------------------------
    # Feed a simple decreasing elbow movement
    # --------------------------------------------------------

    test_angles = [
        20.0,
        22.0,
        30.0,
        40.0,
        50.0,
        60.0,
        70.0,
        80.0,
        90.0,
        100.0,
        110.0,
        120.0,
        122.0,
        120.0,
        110.0,
        90.0,
        60.0,
        30.0,
        20.0,
    ]

    print("\nProcessing elbow-angle sequence:")

    final_result = None

    for frame, angle in enumerate(
        test_angles,
        start=1,
    ):
        result = analyzer.update(angle)
        final_result = result

        print(
            f"Frame {frame:02d} | "
            f"angle={angle:6.1f}° | "
            f"filtered={result['filtered_angle']!s:>8} | "
            f"state={result['state']:<20} | "
            f"reps={result['repetitions']}"
        )

    # --------------------------------------------------------
    # Verify pipeline produced valid output
    # --------------------------------------------------------

    assert final_result is not None
    assert final_result["joint"] == "left_elbow"
    assert final_result["exercise"] == "Elbow Flexion"
    assert final_result["valid"] is True

    print("\nPipeline output: PASSED")

    # --------------------------------------------------------
    # Final status
    # --------------------------------------------------------

    status = analyzer.get_status()

    print("\nFinal analyzer status:")
    print(status)

    print("\n" + "=" * 80)
    print("MMX ELBOW FLEXION DEFINITION TEST PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()