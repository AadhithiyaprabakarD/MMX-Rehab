"""
MMX Multi-Joint Analyzer Test
"""

from backend.mmx_kinematics.multi_joint_exercise import (
    get_multi_joint_exercise,
)

from backend.mmx_kinematics.multi_joint_analyzer import (
    MultiJointAnalyzer,
)


def main():

    print("=" * 80)
    print("MMX MULTI-JOINT ANALYZER TEST")
    print("=" * 80)

    # --------------------------------------------------------
    # Load Squat definition
    # --------------------------------------------------------

    definition = get_multi_joint_exercise(
        "left_squat"
    )

    print("\nExercise definition:")
    print(definition)

    # --------------------------------------------------------
    # Create analyzer
    # --------------------------------------------------------

    analyzer = MultiJointAnalyzer(
        definition
    )

    print("\nConfiguration:")
    print(analyzer.get_config())

    # --------------------------------------------------------
    # Verify configuration
    # --------------------------------------------------------

    assert (
        analyzer.definition.name
        == "Squat"
    )

    assert (
        analyzer.definition.primary_joint
        == "left_knee"
    )

    assert len(
        analyzer.definition.measurements
    ) == 4

    print("\nConfiguration: PASSED")

    # --------------------------------------------------------
    # Simulate standing position
    # --------------------------------------------------------

    standing = {
        "left_knee": 170.0,
        "right_knee": 171.0,
        "left_hip": 170.0,
        "right_hip": 171.0,
    }

    result = analyzer.update(
        standing
    )

    assert (
        result["valid_measurement_count"]
        == 4
    )

    assert (
        result["all_measurements_available"]
        is True
    )

    assert (
        result["primary_joint"]
        == "left_knee"
    )

    print("\nStanding measurements: PASSED")

    # --------------------------------------------------------
    # Simulate squat position
    # --------------------------------------------------------

    squat = {
        "left_knee": 95.0,
        "right_knee": 96.0,
        "left_hip": 100.0,
        "right_hip": 101.0,
    }

    result = analyzer.update(
        squat
    )

    assert (
        result["valid_measurement_count"]
        == 4
    )

    assert (
        result["measurements"]["left_knee"]
        == 95.0
    )

    assert (
        result["measurements"]["right_knee"]
        == 96.0
    )

    print("\nSquat measurements: PASSED")

    # --------------------------------------------------------
    # Test missing measurement
    # --------------------------------------------------------

    incomplete = {
        "left_knee": 150.0,
        "right_knee": None,
        "left_hip": 160.0,
        "right_hip": 160.0,
    }

    result = analyzer.update(
        incomplete
    )

    assert (
        result["all_measurements_available"]
        is False
    )

    assert (
        result["valid_measurement_count"]
        == 3
    )

    print("\nMissing measurement handling: PASSED")

    # --------------------------------------------------------
    # Final status
    # --------------------------------------------------------

    print("\nFinal status:")
    print(analyzer.get_status())

    print("\n" + "=" * 80)
    print("MMX MULTI-JOINT ANALYZER TEST PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()