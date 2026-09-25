"""
MMX All Exercise Definitions Validation

Validates that every registered single-joint exercise can be
loaded and instantiated through ExerciseAnalyzer.

Also validates the separate multi-joint squat definitions
through MultiJointAnalyzer.

This test validates configuration and analyzer construction only.
It does not process MediaPipe frames.
"""

from backend.mmx_kinematics.exercise_definitions import (
    get_exercise_definition,
    list_exercises,
)

from backend.mmx_kinematics.exercise_analyzer import (
    ExerciseAnalyzer,
)

from backend.mmx_kinematics.multi_joint_exercise import (
    get_multi_joint_exercise,
)

from backend.mmx_kinematics.multi_joint_analyzer import (
    MultiJointAnalyzer,
)


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 80)
    print("MMX ALL EXERCISE DEFINITIONS VALIDATION")
    print("=" * 80)

    exercise_ids = list_exercises()

    print(
        f"\nRegistered exercise IDs: "
        f"{len(exercise_ids)}"
    )

    assert len(exercise_ids) > 0, (
        "No exercises are registered"
    )

    passed = 0

    # ========================================================
    # SINGLE-JOINT EXERCISES
    # ========================================================

    print("\n" + "=" * 80)
    print("SINGLE-JOINT EXERCISES")
    print("=" * 80)

    for exercise_id in exercise_ids:

        definition = get_exercise_definition(
            exercise_id
        )

        assert definition is not None

        analyzer = (
            ExerciseAnalyzer.from_definition(
                definition
            )
        )

        print("\n" + "-" * 80)

        print(
            f"ID         : "
            f"{exercise_id}"
        )

        print(
            f"Name       : "
            f"{definition.name}"
        )

        print(
            f"Joint      : "
            f"{definition.joint_name}"
        )

        print(
            f"Side       : "
            f"{definition.side}"
        )

        print(
            f"Landmarks  : "
            f"{definition.landmarks}"
        )

        print(
            f"Start      : "
            f"{definition.start_angle:.1f}°"
        )

        print(
            f"Target     : "
            f"{definition.target_angle:.1f}°"
        )

        print(
            f"Direction  : "
            f"{definition.direction}"
        )

        # ----------------------------------------------------
        # VALIDATION
        # ----------------------------------------------------

        assert len(definition.landmarks) == 3

        assert (
            analyzer.config.name
            == definition.name
        )

        assert (
            analyzer.config.joint_name
            == definition.joint_name
        )

        assert (
            analyzer.config.start_angle
            == definition.start_angle
        )

        assert (
            analyzer.config.target_angle
            == definition.target_angle
        )

        assert (
            analyzer.config.direction
            == definition.direction
        )

        assert (
            analyzer.landmarks
            == definition.landmarks
        )

        print(
            "Configuration: PASSED"
        )

        passed += 1

    # ========================================================
    # MULTI-JOINT SQUAT DEFINITIONS
    # ========================================================

    print("\n" + "=" * 80)
    print("MULTI-JOINT EXERCISES")
    print("=" * 80)

    multi_joint_ids = [
        "left_squat",
        "right_squat",
    ]

    multi_joint_passed = 0

    for exercise_id in multi_joint_ids:

        definition = get_multi_joint_exercise(
            exercise_id
        )

        assert definition is not None

        analyzer = MultiJointAnalyzer(
            definition
        )

        print("\n" + "-" * 80)

        print(
            f"ID           : "
            f"{exercise_id}"
        )

        print(
            f"Name         : "
            f"{definition.name}"
        )

        print(
            f"Primary joint: "
            f"{definition.primary_joint}"
        )

        print(
            f"Measurements : "
            f"{len(definition.measurements)}"
        )

        assert len(
            definition.measurements
        ) == 4

        assert (
            analyzer.get_config()
            is definition
        )

        print(
            "Configuration: PASSED"
        )

        multi_joint_passed += 1

    # ========================================================
    # SUMMARY
    # ========================================================

    print("\n" + "=" * 80)
    print("VALIDATION SUMMARY")
    print("=" * 80)

    print(
        f"\nRegistered single-joint IDs : "
        f"{len(exercise_ids)}"
    )

    print(
        f"Single-joint passed          : "
        f"{passed}"
    )

    print(
        f"Multi-joint squat definitions: "
        f"{len(multi_joint_ids)}"
    )

    print(
        f"Multi-joint passed            : "
        f"{multi_joint_passed}"
    )

    # ========================================================
    # FINAL ASSERTIONS
    # ========================================================

    assert passed == len(exercise_ids), (
        "One or more single-joint exercise "
        "definitions failed"
    )

    assert multi_joint_passed == len(
        multi_joint_ids
    ), (
        "One or more multi-joint exercise "
        "definitions failed"
    )

    print("\n" + "-" * 80)
    print("GENERIC ARCHITECTURE VALIDATION")
    print("-" * 80)

    print(
        "\nAll registered exercise definitions "
        "load successfully: PASSED"
    )

    print(
        "All single-joint definitions instantiate "
        "through ExerciseAnalyzer: PASSED"
    )

    print(
        "Multi-joint squat definitions instantiate "
        "through MultiJointAnalyzer: PASSED"
    )

    print(
        "Exercise configuration remains separate "
        "from measurement processing: PASSED"
    )

    print("\n" + "=" * 80)
    print(
        "MMX ALL EXERCISE DEFINITIONS "
        "VALIDATION PASSED"
    )
    print("=" * 80)


if __name__ == "__main__":
    main()